"""Bounded, source-grounded DOCX policy checks.

Only the documented complete-rule sentence is executable. This parser is not a
general natural-language policy interpreter.
"""

import html
import re
import xml.etree.ElementTree as ET
import zipfile
from decimal import Decimal
from io import BytesIO

from trustchain.audit import record_policy_search
from trustchain.spreadsheet import policy_values


NS = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
RULE = re.compile(
    r'^Approve applications when (?P<field>[a-z][a-z ]{2,50}) is '
    r'(?P<comparator>at least|at most|greater than|less than) '
    r'(?P<threshold>\d+(?:\.\d+)?) (?P<unit>[A-Za-z]{2,10}); otherwise reject\.$', re.I)
COMPARATORS = {'at least': '>=', 'at most': '<=', 'greater than': '>', 'less than': '<'}
PRIORITY_EXCEPTION = re.compile(
    r'^Reject applications when (?P<field>[a-z][a-z ]{2,50}) is yes; '
    r'this exception takes priority over the approval rule\.$', re.I)


def display_number(value):
    """Keep decimal precision visible in the JSON decision record."""
    return int(value) if value.as_tuple().exponent >= 0 else str(value)


def extract_docx(data):
    """Return numbered paragraphs from a bounded WordprocessingML package."""
    try:
        with zipfile.ZipFile(BytesIO(data)) as archive:
            names = archive.namelist()
            if len(names) > 1000 or 'word/document.xml' not in names:
                raise ValueError('DOCX has no document')
            info = archive.getinfo('word/document.xml')
            if info.file_size > 2_000_000:
                raise ValueError('DOCX document is too large')
            root = ET.fromstring(archive.read(info))
    except (zipfile.BadZipFile, KeyError, ET.ParseError, RuntimeError) as exc:
        raise ValueError('DOCX could not be extracted') from exc
    result = []
    for paragraph in root.iter(NS + 'p'):
        value = ''.join(node.text or '' for node in paragraph.iter(NS + 't')).strip()
        if value:
            result.append({'paragraph': len(result) + 1, 'start': 0, 'end': len(value), 'text': value})
    if not result:
        raise ValueError('DOCX has no readable text')
    return result


