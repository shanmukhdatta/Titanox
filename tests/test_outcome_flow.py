"""Outcome comparison through the public HTTP interface."""
import base64
import unittest

from tests.test_run_flow import RunFlowTest
from tests.test_docx_policy_flow import docx


class OutcomeFlowTest(unittest.TestCase):
    setUp = RunFlowTest.setUp
    tearDown = RunFlowTest.tearDown
    request = RunFlowTest.request

    def upload(self, text):
        return self.request('POST', '/api/sources', {'filename': 'result.docx',
            'content_base64': base64.b64encode(docx(text)).decode()})[1]

    def decision(self):
        self.request('POST', '/api/signup', {'email': 'outcome@example.com', 'password': 'private passphrase'})
        session = self.request('POST', '/api/sessions', {'question': 'Should this application be approved?',
            'prediction': {'metric': 'approval status', 'expected_value': 'approved',
                           'conditions': 'Applicant income remains 62000 USD'}})[1]
        policy = self.request('POST', '/api/sources', {'filename': 'policy.docx',
            'content_base64': base64.b64encode(docx('Approve applications when annual income is at least 50000 USD; otherwise reject.')).decode()})[1]
        application = self.request('POST', '/api/sources', {'filename': 'application.docx',
            'content_base64': base64.b64encode(docx('Annual income: 62000 USD.')).decode()})[1]
        self.request('POST', f"/api/sessions/{session['id']}/sources", {'source_version_ids': [policy['version_id'], application['version_id']]})
        return self.request('POST', f"/api/sessions/{session['id']}/answer", {})[1]

    def report(self, decision, source):
        return self.request('POST', f"/api/decisions/{decision['id']}/outcomes", {'source_version_id': source['version_id']})

    def test_verified_result_compares_frozen_prediction_and_preserves_decision(self):
        decision = self.decision()
        self.assertEqual(decision['prediction']['expected_value'], 'approved')
        result = self.upload('Approval status: rejected.')
        status, outcome = self.report(decision, result)
        self.assertEqual(status, 201)
        self.assertEqual(outcome['status'], 'verified')
        self.assertEqual(outcome['prediction_comparison'], 'mismatch')
        self.assertEqual(outcome['decision_justification'], 'supported_at_decision_time')
        self.assertEqual(outcome['error_category'], 'unknown')
        self.assertEqual(outcome['verification_scope'], 'supplied_workspace_records_only')
        self.assertTrue(any(e['type'] == 'has_outcome' and e['from'] == decision['id'] for e in outcome['graph']['edges']))
        self.assertEqual(self.request('GET', f"/api/decisions/{decision['id']}")[1], decision)
        self.assertEqual(self.request('GET', f"/api/decisions/{decision['id']}/outcomes")[1]['outcomes'], [outcome])

    def test_unverified_and_conflicting_results_do_not_establish_outcome(self):
        decision = self.decision()
        weak = self.upload('The committee may reject this application.')
        self.assertEqual(self.report(decision, weak)[1]['status'], 'unverified')
        approved = self.upload('Approval status: approved.')
        self.assertEqual(self.report(decision, approved)[1]['status'], 'verified')
        rejected = self.upload('Approval status: rejected.')
        self.assertEqual(self.report(decision, rejected)[1]['status'], 'conflicted')
        outcomes = self.request('GET', f"/api/decisions/{decision['id']}/outcomes")[1]['outcomes']
        self.assertEqual([item['status'] for item in outcomes], ['unverified', 'conflicted', 'conflicted'])
        self.assertTrue(all(item['prediction_comparison'] == 'unknown' for item in outcomes))
        self.assertEqual(self.request('GET', f"/api/decisions/{decision['id']}")[1], decision)

    def test_prediction_and_result_source_must_precede_and_follow_decision_respectively(self):
        self.request('POST', '/api/signup', {'email': 'other@example.com', 'password': 'private passphrase'})
        session = self.request('POST', '/api/sessions', {'question': 'What happened?'})[1]
        decision = self.request('POST', f"/api/sessions/{session['id']}/answer", {})[1]
        result = self.upload('Approval status: approved.')
        self.assertEqual(self.report(decision, result)[0], 409)
        session = self.request('POST', '/api/sessions', {'question': 'Should this application be approved?',
            'prediction': {'metric': 'approval status', 'expected_value': 'approved', 'conditions': 'No change'}})[1]
        decision = self.request('POST', f"/api/sessions/{session['id']}/answer", {})[1]
        self.assertEqual(self.report(decision, result)[0], 409)

    def test_outcome_and_source_are_workspace_private(self):
        decision = self.decision()
        result = self.upload('Approval status: approved.')
        self.cookie = ''
        self.request('POST', '/api/signup', {'email': 'stranger@example.com', 'password': 'private passphrase'})
        self.assertEqual(self.report(decision, result)[0], 404)
        self.assertEqual(self.request('GET', f"/api/decisions/{decision['id']}/outcomes")[0], 404)
        session = self.request('POST', '/api/sessions', {'question': 'What happened?',
            'prediction': {'metric': 'approval status', 'expected_value': 'approved', 'conditions': 'No change'}})[1]
        own_decision = self.request('POST', f"/api/sessions/{session['id']}/answer", {})[1]
        self.assertEqual(self.report(own_decision, result)[0], 400)
