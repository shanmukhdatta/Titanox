import base64
import unittest

import test_docx_policy_flow as docx_flow
import test_pdf_flow as pdf_flow
import test_spreadsheet_flow as sheet_flow


class InspectionExportFlowTest(unittest.TestCase):
    setUp = docx_flow.DocxPolicyFlowTest.setUp
    tearDown = docx_flow.DocxPolicyFlowTest.tearDown
    request = docx_flow.DocxPolicyFlowTest.request
    upload = docx_flow.DocxPolicyFlowTest.upload
    decide = docx_flow.DocxPolicyFlowTest.decide

    def test_decision_graph_region_and_exports_agree(self):
        policy, _ = self.upload('policy.docx', 'Approve applications when annual income is at least 50000 USD; otherwise reject.')
        application, _ = self.upload('application.docx', 'Annual income: 62000 USD.')
        decision = self.decide(policy, application)
        base = f"/api/decisions/{decision['id']}"
        status, inspection = self.request('GET', base + '/inspection')
        self.assertEqual(status, 200)
        self.assertEqual(inspection['answer'], decision['answer'])
        self.assertEqual(inspection['status'], decision['status'])
        self.assertEqual(inspection['rule_checks'], decision['rule_checks'])
        self.assertEqual(inspection['evidence']['used'], decision['used_evidence'])
        self.assertEqual({item['source_region_id'] for item in inspection['evidence']['retrieved']},
                         {item['source_region_id'] for item in decision['considered_evidence']})
        self.assertEqual(inspection['evidence']['opposing'], [])
        self.assertEqual(inspection['evidence']['excluded'], [])
        focused_ids = {node['id'] for node in inspection['focused_graph']['nodes']}
        self.assertTrue(set(decision['proof_obligations'][0]['path']) | {decision['id']} <= focused_ids)
        self.assertTrue(focused_ids <= {node['id'] for node in decision['graph']['nodes']})
        region = inspection['evidence']['used'][0]
        status, passage = self.request('GET', '/api/source-regions/' + region['source_region_id'])
        self.assertEqual(status, 200)
        self.assertIn(region['text'].encode(), passage)
        self.assertEqual(self.request('GET', base + '/audit.json')[1]['inspection'], inspection)
        audit = self.request('GET', base + '/audit.json')[1]
        self.assertEqual(audit['schema_version'], 1)
        self.assertEqual(audit['decision_record'], decision)
        status, report = self.request('GET', base + '/report.txt')
        self.assertEqual(status, 200)
        for value in (decision['answer'], region['text'], decision['rule_checks'][0]['status'], decision['id']):
            self.assertIn(value.encode(), report)

    def test_conflict_and_private_exports(self):
        policy, _ = self.upload('policy.docx', 'Approve applications when annual income is at least 50000 USD; otherwise reject.')
        application, _ = self.upload('application.docx', 'Annual income: 62000 USD.', 'Annual income: 42000 USD.')
        decision = self.decide(policy, application)
        base = f"/api/decisions/{decision['id']}"
        inspection = self.request('GET', base + '/inspection')[1]
        self.assertEqual(len(inspection['evidence']['opposing']), 2)
        self.assertEqual(inspection['evidence']['used'], decision['used_evidence'])
        self.assertEqual(inspection['proof_obligations'], [])
        self.request('POST', '/api/signup', {'email': 'other@example.com', 'password': 'another passphrase'})
        for suffix in ('/inspection', '/audit.json', '/report.txt'):
            self.assertEqual(self.request('GET', base + suffix)[0], 404)
        for suffix in ('/inspection', '/audit.json', '/report.txt'):
            self.assertEqual(self.request('GET', base + suffix)[1]['error'], 'Decision not found')

    def test_workspace_exposes_decision_inspection_controls(self):
        status, html = self.request('GET', '/')
        self.assertEqual(status, 200)
        self.assertIn(b'Inspect Evidence Graph', html)
        self.assertIn(b'decision-inspection', html)
        self.assertIn(b'/static/inspection.js', html)

    def test_pdf_region_inspection_names_the_page(self):
        pdf = pdf_flow.PdfFlowTest.pdf('Maximum cost is 500 USD.')
        source = self.request('POST', '/api/sources', {
            'filename': 'limit.pdf', 'content_base64': base64.b64encode(pdf).decode()})[1]
        session = self.request('POST', '/api/sessions', {'question': 'What is the maximum cost?'})[1]
        self.request('POST', f"/api/sessions/{session['id']}/sources",
                     {'source_version_ids': [source['version_id']]})
        decision = self.request('POST', f"/api/sessions/{session['id']}/answer", {})[1]
        view = self.request('GET', f"/api/decisions/{decision['id']}/inspection")[1]
        region = view['evidence']['used'][0]
        self.assertEqual(region['page'], 1)
        status, passage = self.request('GET', '/api/source-regions/' + region['source_region_id'])
        self.assertEqual(status, 200)
        self.assertIn(b'page 1', passage)
        self.assertIn(region['text'].encode(), passage)


class SpreadsheetInspectionFlowTest(unittest.TestCase):
    setUp = sheet_flow.SpreadsheetFlowTest.setUp
    tearDown = sheet_flow.SpreadsheetFlowTest.tearDown
    request = sheet_flow.SpreadsheetFlowTest.request
    upload = sheet_flow.SpreadsheetFlowTest.upload
    decide = sheet_flow.SpreadsheetFlowTest.decide

    def test_csv_and_xlsx_region_labels_match_viewer_and_exports(self):
        for filename, content, location in (
            ('budget.csv', b'Item,Cost\nParking,450\n', 'CSV!B2'),
            ('budget.xlsx', sheet_flow.xlsx(), 'Budget!B2'),
        ):
            with self.subTest(filename=filename):
                source = self.upload(filename, content)[1]
                decision = self.decide(source)
                base = f"/api/decisions/{decision['id']}"
                view = self.request('GET', base + '/inspection')[1]
                ref = view['evidence']['available'][3]
                self.assertEqual(f"{ref['sheet']}!{ref['cell']}", location)
                self.assertIn(location.encode(), self.request('GET', ref['region_url'])[1])
                self.assertEqual(view['evidence']['used'][0]['cell'], 'B2')
                self.assertEqual(self.request('GET', base + '/audit.json')[1]['inspection'], view)
                self.assertIn(location.encode(), self.request('GET', base + '/report.txt')[1])


if __name__ == '__main__':
    unittest.main()
