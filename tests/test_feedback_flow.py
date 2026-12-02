"""Feedback learning through the public API and saved decisions."""
import base64
from unittest.mock import patch

from tests.test_run_flow import RunFlowTest
from tests.test_pdf_flow import PdfFlowTest


class FeedbackFlowTest(RunFlowTest):
    def upload_pdf(self, text, filename='limits.pdf'):
        status, source = self.request('POST', '/api/sources', {'filename': filename,
            'content_base64': base64.b64encode(PdfFlowTest.pdf(text)).decode()})
        self.assertEqual(status, 201)
        return source

    def case(self):
        self.request('POST', '/api/signup', {'email': 'feedback@example.com', 'password': 'private passphrase'})
        old = self.upload_pdf('The maximum cost is 500 USD.')
        session = self.request('POST', '/api/sessions', {'question': 'What is the maximum cost?'})[1]
        self.request('POST', f"/api/sessions/{session['id']}/sources", {'source_version_ids': [old['version_id']]})
        original = self.request('POST', f"/api/sessions/{session['id']}/answer", {})[1]
        self.assertIn('500 USD', original['answer'])
        replacement = self.request('POST', f"/api/sources/{old['id']}/versions", {
            'filename': 'limits.pdf', 'content_base64': base64.b64encode(PdfFlowTest.pdf('The maximum cost is 700 USD.')).decode()})[1]
        return old, replacement, session, original

    def test_supported_challenge_activates_guard_and_changes_future_decision(self):
        old, replacement, session, original = self.case()
        old_region = original['material_claims'][0]['source_region_id']
        # Resolve exact replacement region through a normal answer on that selected version.
        self.request('POST', f"/api/sessions/{session['id']}/sources", {'source_version_ids': [replacement['version_id']]})
        newer = self.request('POST', f"/api/sessions/{session['id']}/answer", {})[1]
        new_region = newer['material_claims'][0]['source_region_id']
        status, correction = self.request('POST', f"/api/decisions/{original['id']}/corrections", {
            'claim_id': original['material_claims'][0]['id'], 'source_region_id': new_region})
        self.assertEqual(status, 201)
        self.assertEqual(correction['status'], 'activated')
        self.assertEqual(correction['component'], 'workspace_evidence_guard')
        self.assertGreater(correction['learner_version'], 0)
        self.assertTrue(correction['evaluation']['regression_passed'])
        self.assertGreaterEqual(correction['evaluation']['broader_cases'], 2)
        self.assertTrue(correction['evaluation']['broader_passed'])
        self.assertEqual(self.request('GET', f"/api/decisions/{original['id']}")[1], original)
        self.request('POST', f"/api/sessions/{session['id']}/sources", {'source_version_ids': [old['version_id']]})
        guarded = self.request('POST', f"/api/sessions/{session['id']}/answer", {})[1]
        self.assertEqual(guarded['status'], 'needs_evidence')
        self.assertNotIn('500 USD', guarded['answer'])
        self.assertEqual(guarded['learner_version'], correction['learner_version'])
        self.assertTrue(any(edge['type'] == 'superseded_by' and edge['from'] == old_region and edge['to'] == new_region
                            for edge in correction['graph']['edges']))

    def test_unsupported_challenge_is_disputed_and_does_not_activate(self):
        old, replacement, session, original = self.case()
        unrelated = self.upload_pdf('The cafeteria opens at noon.', 'cafeteria.pdf')
        self.request('POST', f"/api/sessions/{session['id']}/sources", {'source_version_ids': [unrelated['version_id']]})
        other = self.request('POST', f"/api/sessions/{session['id']}/answer", {})[1]
        # A region from a different source cannot override the cited source.
        status, result = self.request('POST', f"/api/decisions/{original['id']}/corrections", {
            'claim_id': original['material_claims'][0]['id'], 'source_region_id': other['graph']['nodes'][1]['id']})
        self.assertEqual(status, 201)
        self.assertEqual(result['status'], 'disputed')
        self.assertEqual(result['learner_version'], 0)
        self.request('POST', f"/api/sessions/{session['id']}/sources", {'source_version_ids': [old['version_id']]})
        again = self.request('POST', f"/api/sessions/{session['id']}/answer", {})[1]
        self.assertIn('500 USD', again['answer'])

    def test_wrong_outcome_requires_grounded_decision_error(self):
        old, replacement, session, original = self.case()
        result_source = self.upload_pdf('Maximum cost: 700 USD.', 'result.pdf')
        # This factual question has no frozen measurable prediction; outcome route cannot fabricate one.
        status, response = self.request('POST', f"/api/decisions/{original['id']}/corrections", {
            'outcome_id': 'unknown', 'claim_id': original['material_claims'][0]['id'],
            'source_region_id': original['material_claims'][0]['source_region_id']})
        self.assertEqual(status, 400)
        self.assertEqual(response['error'], 'Verified wrong outcome required')

    def test_verified_wrong_outcome_with_matching_replacement_activates(self):
        self.request('POST', '/api/signup', {'email': 'outcome-feedback@example.com', 'password': 'private passphrase'})
        old = self.upload_pdf('The maximum cost is 500 USD.')
        session = self.request('POST', '/api/sessions', {'question': 'What is the maximum cost?',
            'prediction': {'metric': 'maximum cost', 'expected_value': '500 USD',
                           'conditions': 'Published limit is unchanged'}})[1]
        self.request('POST', f"/api/sessions/{session['id']}/sources", {'source_version_ids': [old['version_id']]})
        decision = self.request('POST', f"/api/sessions/{session['id']}/answer", {})[1]
        result_source = self.upload_pdf('Maximum cost: 700 USD.', 'result.pdf')
        outcome = self.request('POST', f"/api/decisions/{decision['id']}/outcomes",
                               {'source_version_id': result_source['version_id']})[1]
        self.assertEqual(outcome['status'], 'verified')
        self.assertEqual(outcome['prediction_comparison'], 'mismatch')
        replacement = self.request('POST', f"/api/sources/{old['id']}/versions", {
            'filename': 'limits.pdf', 'content_base64': base64.b64encode(PdfFlowTest.pdf('The maximum cost is 700 USD.')).decode()})[1]
        self.request('POST', f"/api/sessions/{session['id']}/sources", {'source_version_ids': [replacement['version_id']]})
        new_decision = self.request('POST', f"/api/sessions/{session['id']}/answer", {})[1]
        status, correction = self.request('POST', f"/api/decisions/{decision['id']}/corrections", {
            'claim_id': decision['material_claims'][0]['id'],
            'source_region_id': new_decision['material_claims'][0]['source_region_id'],
            'outcome_id': outcome['id']})
        self.assertEqual(status, 201)
        self.assertEqual(correction['status'], 'activated')
        self.assertEqual(self.request('GET', f"/api/decisions/{decision['id']}")[1], decision)

    def test_wrong_outcome_does_not_confirm_unrelated_replacement(self):
        self.request('POST', '/api/signup', {'email': 'outcome-conflict@example.com', 'password': 'private passphrase'})
        old = self.upload_pdf('The maximum cost is 500 USD.')
        session = self.request('POST', '/api/sessions', {'question': 'What is the maximum cost?',
            'prediction': {'metric': 'maximum cost', 'expected_value': '500 USD',
                           'conditions': 'Published limit is unchanged'}})[1]
        self.request('POST', f"/api/sessions/{session['id']}/sources", {'source_version_ids': [old['version_id']]})
        decision = self.request('POST', f"/api/sessions/{session['id']}/answer", {})[1]
        result_source = self.upload_pdf('Maximum cost: 700 USD.', 'result.pdf')
        outcome = self.request('POST', f"/api/decisions/{decision['id']}/outcomes",
                               {'source_version_id': result_source['version_id']})[1]
        replacement = self.request('POST', f"/api/sources/{old['id']}/versions", {
            'filename': 'limits.pdf', 'content_base64': base64.b64encode(PdfFlowTest.pdf('The maximum cost is 600 USD.')).decode()})[1]
        self.request('POST', f"/api/sessions/{session['id']}/sources", {'source_version_ids': [replacement['version_id']]})
        new_decision = self.request('POST', f"/api/sessions/{session['id']}/answer", {})[1]
        correction = self.request('POST', f"/api/decisions/{decision['id']}/corrections", {
            'claim_id': decision['material_claims'][0]['id'],
            'source_region_id': new_decision['material_claims'][0]['source_region_id'],
            'outcome_id': outcome['id']})[1]
        self.assertEqual(correction['status'], 'disputed')
        self.assertEqual(correction['learner_version'], 0)

    def test_deleting_corrective_source_erases_private_correction_text(self):
        old, replacement, session, original = self.case()
        self.request('POST', f"/api/sessions/{session['id']}/sources", {'source_version_ids': [replacement['version_id']]})
        newer = self.request('POST', f"/api/sessions/{session['id']}/answer", {})[1]
        self.request('POST', f"/api/decisions/{original['id']}/corrections", {
            'claim_id': original['material_claims'][0]['id'],
            'source_region_id': newer['material_claims'][0]['source_region_id']})
        self.assertEqual(self.request('DELETE', f"/api/sources/{old['id']}")[0], 200)
        corrections = self.request('GET', f"/api/decisions/{original['id']}/corrections")[1]
        self.assertEqual(corrections['corrections'], [])
        self.assertNotIn('500 USD', str(corrections))
        self.assertNotIn('700 USD', str(corrections))

    def test_replacement_regions_are_listed_only_for_owner(self):
        old, replacement, session, original = self.case()
        status, listed = self.request('GET', f"/api/source-versions/{replacement['version_id']}/regions")
        self.assertEqual(status, 200)
        self.assertTrue(any('700 USD' in item['text'] for item in listed['regions']))
        self.cookie = ''
        self.request('POST', '/api/signup', {'email': 'other-feedback@example.com', 'password': 'private passphrase'})
        self.assertEqual(self.request('GET', f"/api/source-versions/{replacement['version_id']}/regions")[0], 404)

    def test_failed_broader_evaluation_rejects_activation(self):
        old, replacement, session, original = self.case()
        self.request('POST', f"/api/sessions/{session['id']}/sources", {'source_version_ids': [replacement['version_id']]})
        newer = self.request('POST', f"/api/sessions/{session['id']}/answer", {})[1]
        with patch('trustchain.feedback._evaluate', return_value={
            'regression_passed': True, 'broader_cases': 2, 'broader_passed': False}):
            result = self.request('POST', f"/api/decisions/{original['id']}/corrections", {
                'claim_id': original['material_claims'][0]['id'],
                'source_region_id': newer['material_claims'][0]['source_region_id']})[1]
        self.assertEqual(result['status'], 'rejected_evaluation')
        self.assertEqual(result['learner_version'], 0)
        self.request('POST', f"/api/sessions/{session['id']}/sources", {'source_version_ids': [old['version_id']]})
        future = self.request('POST', f"/api/sessions/{session['id']}/answer", {})[1]
        self.assertIn('500 USD', future['answer'])
        self.assertEqual(future['learner_version'], 0)

    def test_superseded_corrective_version_is_disputed(self):
        old, replacement, session, original = self.case()
        self.request('POST', f"/api/sessions/{session['id']}/sources", {'source_version_ids': [replacement['version_id']]})
        newer = self.request('POST', f"/api/sessions/{session['id']}/answer", {})[1]
        self.request('POST', f"/api/sources/{old['id']}/versions", {
            'filename': 'limits.pdf', 'content_base64': base64.b64encode(PdfFlowTest.pdf('The maximum cost is 600 USD.')).decode()})
        correction = self.request('POST', f"/api/decisions/{original['id']}/corrections", {
            'claim_id': original['material_claims'][0]['id'],
            'source_region_id': newer['material_claims'][0]['source_region_id']})[1]
        self.assertEqual(correction['status'], 'disputed')
        self.assertEqual(correction['learner_version'], 0)
