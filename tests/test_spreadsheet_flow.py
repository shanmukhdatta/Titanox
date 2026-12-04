import base64
import io
import json
import unittest
import zipfile
from test_pdf_flow import PdfFlowTest
from pathlib import Path
from tempfile import TemporaryDirectory

from test_pdf_flow import Server, Transport
from trustchain.app import AppHandler, _initialize


def xlsx(value='450'):
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, 'w') as z:
        z.writestr('xl/workbook.xml', '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="Budget" sheetId="1" r:id="rId1"/></sheets></workbook>')
        z.writestr('xl/_rels/workbook.xml.rels', '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Target="worksheets/sheet1.xml" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet"/></Relationships>')
        z.writestr('xl/worksheets/sheet1.xml', '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData><row r="1"><c r="A1" t="inlineStr"><is><t>Item</t></is></c><c r="B1" t="inlineStr"><is><t>Cost</t></is></c></row><row r="2"><c r="A2" t="inlineStr"><is><t>Parking</t></is></c><c r="B2"><v>' + value + '</v></c></row></sheetData></worksheet>')
    return stream.getvalue()


class SpreadsheetFlowTest(unittest.TestCase):
    def setUp(self):
        self.directory = TemporaryDirectory()
        db_path = Path(self.directory.name) / 'app.sqlite3'
        _initialize(db_path)
        self.server = Server(db_path)
        self.cookie = ''
        self.assertEqual(self.request('POST', '/api/signup', {'email': 'sheet@example.com', 'password': 'private passphrase'})[0], 201)

    def tearDown(self):
        self.directory.cleanup()

    def request(self, method, path, body=None):
        data = json.dumps(body).encode() if body is not None else b''
        headers = [f'{method} {path} HTTP/1.1', 'Host: localhost', f'Content-Length: {len(data)}']
        if self.cookie:
            headers.append(f'Cookie: {self.cookie}')
        transport = Transport(('\r\n'.join(headers) + '\r\n\r\n').encode() + data)
        AppHandler(transport, ('127.0.0.1', 0), self.server)
        header, content = transport.output.getvalue().split(b'\r\n\r\n', 1)
        for line in header.decode().split('\r\n'):
            if line.lower().startswith('set-cookie:'):
                self.cookie = line.split(':', 1)[1].strip().split(';', 1)[0]
        return int(header.split(b' ', 2)[1]), json.loads(content) if b'application/json' in header else content

    def upload(self, filename, content):
        return self.request('POST', '/api/sources', {'filename': filename, 'content_base64': base64.b64encode(content).decode()})

    def decide(self, source):
        _, session = self.request('POST', '/api/sessions', {'question': 'What is the cost of Parking?'})
        self.assertEqual(self.request('POST', f"/api/sessions/{session['id']}/sources", {'source_version_ids': [source['version_id']]})[0], 200)
        status, decision = self.request('POST', f"/api/sessions/{session['id']}/answer", {})
        self.assertEqual(status, 201)
        return decision

    def test_csv_upload_select_question_opens_exact_cell(self):
        original = b'Item,Cost\nParking,450\nMeals,20\n'
        status, source = self.upload('budget.csv', original)
        self.assertEqual(status, 201)
        decision = self.decide(source)
        self.assertEqual(decision['status'], 'answered')
        self.assertIn('450', decision['answer'])
        evidence = decision['used_evidence'][0]
        self.assertEqual((evidence['sheet'], evidence['cell']), ('CSV', 'B2'))
        self.assertEqual(evidence['text'], '450')
        self.assertIn(b'CSV!B2', self.request('GET', evidence['viewer_url'])[1])
        self.assertEqual(self.request('GET', f"/api/source-versions/{source['version_id']}/file"), (200, original))

    def test_lower_ranked_conflicting_cell_blocks_answer(self):
        _, first = self.upload('first.csv', b'Item,Cost\nParking garage,450\n')
        _, second = self.upload('second.csv', b'Item,Cost\nParking,600\n')
        _, session = self.request('POST', '/api/sessions', {'question': 'What is the cost of Parking garage?'})
        self.request('POST', f"/api/sessions/{session['id']}/sources", {
            'source_version_ids': [first['version_id'], second['version_id']]})
        decision = self.request('POST', f"/api/sessions/{session['id']}/answer", {})[1]
        self.assertEqual(decision['status'], 'indeterminate')
        self.assertEqual(decision['material_claims'], [])
        self.assertEqual(len(decision['opposing_evidence']), 2)

    def test_unrelated_selected_sheet_does_not_hide_pdf_fact(self):
        _, sheet = self.upload('budget.csv', b'Item,Cost\nParking,450\n')
        _, pdf = self.upload('limits.pdf', PdfFlowTest.pdf('Maximum cost is 500 USD.'))
        _, session = self.request('POST', '/api/sessions', {'question': 'What is the maximum cost?'})
        self.request('POST', f"/api/sessions/{session['id']}/sources", {
            'source_version_ids': [sheet['version_id'], pdf['version_id']]})
        decision = self.request('POST', f"/api/sessions/{session['id']}/answer", {})[1]
        self.assertEqual(decision['status'], 'answered')
        self.assertIn('500 USD', decision['answer'])
        self.assertEqual(decision['used_evidence'][0]['source_version_id'], pdf['version_id'])

    def test_relevant_sheet_answers_when_unrelated_pdf_is_selected(self):
        _, sheet = self.upload('budget.csv', b'Item,Cost\nParking,450\n')
        _, pdf = self.upload('limits.pdf', PdfFlowTest.pdf('Maximum reimbursement is 500 USD.'))
        _, session = self.request('POST', '/api/sessions', {'question': 'What is the cost of Parking?'})
        self.request('POST', f"/api/sessions/{session['id']}/sources", {
            'source_version_ids': [sheet['version_id'], pdf['version_id']]})
        decision = self.request('POST', f"/api/sessions/{session['id']}/answer", {})[1]
        self.assertEqual(decision['status'], 'answered')
        self.assertIn('450', decision['answer'])
        self.assertEqual(decision['used_evidence'][0]['source_version_id'], sheet['version_id'])

    def test_xlsx_upload_select_question_opens_exact_cell(self):
        original = xlsx()
        status, source = self.upload('budget.xlsx', original)
        self.assertEqual(status, 201)
        decision = self.decide(source)
        self.assertEqual(decision['status'], 'answered')
        self.assertIn('450', decision['answer'])
        evidence = decision['used_evidence'][0]
        self.assertEqual((evidence['sheet'], evidence['cell']), ('Budget', 'B2'))
        self.assertIn(b'Budget!B2', self.request('GET', evidence['viewer_url'])[1])
        self.assertEqual(self.request('GET', f"/api/source-versions/{source['version_id']}/file"), (200, original))

    def test_uploads_above_ordinary_json_limit_and_invalid_extraction(self):
        padded = b'Item,Cost\n' + b'Other,1\n' * 9000 + b'Parking,450\n'
        self.assertEqual(self.upload('large.csv', padded)[0], 201)
        self.assertEqual(self.request('POST', '/api/sessions', {'question': 'x' * 70000})[0], 400)
        status, body = self.upload('bad.xlsx', b'PKbroken')
        self.assertEqual(status, 400)
        self.assertIn('extract', body['error'].lower())

    def test_metadata_version_keeps_navigable_cell_provenance(self):
        _, source = self.upload('budget.csv', b'Item,Cost\nParking,450\n')
        status, revised = self.request('POST', f"/api/sources/{source['id']}/metadata", {'title': 'Approved budget'})
        self.assertEqual(status, 201)
        decision = self.decide(revised)
        self.assertEqual(decision['used_evidence'][0]['cell'], 'B2')
        self.assertIn(b'CSV!B2', self.request('GET', decision['used_evidence'][0]['viewer_url'])[1])

    def test_formula_cache_is_rejected_with_explanation(self):
        content = xlsx()
        stream = io.BytesIO()
        with zipfile.ZipFile(io.BytesIO(content)) as source, zipfile.ZipFile(stream, 'w') as target:
            for item in source.infolist():
                data = source.read(item.filename)
                if item.filename.endswith('sheet1.xml'):
                    data = data.replace(b'<v>450</v>', b'<f>400+50</f><v>450</v>')
                target.writestr(item, data)
        status, response = self.upload('formulas.xlsx', stream.getvalue())
        self.assertEqual(status, 400)
        self.assertIn('Formula cells are unsupported', response['error'])

    def test_malformed_csv_does_not_create_a_source(self):
        status, response = self.upload('broken.csv', b'Item,Cost\nParking,"450\n')
        self.assertEqual(status, 400)
        self.assertIn('valid quoting', response['error'])
        self.assertEqual(self.request('GET', '/api/sources')[1]['sources'], [])

    def test_cell_viewer_and_original_are_private(self):
        _, source = self.upload('budget.csv', b'Item,Cost\nParking,450\n')
        evidence = self.decide(source)['used_evidence'][0]
        self.cookie = ''
        self.assertEqual(self.request('POST', '/api/signup', {'email': 'other@example.com', 'password': 'private passphrase'})[0], 201)
        self.assertEqual(self.request('GET', evidence['viewer_url'])[0], 404)
        self.assertEqual(self.request('GET', f"/api/source-versions/{source['version_id']}/file")[0], 404)
