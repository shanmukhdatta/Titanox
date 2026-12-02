"""Bounded CSV/XLSX cell extraction and grounded spreadsheet quotations."""

import csv
import html
import io
import posixpath
import re
import xml.etree.ElementTree as ET
import zipfile
from decimal import Decimal, InvalidOperation

from trustchain.evidence import STOPWORDS
from trustchain.audit import evidence_ref

S = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
R = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
P = '{http://schemas.openxmlformats.org/package/2006/relationships}'
CELL = re.compile(r'^[A-Z]{1,3}[1-9][0-9]{0,6}$')
MAX_CELLS = 50000


def column(n):
    value = ''
    while n:
        n, digit = divmod(n - 1, 26)
        value = chr(65 + digit) + value
    return value


def csv_cells(data):
    try:
        text = data.decode('utf-8-sig')
        result = []
        for row_number, row in enumerate(csv.reader(io.StringIO(text, newline=''), strict=True), 1):
            if row_number > 20000 or len(row) > 256:
                raise ValueError('CSV exceeds supported row or column limit')
            for index, value in enumerate(row, 1):
                if value.strip():
                    result.append({'sheet': 'CSV', 'cell': column(index) + str(row_number), 'row': row_number, 'text': value})
                    if len(result) > MAX_CELLS:
                        raise ValueError('CSV exceeds cell limit')
    except (UnicodeDecodeError, csv.Error) as exc:
        raise ValueError('CSV must be readable UTF-8 with valid quoting') from exc
    if not result:
        raise ValueError('CSV has no readable cells')
    return result


def _read_xml(archive, path, max_size=3_000_000):
    try:
        info = archive.getinfo(path)
        if info.file_size > max_size:
            raise ValueError('XLSX part exceeds size limit')
        return ET.fromstring(archive.read(info))
    except (KeyError, ET.ParseError) as exc:
        raise ValueError('XLSX has an unreadable required part') from exc


def xlsx_cells(data):
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            if len(archive.namelist()) > 1000 or sum(i.file_size for i in archive.infolist()) > 20_000_000:
                raise ValueError('XLSX exceeds package limits')
            workbook = _read_xml(archive, 'xl/workbook.xml')
            rels = _read_xml(archive, 'xl/_rels/workbook.xml.rels')
            targets = {node.get('Id'): node.get('Target') for node in rels.findall(P + 'Relationship')}
            shared = []
            if 'xl/sharedStrings.xml' in archive.namelist():
                strings = _read_xml(archive, 'xl/sharedStrings.xml')
                shared = [''.join(t.text or '' for t in item.iter(S + 't')) for item in strings.findall(S + 'si')]
            result = []
            sheets = workbook.find(S + 'sheets')
            if sheets is None or len(sheets) > 20:
                raise ValueError('XLSX has no supported sheets')
            for sheet in sheets:
                if sheet.get('state', 'visible') != 'visible':
                    raise ValueError('Hidden XLSX sheets are unsupported')
                name = sheet.get('name')
                target = targets.get(sheet.get(R + 'id'))
                if not name or not target:
                    raise ValueError('XLSX sheet relationship is missing')
                path = target.lstrip('/') if target.startswith('/') else posixpath.normpath(posixpath.join('xl', target))
                if not path.startswith('xl/worksheets/'):
                    raise ValueError('XLSX sheet path is unsupported')
                root = _read_xml(archive, path)
                for cell in root.iter(S + 'c'):
                    address = cell.get('r', '')
                    if not CELL.fullmatch(address):
                        raise ValueError('XLSX cell address is invalid')
                    if cell.find(S + 'f') is not None:
                        raise ValueError('Formula cells are unsupported because cached values may be stale')
                    typ = cell.get('t', 'n')
                    value = cell.find(S + 'v')
                    if typ == 'inlineStr':
                        inline = cell.find(S + 'is')
                        text = ''.join(t.text or '' for t in inline.iter(S + 't')) if inline is not None else ''
                    elif typ == 's':
                        try:
                            text = shared[int(value.text)]
                        except (TypeError, ValueError, IndexError) as exc:
                            raise ValueError('XLSX shared string is invalid') from exc
                    elif typ in ('n', 'str', 'b'):
                        text = value.text or '' if value is not None else ''
                    else:
                        raise ValueError('XLSX cell type is unsupported')
                    if text.strip():
                        result.append({'sheet': name, 'cell': address, 'row': int(re.search(r'\d+$', address).group()), 'text': text})
                        if len(result) > MAX_CELLS:
                            raise ValueError('XLSX exceeds cell limit')
    except (zipfile.BadZipFile, RuntimeError) as exc:
        raise ValueError('XLSX package could not be extracted') from exc
    if not result:
        raise ValueError('XLSX has no readable cells')
    return result


def extract(filename, content):
    return csv_cells(content) if filename.lower().endswith('.csv') else xlsx_cells(content)


def region_html(text, filename, sheet, cell):
    return ('<!doctype html><meta charset="utf-8"><title>Spreadsheet cell</title><main><h1>Spreadsheet cell</h1><p><strong>'
            + html.escape(filename) + '</strong> — ' + html.escape(sheet) + '!' + html.escape(cell)
            + '</p><blockquote>' + html.escape(text) + '</blockquote></main>').encode()


