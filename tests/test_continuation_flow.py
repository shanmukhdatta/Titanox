"""Pending Decision continuation through the public HTTP API."""
import base64
import unittest

from tests.test_run_flow import RunFlowTest
from tests.test_docx_policy_flow import docx


class ContinuationFlowTest(unittest.TestCase):
    setUp = RunFlowTest.setUp
    tearDown = RunFlowTest.tearDown
    request = RunFlowTest.request
    wait_for = RunFlowTest.wait_for
    def _pending(self):
        self.request('POST', '/api/signup', {'email': 'continue@example.com', 'password': 'private passphrase'})
        policy = self.request('POST', '/api/sources', {'filename': 'policy.docx', 'content_base64': base64.b64encode(docx('Approve applications when annual income is at least 50000 USD; otherwise reject.')).decode()})[1]
        session = self.request('POST', '/api/sessions', {'question': 'Should this application be approved?'})[1]
        self.request('POST', f"/api/sessions/{session['id']}/sources", {'source_version_ids': [policy['version_id']]})
        run = self.request('POST', f"/api/sessions/{session['id']}/runs", {})[1]
        pending = self.wait_for(run['id'], 'completed')['decision']
        self.assertEqual(pending['status'], 'needs_evidence')
        self.assertEqual(pending['prerequisites'][0]['field'], 'annual income')
        return session, pending, policy

    def test_user_answer_continues_pending_decision_with_frozen_context(self):
        session, pending, policy = self._pending()
        status, run = self.request('POST', f"/api/decisions/{pending['id']}/continue", {'answer': 'Annual income: 62000 USD.'})
        self.assertEqual(status, 201)
        completed = self.wait_for(run['id'], 'completed')
        next_decision = completed['decision']
        self.assertEqual(next_decision['continued_from_decision_id'], pending['id'])
        self.assertEqual(next_decision['status'], 'answered')
        self.assertEqual(next_decision['outcome'], 'approved')
        self.assertEqual(len(next_decision['selected_source_version_ids']), 2)
        self.assertIn(policy['version_id'], next_decision['selected_source_version_ids'])
        self.assertEqual(next_decision['proof_obligations'][0]['status'], 'satisfied')
        self.assertEqual(next_decision['selected_sources'][-1]['metadata']['title'], 'User answer')
        self.assertTrue(any(item['text'] == 'Annual income: 62000 USD.'
                            for item in next_decision['used_evidence']))
        self.assertEqual(self.request('GET', f"/api/decisions/{pending['id']}")[1], pending)
        history = self.request('GET', f"/api/sessions/{session['id']}/decisions")[1]['decisions']
        self.assertEqual([d['id'] for d in history], [pending['id'], next_decision['id']])

    def test_new_session_source_continues_pending_decision(self):
        session, pending, policy = self._pending()
        application = self.request('POST', '/api/sources', {'filename': 'application.docx', 'content_base64': base64.b64encode(docx('Annual income: 42000 USD.')).decode()})[1]
        self.request('POST', f"/api/sessions/{session['id']}/sources", {'source_version_ids': [policy['version_id'], application['version_id']]})
        status, run = self.request('POST', f"/api/decisions/{pending['id']}/continue", {})
        self.assertEqual(status, 201)
        decision = self.wait_for(run['id'], 'completed')['decision']
        self.assertEqual(decision['outcome'], 'rejected')
        self.assertEqual(decision['continued_from_decision_id'], pending['id'])
        self.assertEqual(set(decision['selected_source_version_ids']), {policy['version_id'], application['version_id']})
        self.assertEqual(self.request('GET', f"/api/decisions/{pending['id']}")[1], pending)

    def test_continuation_requires_new_information_and_owner(self):
        _, pending, _ = self._pending()
        self.assertEqual(self.request('POST', f"/api/decisions/{pending['id']}/continue", {})[0], 400)
        self.cookie = ''
        self.request('POST', '/api/signup', {'email': 'other@example.com', 'password': 'private passphrase'})
        self.assertEqual(self.request('POST', f"/api/decisions/{pending['id']}/continue", {'answer': 'Annual income: 62000 USD.'})[0], 404)
