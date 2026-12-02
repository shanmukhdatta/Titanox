import unittest
import base64

import test_docx_policy_flow as docx_flow
import test_pdf_flow as pdf_flow


class ConflictMissingFlowTest(unittest.TestCase):
    setUp = docx_flow.DocxPolicyFlowTest.setUp
    tearDown = docx_flow.DocxPolicyFlowTest.tearDown
    request = docx_flow.DocxPolicyFlowTest.request
    upload = docx_flow.DocxPolicyFlowTest.upload
    decide = docx_flow.DocxPolicyFlowTest.decide

    def test_supported_claim_has_recorded_rule_and_source_proof_path(self):
        policy, _ = self.upload('policy.docx', 'Approve applications when annual income is at least 50000 USD; otherwise reject.')
        application, _ = self.upload('application.docx', 'Annual income: 62000 USD.')
        decision = self.decide(policy, application)
        self.assertEqual(decision['status'], 'answered')
        claim = decision['material_claims'][0]
        obligation = decision['proof_obligations'][0]
        self.assertEqual(obligation['claim_id'], claim['id'])
        self.assertEqual(obligation['status'], 'satisfied')
        self.assertEqual(obligation['path'][-1], claim['id'])
        self.assertEqual({e['source_region_id'] for e in decision['considered_evidence']},
                         {decision['rule_checks'][0]['application_region_id']})
        self.assertEqual(decision['opposing_evidence'], [])

    def test_conflicting_application_values_are_disputed_and_block_answer(self):
        policy, _ = self.upload('policy.docx', 'Approve applications when annual income is at least 50000 USD; otherwise reject.')
        application, _ = self.upload('application.docx', 'Annual income: 62000 USD.', 'Annual income: 42000 USD.')
        decision = self.decide(policy, application)
        self.assertNotEqual(decision['status'], 'answered')
        self.assertIsNone(decision['outcome'])
        self.assertEqual(decision['rule_checks'][0]['status'], 'conflicting')
        self.assertEqual(decision['prerequisites'][0]['status'], 'disputed')
        self.assertEqual(len(decision['opposing_evidence']), 2)
        self.assertEqual(len(decision['counterevidence_search']['retrieved_region_ids']), 2)
        self.assertFalse(any(c['status'] == 'supported' for c in decision['material_claims']))
        self.assertIn('conflict', decision['answer'].lower())
        self.assertEqual(self.request('GET', f"/api/decisions/{decision['id']}")[1], decision)

    def test_missing_application_value_remains_unknown(self):
        policy, _ = self.upload('policy.docx', 'Approve applications when annual income is at least 50000 USD; otherwise reject.')
        application, _ = self.upload('application.docx', 'Applicant name: Ada.')
        decision = self.decide(policy, application)
        self.assertEqual(decision['status'], 'needs_evidence')
        self.assertIsNone(decision['outcome'])
        self.assertEqual(decision['prerequisites'][0]['status'], 'unknown')
        self.assertEqual(decision['prerequisites'][0]['field'], 'annual income')
        self.assertEqual(decision['counterevidence_search']['retrieved_region_ids'], [])
        self.assertEqual(decision['material_claims'], [])
        self.assertIn('annual income', decision['answer'])

    def test_priority_exception_has_both_sourced_prerequisites_and_proof(self):
        policy, _ = self.upload(
            'policy.docx',
            'Approve applications when annual income is at least 50000 USD; otherwise reject.',
            'Reject applications when overdue debt is yes; this exception takes priority over the approval rule.')
        application, _ = self.upload('application.docx', 'Annual income: 62000 USD.', 'Overdue debt: yes.')
        decision = self.decide(policy, application)
        self.assertEqual((decision['status'], decision['outcome']), ('answered', 'rejected'))
        self.assertEqual({item['field']: item['status'] for item in decision['prerequisites']},
                         {'annual income': 'supported', 'overdue debt': 'supported'})
        self.assertEqual(len(decision['counterevidence_search']['additional_queries']), 1)
        obligation = decision['proof_obligations'][0]
        self.assertEqual(obligation['status'], 'satisfied')
        self.assertEqual(obligation['path'][-1], decision['material_claims'][0]['id'])
        self.assertEqual(len(obligation['path']), 8)


class PdfConflictFlowTest(unittest.TestCase):
    setUp = pdf_flow.PdfFlowTest.setUp
    tearDown = pdf_flow.PdfFlowTest.tearDown
    request = pdf_flow.PdfFlowTest.request
    pdf = staticmethod(pdf_flow.PdfFlowTest.pdf)

    def test_two_conflicting_pdf_values_block_quoted_answer(self):
        self.request('POST', '/api/signup', {'email': 'a@example.com', 'password': 'private passphrase'})
        sources = []
        for text in ('Maximum cost is 500 USD.', 'Maximum cost is 700 USD.'):
            status, source = self.request('POST', '/api/sources', {
                'filename': 'limit.pdf', 'content_base64': base64.b64encode(self.pdf(text)).decode()})
            self.assertEqual(status, 201)
            sources.append(source['version_id'])
        _, session = self.request('POST', '/api/sessions', {'question': 'What is the maximum cost?'})
        self.request('POST', f"/api/sessions/{session['id']}/sources", {'source_version_ids': sources})
        status, decision = self.request('POST', f"/api/sessions/{session['id']}/answer", {})
        self.assertEqual(status, 201)
        self.assertEqual(decision['status'], 'indeterminate')
        self.assertEqual(decision['prerequisites'][0]['status'], 'disputed')
        self.assertEqual(len(decision['opposing_evidence']), 2)
        self.assertEqual(decision['material_claims'], [])


if __name__ == '__main__':
    unittest.main()