def decide(question, graph, decision_id, version_ids):
    """Check one complete rule against a cited application value."""
    docx_regions = [node for node in graph['nodes'] if node['type'] == 'source_region'
                    and node.get('format') == 'docx']
    candidates = [(region, RULE.fullmatch(region['text'].strip())) for region in docx_regions]
    rules = [(region, match) for region, match in candidates if match]
    exceptions = [(region, PRIORITY_EXCEPTION.fullmatch(region['text'].strip())) for region in docx_regions]
    priority_exceptions = [(region, match) for region, match in exceptions if match]
    exception_ids = {region['id'] for region, _ in priority_exceptions}
    unsupported_rules = [region for region, match in candidates if not match and region['id'] not in exception_ids and
                         re.search(r'\b(approve|approval|reject|except|unless|must|shall|required|mandatory|eligible|only)\b',
                                   region['text'], re.I)]
    record = {'id': decision_id, 'selected_source_version_ids': version_ids,
              'graph': graph, 'material_claims': [], 'used_evidence': [],
              'rule_checks': [], 'outcome': None}
    def cite(region, role):
        location = ({'sheet': region['sheet'], 'cell': region['cell']} if 'cell' in region else
                    {'paragraph': region['paragraph']})
        record['used_evidence'].append({'source_region_id': region['id'],
                                        'source_version_id': region['source_version_id'],
                                        **location, 'text': region['text'],
                                        'viewer_url': '/api/source-regions/' + region['id'], 'role': role})

    graph['nodes'].append({'id': decision_id, 'type': 'decision'})
    if len(rules) != 1 or len(priority_exceptions) > 1 or unsupported_rules:
        for region in unsupported_rules:
            graph['nodes'].append({'id': 'candidate:' + region['id'], 'type': 'candidate_rule',
                                   'status': 'unsupported', 'text': region['text']})
            graph['edges'].append({'from': region['id'], 'to': 'candidate:' + region['id'], 'type': 'proposes'})
            cite(region, 'unsupported_policy')
        record.update(status='indeterminate', answer='The selected policy cannot be faithfully checked by the supported rule grammar. Review the cited wording.',
                      rule_checks=[{'status': 'indeterminate', 'reason': 'No unique, complete supported policy rule'}])
        return record

    rule_region, match = rules[0]
    field = match.group('field').strip().lower()
    unit = match.group('unit').upper()
    threshold = Decimal(match.group('threshold'))
    display_threshold = display_number(threshold)
    operator = COMPARATORS[match.group('comparator').lower()]
    rule_id = 'rule:' + rule_region['id']
    graph['nodes'].append({'id': rule_id, 'type': 'rule_interpretation', 'status': 'validated',
                           'text': rule_region['text'], 'operator': operator, 'field': field,
                           'threshold': display_threshold, 'unit': unit})
    graph['edges'].append({'from': rule_region['id'], 'to': rule_id, 'type': 'supports'})
    cite(rule_region, 'rule')
    fact_pattern = re.compile(r'^' + re.escape(field) + r':\s*(\d+(?:\.\d+)?)\s+' + re.escape(unit) + r'\.$', re.I)
    facts = [(region, Decimal(value.group(1))) for region in docx_regions
             if region['source_version_id'] != rule_region['source_version_id']
             for value in [fact_pattern.fullmatch(region['text'].strip())] if value]
    facts.extend(policy_values(graph, field, unit=unit,
                               excluded_version_ids={rule_region['source_version_id']}))
    record_policy_search(record, field, facts)
    check = {'id': 'check:' + decision_id, 'kind': 'base', 'status': 'indeterminate', 'rule_id': rule_id,
             'rule_region_id': rule_region['id'], 'operator': operator,
             'threshold': display_threshold, 'unit': unit, 'field': field}
    graph['nodes'].append({'id': check['id'], 'type': 'rule_check'})
    graph['edges'].append({'from': rule_id, 'to': check['id'], 'type': 'applies'})
    record['rule_checks'].append(check)
    if not facts:
        check['reason'] = 'No supported application value for ' + field
        record.update(status='needs_evidence', answer='Provide an application passage stating ' + field + ' in ' + unit + '.')
        return record
    if len({value for _, value in facts}) != 1:
        check['status'] = 'conflicting'
        check['reason'] = 'Selected application passages disagree'
        for region, _ in facts:
            cite(region, 'conflicting_application_fact')
        record.update(status='indeterminate', answer='Application values conflict; review the cited passages.')
        return record
    fact_region, observed = facts[0]
    display_observed = display_number(observed)
    fact_id = 'fact:' + fact_region['id']
    graph['nodes'].append({'id': fact_id, 'type': 'validated_claim', 'status': 'supported',
                           'field': field, 'value': display_observed, 'unit': unit})
    graph['edges'].extend([{'from': fact_region['id'], 'to': fact_id, 'type': 'supports'},
                           {'from': fact_id, 'to': check['id'], 'type': 'applies'}])
    passed = {'>=': observed >= threshold, '<=': observed <= threshold,
              '>': observed > threshold, '<': observed < threshold}[operator]
    outcome = 'approved' if passed else 'rejected'
    check.update(status='satisfied' if passed else 'violated', observed_value=display_observed,
                 application_region_id=fact_region['id'])
    cite(fact_region, 'application_fact')
    proof_check_id = check['id']
    if priority_exceptions:
        exception_region, exception_match = priority_exceptions[0]
        exception_field = exception_match.group('field').strip().lower()
        exception_rule_id = 'rule:' + exception_region['id']
        exception_check_id = 'exception-check:' + decision_id
        priority_check_id = 'priority-check:' + decision_id
        graph['nodes'].append({'id': exception_rule_id, 'type': 'rule_interpretation',
                               'status': 'validated', 'text': exception_region['text'],
                               'field': exception_field, 'priority_over': rule_id})
        graph['edges'].append({'from': exception_region['id'], 'to': exception_rule_id, 'type': 'supports'})
        cite(exception_region, 'exception_rule')
        cite(exception_region, 'priority')
        exception_check = {'id': exception_check_id, 'kind': 'exception', 'rule_id': exception_rule_id,
                           'rule_region_id': exception_region['id'], 'field': exception_field,
                           'status': 'indeterminate'}
        priority_check = {'id': priority_check_id, 'kind': 'priority', 'status': 'indeterminate',
                          'winner_rule_id': exception_rule_id, 'loser_rule_id': rule_id,
                          'priority_region_id': exception_region['id']}
        record['rule_checks'].extend([exception_check, priority_check])
        graph['nodes'].extend([{'id': exception_check_id, 'type': 'rule_check'},
                               {'id': priority_check_id, 'type': 'rule_check'}])
        graph['edges'].extend([{'from': exception_rule_id, 'to': exception_check_id, 'type': 'applies'},
                               {'from': exception_check_id, 'to': priority_check_id, 'type': 'applies'},
                               {'from': check['id'], 'to': priority_check_id, 'type': 'compared_with'},
                               {'from': exception_region['id'], 'to': priority_check_id, 'type': 'supports_priority'}])
        exception_fact_pattern = re.compile(r'^' + re.escape(exception_field) + r':\s*(yes|no)\.$', re.I)
        exception_facts = [(region, value.group(1).lower()) for region in docx_regions
                           if region['source_version_id'] != exception_region['source_version_id']
                           for value in [exception_fact_pattern.fullmatch(region['text'].strip())] if value]
        exception_facts.extend(policy_values(graph, exception_field, choices={'yes', 'no'},
                                             excluded_version_ids={exception_region['source_version_id']}))
        record_policy_search(record, exception_field, exception_facts, additional=True)
        if not exception_facts:
            exception_check['reason'] = 'No supported application value for ' + exception_field
            priority_check['reason'] = 'Exception applicability is unknown'
            record.update(status='needs_evidence', answer='Provide an application passage stating ' + exception_field + ' as yes or no.')
            return record
        if len({value for _, value in exception_facts}) != 1:
            exception_check.update(status='conflicting', reason='Selected application passages disagree')
            priority_check.update(status='conflicting', reason='Exception applicability is disputed')
            for region, _ in exception_facts:
                cite(region, 'conflicting_exception_fact')
            record.update(status='indeterminate', answer='Exception values conflict; review the cited passages.')
            return record
        exception_fact_region, exception_value = exception_facts[0]
        exception_fact_id = 'fact:' + exception_fact_region['id']
        graph['nodes'].append({'id': exception_fact_id, 'type': 'validated_claim',
                               'status': 'supported', 'field': exception_field, 'value': exception_value})
        graph['edges'].extend([{'from': exception_fact_region['id'], 'to': exception_fact_id, 'type': 'supports'},
                               {'from': exception_fact_id, 'to': exception_check_id, 'type': 'applies'}])
        cite(exception_fact_region, 'exception_fact')
        exception_check.update(status='satisfied' if exception_value == 'yes' else 'violated',
                               observed_value=exception_value, application_region_id=exception_fact_region['id'])
        priority_check['status'] = 'satisfied' if exception_value == 'yes' and passed else 'indeterminate'
        if priority_check['status'] == 'satisfied':
            outcome = 'rejected'
            proof_check_id = priority_check_id
        else:
            priority_check['reason'] = 'No competing approval and applicable exception'
    claim_id = 'claim:' + decision_id
    record.update(status='answered', outcome=outcome,
                  answer=(f'The application is {outcome} because the cited priority exception applies despite the base rule being satisfied.'
                          if proof_check_id != check['id'] else
                          f'The application is {outcome} under the cited rule: {field} is {observed:g} {unit}; the rule checks {operator} {threshold:g} {unit}.'),
                  material_claims=[{'id': claim_id, 'text': f'Application {outcome}', 'status': 'supported',
                                    'proof_check_id': proof_check_id}])
    graph['nodes'].append({'id': claim_id, 'type': 'material_claim', 'text': f'Application {outcome}'})
    graph['edges'].extend([{'from': proof_check_id, 'to': claim_id, 'type': 'proves'},
                           {'from': claim_id, 'to': decision_id, 'type': 'used_in'}])
    return record


def region_html(text, filename, paragraph, location='paragraph'):
    return ('<!doctype html><meta charset="utf-8"><title>Source passage</title>'
            '<main><h1>Source passage</h1><p><strong>' + html.escape(filename) +
            '</strong> — ' + html.escape(location) + ' ' + str(paragraph) + '</p><blockquote>' + html.escape(text) + '</blockquote></main>').encode()
