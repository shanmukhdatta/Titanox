"""Workspace analytics through saved decisions and outcome reports."""
import base64
import unittest

from tests.test_run_flow import RunFlowTest
from tests.test_docx_policy_flow import docx


class AnalyticsFlowTest(unittest.TestCase):
    setUp = RunFlowTest.setUp
    tearDown = RunFlowTest.tearDown
    request = RunFlowTest.request

    def upload(self, name, *paragraphs):
        status, source = self.request('POST', '/api/sources', {
            'filename': name, 'content_base64': base64.b64encode(docx(*paragraphs)).decode()})
        self.assertEqual(status, 201)
        return source

    def decide(self, sources, prediction=None):
        status, session = self.request('POST', '/api/sessions', {
            'question': 'Should this application be approved?', 'prediction': prediction})
        self.assertEqual(status, 201)
        self.assertEqual(self.request('POST', f"/api/sessions/{session['id']}/sources", {
            'source_version_ids': [source['version_id'] for source in sources]})[0], 200)
        status, decision = self.request('POST', f"/api/sessions/{session['id']}/answer", {})
        self.assertEqual(status, 201)
        return decision

    def test_workspace_metrics_follow_decisions_and_later_outcome_conflicts(self):
        self.assertEqual(self.request('GET', '/api/analytics')[0], 401)
        self.assertEqual(self.request('POST', '/api/signup', {
            'email': 'analytics@example.com', 'password': 'private passphrase'})[0], 201)
        self.assertEqual(self.request('GET', '/api/analytics'), (200, {
            'decisions': {'total': 0, 'answered': 0, 'abstentions': 0,
                          'conflicts': 0, 'missing_information': 0},
            'outcomes': {'reports': 0, 'verified': 0, 'unverified': 0,
                         'conflicted': 0, 'matches': 0, 'mismatches': 0},
            'error_categories': {},
        }))
        policy = self.upload('policy.docx',
            'Approve applications when annual income is at least 50000 USD; otherwise reject.')
        approved = self.upload('approved.docx', 'Annual income: 62000 USD.')
        missing = self.upload('missing.docx', 'Applicant name: Ada.')
        conflicting = self.upload('conflicting.docx', 'Annual income: 62000 USD.', 'Annual income: 42000 USD.')
        ambiguous = self.upload('ambiguous.docx', 'Approve applicants if they appear financially stable.')
        prediction = {'metric': 'approval status', 'expected_value': 'approved',
                      'conditions': 'Applicant income remains 62000 USD'}
        answered = self.decide([policy, approved], prediction)
        self.assertEqual(answered['status'], 'answered')
        self.assertEqual(self.decide([policy, missing])['status'], 'needs_evidence')
        self.assertEqual(self.decide([policy, conflicting])['status'], 'indeterminate')
        self.assertEqual(self.decide([ambiguous, approved])['status'], 'indeterminate')
        metrics = self.request('GET', '/api/analytics')[1]
        self.assertEqual(metrics['decisions'], {'total': 4, 'answered': 1, 'abstentions': 2,
            'conflicts': 1, 'missing_information': 1})
        self.assertEqual(metrics['outcomes']['reports'], 0)

        result = self.upload('result.docx', 'Approval status: rejected.')
        self.assertEqual(self.request('POST', f"/api/decisions/{answered['id']}/outcomes", {
            'source_version_id': result['version_id']})[0], 201)
        metrics = self.request('GET', '/api/analytics')[1]
        self.assertEqual(metrics['outcomes'], {'reports': 1, 'verified': 1, 'unverified': 0,
            'conflicted': 0, 'matches': 0, 'mismatches': 1})
        self.assertEqual(metrics['error_categories'], {'unknown': 1})

        weak = self.upload('weak.docx', 'The result may change.')
        self.request('POST', f"/api/decisions/{answered['id']}/outcomes", {
            'source_version_id': weak['version_id']})
        other = self.upload('other.docx', 'Approval status: approved.')
        self.request('POST', f"/api/decisions/{answered['id']}/outcomes", {
            'source_version_id': other['version_id']})
        metrics = self.request('GET', '/api/analytics')[1]
        self.assertEqual(metrics['outcomes'], {'reports': 3, 'verified': 0, 'unverified': 1,
            'conflicted': 2, 'matches': 0, 'mismatches': 0})
        self.assertEqual(metrics['error_categories'], {})

        self.cookie = ''
        self.request('POST', '/api/signup', {'email': 'second@example.com', 'password': 'private passphrase'})
        self.assertEqual(self.request('GET', '/api/analytics')[1]['decisions']['total'], 0)
        self.assertEqual(self.request('GET', '/api/analytics')[1]['outcomes']['reports'], 0)
        self.assertEqual(self.decide([])['status'], 'needs_evidence')
        self.assertEqual(self.request('GET', '/api/analytics')[1]['decisions']['missing_information'], 1)
        self.request('POST', '/api/signin', {'email': 'analytics@example.com', 'password': 'private passphrase'})
        self.assertEqual(self.request('GET', '/api/analytics')[1], metrics)


if __name__ == '__main__':
    unittest.main()
