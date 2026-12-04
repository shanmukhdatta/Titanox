import base64
import json
import unittest

from test_docx_policy_flow import DocxPolicyFlowTest, docx


class PrivateDataControlFlowTest(unittest.TestCase):
    setUp = DocxPolicyFlowTest.setUp
    tearDown = DocxPolicyFlowTest.tearDown
    request = DocxPolicyFlowTest.request
    upload = DocxPolicyFlowTest.upload
    decide = DocxPolicyFlowTest.decide

    def test_export_and_delete_source_marks_retained_audit_gap(self):
        policy, original = self.upload('policy.docx', 'Approve applications when annual income is at least 50000 USD; otherwise reject.')
        application, _ = self.upload('application.docx', 'Annual income: 62000 USD.')
        decision = self.decide(policy, application)
        session_id = decision['session_id']
        region_id = next(ref['source_region_id'] for ref in decision['used_evidence']
                         if ref['source_version_id'] == policy['version_id'])
        status, export = self.request('GET', f"/api/sources/{policy['id']}/export.json")
        self.assertEqual(status, 200)
        self.assertEqual(base64.b64decode(export['versions'][0]['content_base64']), original)
        self.assertEqual(self.request('GET', f'/api/sessions/{session_id}/export.json')[0], 200)
        status, impact = self.request('GET', f"/api/sources/{policy['id']}/deletion-impact")
        self.assertEqual(status, 200)
        self.assertIn(decision['id'], [item['id'] for item in impact['affected_decisions']])
        self.assertEqual(self.request('DELETE', f"/api/sources/{policy['id']}")[0], 200)
        for path in (f"/api/sources/{policy['id']}/export.json",
                     f"/api/sources/{policy['id']}/versions",
                     f"/api/source-versions/{policy['version_id']}/file",
                     f'/api/source-regions/{region_id}'):
            self.assertEqual(self.request('GET', path)[0], 404)
        saved = self.request('GET', f"/api/decisions/{decision['id']}")[1]
        self.assertEqual(saved['evidence_gaps'][0]['source_version_id'], policy['version_id'])
        self.assertEqual(saved['used_evidence'], [])
        self.assertNotIn('viewer_url', json.dumps(saved))
        self.assertNotIn('Approve applications', json.dumps(saved))
        audit = self.request('GET', f"/api/decisions/{decision['id']}/audit.json")[1]
        self.assertEqual(audit['inspection']['evidence_gaps'], saved['evidence_gaps'])
        self.assertNotIn('Approve applications', json.dumps(audit))
        self.assertIn(b'evidence gap', self.request('GET', f"/api/decisions/{decision['id']}/report.txt")[1].lower())
        self.assertNotIn(policy['version_id'], self.request('GET', f'/api/sessions/{session_id}')[1]['selected_source_version_ids'])

    def test_delete_session_and_decision_and_owner_isolation(self):
        source, _ = self.upload('policy.docx', 'Approve applications when annual income is at least 50000 USD; otherwise reject.')
        app, _ = self.upload('application.docx', 'Annual income: 62000 USD.')
        decision = self.decide(source, app)
        session_id = decision['session_id']
        self.request('POST', '/api/signup', {'email': 'other@example.com', 'password': 'another passphrase'})
        for path in (f"/api/sources/{source['id']}/export.json", f"/api/sources/{source['id']}/deletion-impact",
                     f'/api/sessions/{session_id}/export.json'):
            self.assertEqual(self.request('GET', path)[0], 404)
        for path in (f"/api/sources/{source['id']}", f'/api/sessions/{session_id}', f"/api/decisions/{decision['id']}"):
            self.assertEqual(self.request('DELETE', path)[0], 404)
        self.request('POST', '/api/signin', {'email': 'a@example.com', 'password': 'private passphrase'})
        self.assertEqual(self.request('DELETE', f"/api/decisions/{decision['id']}")[0], 200)
        self.assertEqual(self.request('GET', f"/api/decisions/{decision['id']}")[0], 404)
        self.assertEqual(self.request('DELETE', f'/api/sessions/{session_id}')[0], 200)
        self.assertEqual(self.request('GET', f'/api/sessions/{session_id}')[0], 404)
        self.assertEqual(self.request('GET', '/api/sources')[1]['sources'].__len__(), 2)

    def test_deleting_source_removes_replacement_versions_and_ui_offers_controls(self):
        source, _ = self.upload('original.docx', 'Annual income: 62000 USD.')
        replacement = self.request('POST', f"/api/sources/{source['id']}/versions", {
            'filename': 'replacement.docx',
            'content_base64': base64.b64encode(docx('Annual income: 71000 USD.')).decode(),
        })[1]
        self.assertEqual(len(self.request('GET', f"/api/sources/{source['id']}/export.json")[1]['versions']), 2)
        self.assertEqual(self.request('DELETE', f"/api/sources/{source['id']}")[0], 200)
        for version_id in (source['version_id'], replacement['version_id']):
            self.assertEqual(self.request('GET', f'/api/source-versions/{version_id}/file')[0], 404)
        html = self.request('GET', '/')[1]
        for control in (b'Export Source and all versions', b'Delete Source', b'Export Session JSON',
                        b'Delete Session', b'Delete Decision', b'deletion-impact'):
            self.assertIn(control, html)


if __name__ == '__main__':
    unittest.main()