def policy_values(graph, field, unit=None, choices=None, excluded_version_ids=()):
    """Read field/value rows only when their column labels and units identify the value."""
    cells = [node for node in graph['nodes'] if node['type'] == 'source_region'
             and node.get('format') in ('csv', 'xlsx')
             and node['source_version_id'] not in excluded_version_ids]
    by_table = {}
    for cell in cells:
        key = (cell['source_version_id'], cell['sheet'])
        by_table.setdefault(key, {}).setdefault(cell['row'], {})[re.match(r'[A-Z]+', cell['cell']).group()] = cell
    values = []
    for rows in by_table.values():
        for header_row, headers in rows.items():
            labels = {name: cell['text'].strip().lower() for name, cell in headers.items()}
            field_column = next((name for name, label in labels.items() if label == 'field'), None)
            value_column = next((name for name, label in labels.items() if label == 'value'), None)
            unit_column = next((name for name, label in labels.items() if label == 'unit'), None)
            if not field_column or not value_column:
                continue
            for row_number, row in rows.items():
                if row_number <= header_row or row.get(field_column, {}).get('text', '').strip().lower() != field:
                    continue
                value_cell = row.get(value_column)
                if not value_cell:
                    continue
                raw = value_cell['text'].strip()
                if unit is not None:
                    if not unit_column or row.get(unit_column, {}).get('text', '').strip().upper() != unit:
                        continue
                    try:
                        value = Decimal(raw)
                    except InvalidOperation:
                        continue
                else:
                    value = raw.lower()
                    if choices is None or value not in choices:
                        continue
                values.append((value_cell, value))
    return values


def matching_cells(question, graph):
    """Find cells whose named row and column both address the question."""
    cells = [n for n in graph['nodes'] if n['type'] == 'source_region' and n.get('format') in ('csv', 'xlsx')]
    terms = set(re.findall(r'[a-z0-9]+', question.lower())) - STOPWORDS
    by_row = {}
    by_column = {}
    for cell in cells:
        letters = re.match(r'[A-Z]+', cell['cell']).group()
        by_row.setdefault((cell['source_version_id'], cell['sheet'], cell['row']), []).append(cell)
        if cell['row'] == 1:
            by_column[(cell['source_version_id'], cell['sheet'], letters)] = cell
    ranked = []
    for cell in cells:
        if cell['row'] == 1:
            continue
        letters = re.match(r'[A-Z]+', cell['cell']).group()
        row = by_row[(cell['source_version_id'], cell['sheet'], cell['row'])]
        header = by_column.get((cell['source_version_id'], cell['sheet'], letters))
        row_words = set(re.findall(r'[a-z0-9]+', ' '.join(c['text'].lower() for c in row if c is not cell)))
        header_words = set(re.findall(r'[a-z0-9]+', header['text'].lower())) if header else set()
        row_score = len(terms & row_words)
        col_score = len(terms & header_words)
        if row_score and col_score:
            ranked.append((row_score + col_score, cell, header))
    return ranked


def decide(question, graph, decision_id, version_ids):
    ranked = matching_cells(question, graph)
    record = {'id': decision_id, 'selected_source_version_ids': version_ids, 'graph': graph,
              'material_claims': [], 'used_evidence': [], 'rule_checks': [], 'outcome': None}
    graph['nodes'].append({'id': decision_id, 'type': 'decision'})
    if not ranked:
        record.update(status='needs_evidence', answer='No selected spreadsheet row and column directly answer the question. Ask about a named row and column or provide a clearer source.')
        return record
    ranked.sort(key=lambda item: item[0], reverse=True)
    considered = [evidence_ref(cell) for _, cell, _ in ranked]
    record['counterevidence_search'] = {'query': question,
                                        'retrieved_region_ids': [ref['source_region_id'] for ref in considered]}
    record['considered_evidence'] = considered
    conflicting = [cell for _, cell, _ in ranked if cell['text'] != ranked[0][1]['text']]
    if conflicting:
        record['opposing_evidence'] = [evidence_ref(ranked[0][1]), *[evidence_ref(cell) for cell in conflicting]]
        record['prerequisites'] = [{'field': question, 'status': 'disputed',
                                    'source_region_ids': [ref['source_region_id'] for ref in record['opposing_evidence']]}]
        conflict_id = 'conflict:' + decision_id
        graph['nodes'].append({'id': conflict_id, 'type': 'conflict', 'status': 'disputed'})
        graph['edges'].extend({'from': ref['source_region_id'], 'to': conflict_id, 'type': 'opposes'}
                              for ref in record['opposing_evidence'])
        record.update(status='indeterminate', answer='Selected spreadsheet cells disagree or match equally; review the source cells.')
        return record
    _, cell, header = ranked[0]
    claim_id = 'claim:' + decision_id
    record.update(status='answered', answer=f'The selected spreadsheet states {header["text"]} for the matching row is {cell["text"]} ({cell["sheet"]}!{cell["cell"]}).')
    record['used_evidence'].append({'source_region_id': cell['id'], 'source_version_id': cell['source_version_id'],
                                    'sheet': cell['sheet'], 'cell': cell['cell'], 'text': cell['text'],
                                    'viewer_url': '/api/source-regions/' + cell['id'], 'role': 'used'})
    record['material_claims'].append({'id': claim_id, 'text': cell['text'], 'status': 'supported', 'source_region_id': cell['id']})
    graph['nodes'].append({'id': claim_id, 'type': 'material_claim', 'text': cell['text']})
    graph['edges'].extend([{'from': cell['id'], 'to': claim_id, 'type': 'supports'},
                           {'from': claim_id, 'to': decision_id, 'type': 'used_in'}])
    return record
