import base64
import io
import unittest
import zipfile

import test_docx_policy_flow as docx_flow


def application_xlsx(value):
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, 'w') as archive:
        archive.writestr('xl/workbook.xml', '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="Application" sheetId="1" r:id="rId1"/></sheets></workbook>')
        archive.writestr('xl/_rels/workbook.xml.rels', '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Target="worksheets/sheet1.xml" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet"/></Relationships>')
        archive.writestr('xl/worksheets/sheet1.xml', '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData><row r="1"><c r="A1" t="inlineStr"><is><t>Field</t></is></c><c r="B1" t="inlineStr"><is><t>Value</t></is></c><c r="C1" t="inlineStr"><is><t>Unit</t></is></c></row><row r="2"><c r="A2" t="inlineStr"><is><t>Annual income</t></is></c><c r="B2"><v>' + value + '</v></c><c r="C2" t="inlineStr"><is><t>USD</t></is></c></row></sheetData></worksheet>')
    return stream.getvalue()


class MixedPolicySpreadsheetFlowTest(unittest.TestCase):
    setUp = docx_flow.DocxPolicyFlowTest.setUp
    tearDown = docx_flow.DocxPolicyFlowTest.tearDown
    request = docx_flow.DocxPolicyFlowTest.request

    def upload_bytes(self, filename, content):
        status, source = self.request('POST', '/api/sources', {
            'filename': filename, 'content_base64': base64.b64encode(content).decode()})
        self.assertEqual(status, 201)
        return source

    def decide(self, sources):
        _, session = self.request('POST', '/api/sessions', {
            'question': 'Should this application be approved under the policy?'})
        self.assertEqual(self.request('POST', f"/api/sessions/{session['id']}/sources", {
            'source_version_ids': [source['version_id'] for source in sources]})[0], 200)
        status, decision = self.request('POST', f"/api/sessions/{session['id']}/answer", {})
        self.assertEqual(status, 201)
        return decision

    def test_docx_rule_uses_csv_application_cell_in_proof_path(self):
        policy = self.upload_bytes('policy.docx', docx_flow.docx(
            'Approve applications when annual income is at least 50000 USD; otherwise reject.'))
        application = self.upload_bytes('application.csv', b'Field,Value,Unit\nAnnual income,62000,USD\n')

        decision = self.decide([policy, application])

        self.assertEqual((decision['status'], decision['outcome']), ('answered', 'approved'))
        self.assertEqual(decision['rule_checks'][0]['observed_value'], 62000)
        regions = {e['source_version_id']: e for e in decision['used_evidence']}
        self.assertEqual(set(regions), {policy['version_id'], application['version_id']})
        cell = regions[application['version_id']]
        self.assertEqual((cell['sheet'], cell['cell'], cell['text']), ('CSV', 'B2', '62000'))
        self.assertIn(b'CSV!B2', self.request('GET', cell['viewer_url'])[1])
        self.assertIn(regions[policy['version_id']]['source_region_id'], decision['proof_obligations'][0]['path'])
        self.assertIn(cell['source_region_id'], decision['proof_obligations'][0]['path'])
        status, inspection = self.request('GET', f"/api/decisions/{decision['id']}/inspection")
        self.assertEqual(status, 200)
        focused = {node['id'] for node in inspection['focused_graph']['nodes']}
        self.assertIn(regions[policy['version_id']]['source_region_id'], focused)
        self.assertIn(cell['source_region_id'], focused)
        self.assertEqual(self.request('GET', f"/api/decisions/{decision['id']}/audit.json")[1]['inspection'], inspection)
        self.assertEqual(self.request('GET', f"/api/decisions/{decision['id']}")[1], decision)

    def test_docx_rule_uses_xlsx_application_cell_in_proof_path(self):
        policy = self.upload_bytes('policy.docx', docx_flow.docx(
            'Approve applications when annual income is at least 50000 USD; otherwise reject.'))
        application = self.upload_bytes('application.xlsx', application_xlsx('42000'))

        decision = self.decide([policy, application])

        self.assertEqual((decision['status'], decision['outcome']), ('answered', 'rejected'))
        self.assertEqual(decision['rule_checks'][0]['status'], 'violated')
        cell = next(item for item in decision['used_evidence'] if item['source_version_id'] == application['version_id'])
        self.assertEqual((cell['sheet'], cell['cell'], cell['text']), ('Application', 'B2', '42000'))
        self.assertIn(b'Application!B2', self.request('GET', cell['viewer_url'])[1])
        self.assertIn(cell['source_region_id'], decision['proof_obligations'][0]['path'])

    def test_docx_and_csv_application_values_conflict(self):
        policy = self.upload_bytes('policy.docx', docx_flow.docx(
            'Approve applications when annual income is at least 50000 USD; otherwise reject.'))
        prose = self.upload_bytes('application.docx', docx_flow.docx('Annual income: 62000 USD.'))
        sheet = self.upload_bytes('application.csv', b'Field,Value,Unit\nAnnual income,42000,USD\n')

        decision = self.decide([policy, prose, sheet])

        self.assertEqual((decision['status'], decision['outcome']), ('indeterminate', None))
        self.assertEqual(decision['rule_checks'][0]['status'], 'conflicting')
        self.assertEqual(decision['prerequisites'][0]['status'], 'disputed')
        self.assertEqual(len(decision['opposing_evidence']), 2)
        cell = next(item for item in decision['opposing_evidence'] if item['source_version_id'] == sheet['version_id'])
        self.assertEqual((cell['sheet'], cell['cell']), ('CSV', 'B2'))
        self.assertIn(b'CSV!B2', self.request('GET', cell['viewer_url'])[1])
        self.assertEqual(decision['material_claims'], [])

    def test_spreadsheet_without_matching_unit_keeps_fact_unknown(self):
        policy = self.upload_bytes('policy.docx', docx_flow.docx(
            'Approve applications when annual income is at least 50000 USD; otherwise reject.'))
        sheet = self.upload_bytes('application.csv', b'Field,Value,Unit\nAnnual income,62000,EUR\n')

        decision = self.decide([policy, sheet])

        self.assertEqual((decision['status'], decision['outcome']), ('needs_evidence', None))
        self.assertEqual(decision['prerequisites'][0]['status'], 'unknown')
        self.assertEqual(decision['material_claims'], [])
