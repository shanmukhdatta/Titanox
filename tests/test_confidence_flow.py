"""Decision API contract for evidence strength and evaluated confidence."""

import unittest

from test_docx_policy_flow import DocxPolicyFlowTest


class ConfidenceFlowTest(unittest.TestCase):
    setUp = DocxPolicyFlowTest.setUp
    tearDown = DocxPolicyFlowTest.tearDown
    request = DocxPolicyFlowTest.request
    upload = DocxPolicyFlowTest.upload
    decide = DocxPolicyFlowTest.decide

    def test_evaluated_bounded_case_explains_evidence_and_numeric_confidence(self):
        policy, _ = self.upload('policy.docx', 'Approve applications when annual income is at least 50000 USD; otherwise reject.')
        application, _ = self.upload('application.docx', 'Annual income: 62000 USD.')
        decision = self.decide(policy, application)
        self.assertEqual(decision['status'], 'answered')
        self.assertEqual(decision['confidence_score']['status'], 'evaluated')
        self.assertGreater(decision['confidence_score']['value'], 0)
        self.assertLess(decision['confidence_score']['value'], 1)
        self.assertEqual(decision['confidence_score']['calibration_version'], 'bounded-docx-v1')
        self.assertIn('held-out', decision['confidence_score']['reason'])
        self.assertEqual(decision['calibration_record']['version'], 'bounded-docx-v1')
        self.assertGreaterEqual(decision['calibration_record']['held_out_case_count'], 20)
        self.assertEqual(decision['calibration_record']['training_case_count'], 0)
        self.assertEqual(len(decision['evidence_scores']), 2)
        for score in decision['evidence_scores']:
            self.assertIn(score['source_region_id'], {item['source_region_id'] for item in decision['used_evidence']})
            self.assertIn(score['claim_id'], {item['id'] for item in decision['material_claims']})
            self.assertIsInstance(score['value'], int)
            self.assertIn('directness', score['components'])
            self.assertIn('extraction_quality', score['components'])
            self.assertIn('authority', score['components'])
            self.assertIn('temporal_relevance', score['components'])
            self.assertIn('independent_corroboration', score['components'])
            self.assertIn('contradiction', score['components'])
            self.assertIn('support assessment', score['meaning'])
        self.assertEqual(self.request('GET', f"/api/decisions/{decision['id']}")[1], decision)

    def test_failed_obligation_and_conflict_never_gain_a_numeric_confidence(self):
        policy, _ = self.upload('policy.docx', 'Approve applications when annual income is at least 50000 USD; otherwise reject.')
        application, _ = self.upload('application.docx', 'Annual income: 62000 USD.', 'Annual income: 42000 USD.')
        decision = self.decide(policy, application)
        self.assertEqual(decision['status'], 'indeterminate')
        self.assertIsNone(decision['confidence_score']['value'])
        self.assertIn('conflict', decision['confidence_score']['reason'].lower())
        self.assertEqual(decision['evidence_scores'], [])

    def test_unsupported_policy_has_qualitative_confidence(self):
        policy, _ = self.upload('policy.docx', 'Approve applications when income is sufficient.')
        application, _ = self.upload('application.docx', 'Annual income: 62000 USD.')
        decision = self.decide(policy, application)
        self.assertEqual(decision['status'], 'indeterminate')
        self.assertIsNone(decision['confidence_score']['value'])

    def test_violated_rule_keeps_qualitative_confidence(self):
        policy, _ = self.upload('policy.docx', 'Approve applications when annual income is at least 50000 USD; otherwise reject.')
        application, _ = self.upload('application.docx', 'Annual income: 42000 USD.')
        decision = self.decide(policy, application)
        self.assertEqual(decision['rule_checks'][0]['status'], 'violated')
        self.assertEqual(decision['outcome'], 'rejected')
        self.assertIsNone(decision['confidence_score']['value'])

    def test_decimal_values_are_answered_outside_evaluated_scope(self):
        policy, _ = self.upload('policy.docx', 'Approve applications when annual income is at least 50000.5 USD; otherwise reject.')
        application, _ = self.upload('application.docx', 'Annual income: 62000.5 USD.')
        decision = self.decide(policy, application)
        self.assertEqual(decision['status'], 'answered')
        self.assertEqual(decision['outcome'], 'approved')
        self.assertEqual(decision['rule_checks'][0]['threshold'], '50000.5')
        self.assertEqual(decision['confidence_score']['status'], 'unevaluated')
        self.assertIsNone(decision['confidence_score']['value'])


if __name__ == '__main__':
    unittest.main()
