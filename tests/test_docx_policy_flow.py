import base64
import io
import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

from test_pdf_flow import Server, Transport
from trustchain.app import AppHandler, _initialize


def docx(*paragraphs):
    body = ''.join(f'<w:p><w:r><w:t>{escape(text)}</w:t></w:r></w:p>' for text in paragraphs)
    document = ('<?xml version="1.0" encoding="UTF-8"?>'
                '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                f'<w:body>{body}</w:body></w:document>')
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, 'w') as archive:
        archive.writestr('[Content_Types].xml', '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"/>')
        archive.writestr('word/document.xml', document)
    return stream.getvalue()


class DocxPolicyFlowTest(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        db_path = Path(self.directory.name) / 'app.sqlite3'
        _initialize(db_path)
        self.server = Server(db_path)
        self.cookie = ''
        self.assertEqual(self.request('POST', '/api/signup', {'email': 'a@example.com', 'password': 'private passphrase'})[0], 201)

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

    def upload(self, name, *paragraphs):
        content = docx(*paragraphs)
        status, source = self.request('POST', '/api/sources', {'filename': name, 'content_base64': base64.b64encode(content).decode()})
        self.assertEqual(status, 201)
        return source, content

    def decide(self, policy, application):
        _, session = self.request('POST', '/api/sessions', {'question': 'Should this application be approved under the policy?'})
        self.request('POST', f"/api/sessions/{session['id']}/sources", {'source_version_ids': [policy['version_id'], application['version_id']]})
        status, decision = self.request('POST', f"/api/sessions/{session['id']}/answer", {})
        self.assertEqual(status, 201)
        return decision

    def test_policy_and_application_produce_sourced_symbolic_check(self):
        policy, policy_file = self.upload('policy.docx', 'Approve applications when annual income is at least 50000 USD; otherwise reject.')
        application, application_file = self.upload('application.docx', 'Annual income: 62000 USD.')
        decision = self.decide(policy, application)
        self.assertEqual(decision['status'], 'answered')
        self.assertEqual(decision['outcome'], 'approved')
        self.assertEqual(decision['rule_checks'][0]['status'], 'satisfied')
        self.assertEqual(decision['rule_checks'][0]['operator'], '>=')
        self.assertEqual(decision['rule_checks'][0]['observed_value'], 62000)
        self.assertEqual(decision['rule_checks'][0]['threshold'], 50000)
        self.assertEqual({e['paragraph'] for e in decision['used_evidence']}, {1})
        self.assertTrue(all('page' not in e for e in decision['used_evidence']))
        self.assertEqual({e['source_version_id'] for e in decision['used_evidence']}, {policy['version_id'], application['version_id']})
        self.assertTrue(all(e['source_region_id'] in {n['id'] for n in decision['graph']['nodes']} for e in decision['used_evidence']))
        self.assertTrue(any(e['type'] == 'applies' for e in decision['graph']['edges']))
        self.assertEqual(self.request('GET', f"/api/decisions/{decision['id']}")[1], decision)
        for evidence in decision['used_evidence']:
            status, passage = self.request('GET', evidence['viewer_url'])
            self.assertEqual(status, 200)
            self.assertIn(evidence['text'].encode(), passage)
            self.assertIn(b'paragraph 1', passage)
        for source, original in ((policy, policy_file), (application, application_file)):
            self.assertEqual(self.request('GET', f"/api/source-versions/{source['version_id']}/file"), (200, original))

    def test_violated_requirement_is_rejected(self):
        policy, _ = self.upload('policy.docx', 'Approve applications when annual income is at least 50000 USD; otherwise reject.')
        application, _ = self.upload('application.docx', 'Annual income: 42000 USD.')
        decision = self.decide(policy, application)
        self.assertEqual((decision['outcome'], decision['rule_checks'][0]['status']), ('rejected', 'violated'))

    def test_sourced_priority_exception_overrides_approval_with_both_paths(self):
        policy, _ = self.upload('policy.docx',
                                'Approve applications when annual income is at least 50000 USD; otherwise reject.',
                                'Reject applications when overdue debt is yes; this exception takes priority over the approval rule.')
        application, _ = self.upload('application.docx', 'Annual income: 62000 USD.', 'Overdue debt: yes.')
        decision = self.decide(policy, application)
        self.assertEqual((decision['status'], decision['outcome']), ('answered', 'rejected'))
        checks = {check['kind']: check for check in decision['rule_checks']}
        self.assertEqual((checks['base']['status'], checks['exception']['status'], checks['priority']['status']),
                         ('satisfied', 'satisfied', 'satisfied'))
        self.assertEqual(checks['priority']['winner_rule_id'], checks['exception']['rule_id'])
        self.assertEqual(checks['priority']['loser_rule_id'], checks['base']['rule_id'])
        self.assertEqual({e['paragraph'] for e in decision['used_evidence']}, {1, 2})
        self.assertEqual({e['role'] for e in decision['used_evidence']},
                         {'rule', 'application_fact', 'exception_rule', 'exception_fact', 'priority'})
        edges = {(edge['from'], edge['to'], edge['type']) for edge in decision['graph']['edges']}
        for check in checks.values():
            self.assertTrue(any(edge[1] == check['id'] for edge in edges))
        self.assertIn((checks['priority']['id'], decision['material_claims'][0]['id'], 'proves'), edges)
        self.assertEqual(self.request('GET', f"/api/decisions/{decision['id']}")[1], decision)
        for evidence in decision['used_evidence']:
            status, passage = self.request('GET', evidence['viewer_url'])
            self.assertEqual(status, 200)
            self.assertIn(evidence['text'].encode(), passage)

    def test_exception_requires_case_fact_outside_policy_source(self):
        policy, _ = self.upload('policy.docx',
                                'Approve applications when annual income is at least 50000 USD; otherwise reject.',
                                'Reject applications when overdue debt is yes; this exception takes priority over the approval rule.',
                                'Overdue debt: yes.')
        application, _ = self.upload('application.docx', 'Annual income: 62000 USD.')
        decision = self.decide(policy, application)
        self.assertEqual((decision['status'], decision['outcome']), ('needs_evidence', None))
        self.assertEqual(decision['rule_checks'][1]['status'], 'indeterminate')

    def test_ambiguous_priority_does_not_prove_a_decision(self):
        policy, _ = self.upload('policy.docx',
                                'Approve applications when annual income is at least 50000 USD; otherwise reject.',
                                'Reject applications when overdue debt is yes; this exception takes priority over the approval rule.',
                                'Reject applications when overdue taxes is yes; this exception takes priority over the approval rule.')
        application, _ = self.upload('application.docx', 'Annual income: 62000 USD.',
                                     'Overdue debt: yes.', 'Overdue taxes: no.')
        decision = self.decide(policy, application)
        self.assertEqual((decision['status'], decision['outcome']), ('indeterminate', None))
        self.assertEqual(decision['material_claims'], [])
        self.assertEqual(decision['rule_checks'][0]['status'], 'indeterminate')

    def test_replacing_docx_preserves_earlier_decision_and_changes_outcome(self):
        policy, _ = self.upload('policy.docx', 'Approve applications when annual income is at least 50000 USD; otherwise reject.')
        application, original = self.upload('application.docx', 'Annual income: 62000 USD.')
        _, session = self.request('POST', '/api/sessions', {'question': 'Should this application be approved?'})
        selection_url = f"/api/sessions/{session['id']}/sources"
        answer_url = f"/api/sessions/{session['id']}/answer"
        self.assertEqual(self.request('POST', selection_url, {
            'source_version_ids': [policy['version_id'], application['version_id']]})[0], 200)
        first = self.request('POST', answer_url, {})[1]
        self.assertEqual(first['outcome'], 'approved')

        revised = docx('Annual income: 42000 USD.')
        status, replacement = self.request('POST', f"/api/sources/{application['id']}/versions", {
            'filename': 'application-revised.docx', 'content_base64': base64.b64encode(revised).decode()})
        self.assertEqual(status, 201)
        self.assertEqual(replacement['format'], 'docx')
        self.assertNotEqual(replacement['version_id'], application['version_id'])
        self.assertEqual(self.request('GET', f"/api/source-versions/{application['version_id']}/file"), (200, original))
        self.assertEqual(self.request('GET', f"/api/source-versions/{replacement['version_id']}/file"), (200, revised))

        self.assertEqual(self.request('POST', selection_url, {
            'source_version_ids': [policy['version_id'], replacement['version_id']]})[0], 200)
        second = self.request('POST', answer_url, {})[1]
        self.assertEqual(second['outcome'], 'rejected')
        self.assertEqual(self.request('GET', f"/api/decisions/{first['id']}")[1], first)
        status, comparison = self.request('GET', f"/api/decisions/{first['id']}/compare/{second['id']}")
        self.assertEqual(status, 200)
        self.assertTrue(comparison['answer_changed'])
        self.assertEqual(comparison['source_changes'][0]['from_version_id'], application['version_id'])
        self.assertEqual(comparison['source_changes'][0]['to_version_id'], replacement['version_id'])

    def test_decimal_boundary_uses_exact_comparison_and_paragraph_location(self):
        policy, _ = self.upload('policy.docx', 'Policy heading',
                                'Approve applications when annual income is at least 1.00000000000000000001 USD; otherwise reject.')
        application, _ = self.upload('application.docx', 'Applicant data',
                                     'Annual income: 1.00000000000000000000 USD.')
        decision = self.decide(policy, application)
        self.assertEqual((decision['outcome'], decision['rule_checks'][0]['status']), ('rejected', 'violated'))
        self.assertEqual(decision['rule_checks'][0]['threshold'], '1.00000000000000000001')
        self.assertEqual(decision['rule_checks'][0]['observed_value'], '1.00000000000000000000')
        self.assertEqual({e['paragraph'] for e in decision['used_evidence']}, {2})

    def test_unsupported_policy_and_missing_fact_do_not_prove_outcome(self):
        application, _ = self.upload('application.docx', 'Annual income: 62000 USD.')
        vague, _ = self.upload('policy.docx', 'Approve applications with strong financial standing.')
        decision = self.decide(vague, application)
        self.assertEqual(decision['status'], 'indeterminate')
        self.assertEqual(decision['rule_checks'][0]['status'], 'indeterminate')

    def test_factual_question_does_not_trigger_selected_policy_decision(self):
        policy, _ = self.upload('policy.docx', 'Approve applications when annual income is at least 50000 USD; otherwise reject.')
        application, _ = self.upload('application.docx', 'Annual income: 62000 USD.')
        _, session = self.request('POST', '/api/sessions', {'question': 'What is the annual income?'})
        self.request('POST', f"/api/sessions/{session['id']}/sources", {
            'source_version_ids': [policy['version_id'], application['version_id']]})
        decision = self.request('POST', f"/api/sessions/{session['id']}/answer", {})[1]
        self.assertEqual(decision['status'], 'answered')
        self.assertIn('62000', decision['answer'])
        self.assertIsNone(decision.get('outcome'))
        self.assertEqual(decision['used_evidence'][0]['source_version_id'], application['version_id'])

        _, person_session = self.request('POST', '/api/sessions', {'question': 'Who approved this application?'})
        self.request('POST', f"/api/sessions/{person_session['id']}/sources", {
            'source_version_ids': [policy['version_id'], application['version_id']]})
        person_decision = self.request('POST', f"/api/sessions/{person_session['id']}/answer", {})[1]
        self.assertNotEqual(person_decision.get('outcome'), 'approved')
        self.assertNotIn('Application approved', person_decision['answer'])

    def test_additional_unformalized_policy_clause_blocks_approval(self):
        policy, _ = self.upload('policy.docx',
                                'Approve applications when annual income is at least 50000 USD; otherwise reject.',
                                'Applicants must be residents.')
        application, _ = self.upload('application.docx', 'Annual income: 62000 USD.')
        decision = self.decide(policy, application)
        self.assertEqual(decision['status'], 'indeterminate')
        self.assertIsNone(decision['outcome'])
        self.assertEqual(decision['material_claims'], [])
        self.assertTrue(any(e['text'] == 'Applicants must be residents.' for e in decision['used_evidence']))

        mandatory, _ = self.upload('mandatory-policy.docx',
                                   'Approve applications when annual income is at least 50000 USD; otherwise reject.',
                                   'Residency is mandatory.')
        decision = self.decide(mandatory, application)
        self.assertEqual(decision['status'], 'indeterminate')
        self.assertTrue(any(e['text'] == 'Residency is mandatory.' for e in decision['used_evidence']))

        exception, _ = self.upload('exception.docx',
                                   'Approve applications when annual income is at least 50000 USD; otherwise reject.',
                                   'Except for applicants with overdue debt, reject.')
        decision = self.decide(exception, application)
        self.assertEqual(decision['status'], 'indeterminate')
        self.assertIsNone(decision['outcome'])
        self.assertEqual(decision['material_claims'], [])
        self.assertTrue(any(node['type'] == 'candidate_rule' and node['status'] == 'unsupported'
                            for node in decision['graph']['nodes']))
        self.assertEqual(decision['outcome'], None)
        self.assertEqual(decision['material_claims'], [])
        self.assertTrue(any(node['type'] == 'candidate_rule' and node['status'] == 'unsupported'
                            for node in decision['graph']['nodes']))

        precise, _ = self.upload('precise.docx', 'Approve applications when annual income is at least 50000 USD; otherwise reject.')
        missing, _ = self.upload('missing.docx', 'Applicant name: Ada.')
        decision = self.decide(precise, missing)
        self.assertEqual(decision['status'], 'needs_evidence')
        self.assertEqual(decision['outcome'], None)
        self.assertEqual(decision['rule_checks'][0]['status'], 'indeterminate')


if __name__ == '__main__':
    unittest.main()
