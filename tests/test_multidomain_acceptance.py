"""Held-out, cross-domain behavior through the public HTTP decision workflow.

These cases are deliberately separate from the income examples and calibration
fixture. Each source is uploaded as a real file; no decision response is faked.
"""

import base64
import io
import unittest
import zipfile
from xml.sax.saxutils import escape

from PIL import Image, ImageDraw

from tests import test_docx_policy_flow, test_pdf_flow, test_run_flow


def workbook(field, value, unit):
    """A minimal real XLSX with one application measurement."""
    stream = io.BytesIO()
    sheet = ('<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
             '<sheetData><row r="1"><c r="A1" t="inlineStr"><is><t>Field</t></is></c>'
             '<c r="B1" t="inlineStr"><is><t>Value</t></is></c>'
             '<c r="C1" t="inlineStr"><is><t>Unit</t></is></c></row>'
             '<row r="2"><c r="A2" t="inlineStr"><is><t>' + escape(field) + '</t></is></c>'
             '<c r="B2"><v>' + escape(str(value)) + '</v></c>'
             '<c r="C2" t="inlineStr"><is><t>' + escape(unit) + '</t></is></c>'
             '</row></sheetData></worksheet>')
    with zipfile.ZipFile(stream, 'w') as archive:
        archive.writestr('xl/workbook.xml',
                         '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
                         'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
                         '<sheets><sheet name="Inspection" sheetId="1" r:id="rId1"/></sheets></workbook>')
        archive.writestr('xl/_rels/workbook.xml.rels',
                         '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                         '<Relationship Id="rId1" Target="worksheets/sheet1.xml" '
                         'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet"/>'
                         '</Relationships>')
        archive.writestr('xl/worksheets/sheet1.xml', sheet)
    return stream.getvalue()


def diagram(fmt):
    image = Image.new('RGB', (260, 130), 'white')
    draw = ImageDraw.Draw(image)
    draw.rectangle((15, 30, 105, 110), outline='black', width=2)
    draw.rectangle((155, 30, 245, 110), outline='black', width=2)
    draw.line((105, 70, 155, 70), fill='black', width=3)
    draw.text((30, 60), 'sensor', fill='black')
    draw.text((175, 60), 'relay', fill='black')
    output = io.BytesIO()
    image.save(output, format=fmt)
    return output.getvalue()


class MultidomainAcceptanceTest(unittest.TestCase):
    """Public-interface cases for grants and equipment safety inspections."""

    setUp = test_run_flow.RunFlowTest.setUp
    tearDown = test_run_flow.RunFlowTest.tearDown
    request = test_pdf_flow.PdfFlowTest.request
    wait_for = test_run_flow.RunFlowTest.wait_for

    def upload(self, name, content):
        status, source = self.request('POST', '/api/sources', {
            'filename': name, 'content_base64': base64.b64encode(content).decode()})
        self.assertEqual(status, 201)
        return source

    def decide(self, question, sources, prediction=None):
        status, session = self.request('POST', '/api/sessions', {
            'question': question, 'prediction': prediction})
        self.assertEqual(status, 201)
        status, _ = self.request('POST', f"/api/sessions/{session['id']}/sources", {
            'source_version_ids': [source['version_id'] for source in sources]})
        self.assertEqual(status, 200)
        status, run = self.request('POST', f"/api/sessions/{session['id']}/runs", {})
        self.assertEqual(status, 201)
        finished = self.wait_for(run['id'], 'completed')
        self.assertEqual(set(finished['selected_source_version_ids']),
                         {source['version_id'] for source in sources})
        return session, finished['decision']

    def test_held_out_grant_case_has_rule_proof_export_and_later_outcome(self):
        self.assertEqual(self.request('POST', '/api/signup', {
            'email': 'grant-review@example.com', 'password': 'private passphrase'})[0], 201)
        policy = self.upload('grant-eligibility.docx', test_docx_policy_flow.docx(
            'Approve applications when volunteer hours is at least 80 HRS; otherwise reject.'))
        application = self.upload('grant-applicant.csv', b'Field,Value,Unit\nVolunteer hours,93,HRS\n')
        session, decision = self.decide('Should this grant application be approved?',
                                        [policy, application], {
                                            'metric': 'Grant status', 'expected_value': 'approved',
                                            'conditions': 'Volunteer hours remain 93 HRS'})
        self.assertEqual((decision['status'], decision['outcome']), ('answered', 'approved'))
        self.assertEqual(decision['rule_checks'][0]['status'], 'satisfied')
        self.assertEqual(decision['rule_checks'][0]['observed_value'], 93)
        self.assertEqual(decision['rule_checks'][0]['threshold'], 80)
        self.assertEqual(decision['proof_obligations'][0]['status'], 'satisfied')
        self.assertEqual(decision['confidence_score']['status'], 'unevaluated')
        self.assertIsNone(decision['confidence_score']['value'])
        self.assertEqual({ref['source_version_id'] for ref in decision['used_evidence']},
                         {policy['version_id'], application['version_id']})
        cell = next(ref for ref in decision['used_evidence']
                    if ref['source_version_id'] == application['version_id'])
        self.assertEqual((cell['sheet'], cell['cell'], cell['text']), ('CSV', 'B2', '93'))
        self.assertIn(cell['source_region_id'], decision['proof_obligations'][0]['path'])
        self.assertIn(b'CSV!B2', self.request('GET', cell['viewer_url'])[1])
        audit = self.request('GET', f"/api/decisions/{decision['id']}/audit.json")[1]
        self.assertEqual(audit['decision_record'], decision)
        self.assertEqual(audit['inspection']['proof_obligations'], decision['proof_obligations'])
        self.assertIn(decision['answer'].encode(),
                      self.request('GET', f"/api/decisions/{decision['id']}/report.txt")[1])
        self.assertEqual(self.request('GET', f"/api/sessions/{session['id']}/decisions")[1]
                         ['decisions'][0]['id'], decision['id'])

        result = self.upload('grant-result.docx', test_docx_policy_flow.docx('Grant status: rejected.'))
        status, outcome = self.request('POST', f"/api/decisions/{decision['id']}/outcomes", {
            'source_version_id': result['version_id']})
        self.assertEqual(status, 201)
        self.assertEqual((outcome['status'], outcome['prediction_comparison']), ('verified', 'mismatch'))
        self.assertEqual(outcome['decision_justification'], 'supported_at_decision_time')
        self.assertEqual(outcome['error_category'], 'unknown')
        self.assertEqual(self.request('GET', f"/api/decisions/{decision['id']}")[1], decision)

    def test_held_out_equipment_case_uses_xlsx_and_pdf_and_blocks_unreadable_diagrams(self):
        self.assertEqual(self.request('POST', '/api/signup', {
            'email': 'equipment-review@example.com', 'password': 'private passphrase'})[0], 201)
        policy = self.upload('inspection-policy.docx', test_docx_policy_flow.docx(
            'Approve applications when calibration cycles is at most 12 CYC; otherwise reject.'))
        measurement = self.upload('equipment-check.xlsx', workbook('Calibration cycles', 14, 'CYC'))
        _, decision = self.decide('Should this equipment inspection application be approved?',
                                  [policy, measurement])
        self.assertEqual((decision['status'], decision['outcome']), ('answered', 'rejected'))
        self.assertEqual(decision['rule_checks'][0]['status'], 'violated')
        self.assertIsNone(decision['confidence_score']['value'])
        cell = next(ref for ref in decision['used_evidence']
                    if ref['source_version_id'] == measurement['version_id'])
        self.assertEqual((cell['sheet'], cell['cell'], cell['text']), ('Inspection', 'B2', '14'))
        self.assertIn(b'Inspection!B2', self.request('GET', cell['viewer_url'])[1])

        note = self.upload('equipment-note.pdf', test_pdf_flow.PdfFlowTest.pdf(
            'The emergency relay was inspected on 2 December 2026.'))
        _, factual = self.decide('When was the emergency relay inspected?', [note])
        self.assertEqual(factual['status'], 'answered')
        self.assertIn('2 December 2026', factual['answer'])
        self.assertEqual(factual['used_evidence'][0]['source_version_id'], note['version_id'])
        self.assertEqual(self.request('GET', factual['used_evidence'][0]['viewer_url'].split('#')[0])[0], 200)

        for fmt, suffix in (('PNG', 'png'), ('JPEG', 'jpeg')):
            with self.subTest(format=fmt):
                source = self.upload(f'relay-diagram.{suffix}', diagram(fmt))
                self.assertEqual(source['status'], 'failed')
                _, visual_decision = self.decide('Does the sensor connect to the relay?', [source])
                self.assertEqual(visual_decision['status'], 'needs_evidence')
                self.assertEqual(visual_decision['material_claims'], [])
                self.assertEqual(visual_decision['used_evidence'], [])
                self.assertIn('visual interpretation', visual_decision['answer'].lower())
                region = next(node for node in visual_decision['graph']['nodes']
                              if node['type'] == 'source_region')
                self.assertEqual((region['image_width'], region['image_height']), (260, 130))
                status, viewer = self.request('GET', f"/api/source-regions/{region['id']}")
                self.assertEqual(status, 200)
                self.assertIn(f"/api/source-versions/{source['version_id']}/file".encode(), viewer)

    def test_held_out_grant_conflict_and_missing_fact_gate_until_continuation(self):
        self.assertEqual(self.request('POST', '/api/signup', {
            'email': 'grant-gates@example.com', 'password': 'private passphrase'})[0], 201)
        policy = self.upload('grant-rule.docx', test_docx_policy_flow.docx(
            'Approve applications when volunteer hours is at least 80 HRS; otherwise reject.'))
        disputed = self.upload('two-grant-reports.csv',
                               b'Field,Value,Unit\nVolunteer hours,93,HRS\nVolunteer hours,63,HRS\n')
        _, conflict = self.decide('Should this grant application be approved?', [policy, disputed])
        self.assertEqual((conflict['status'], conflict['outcome']), ('indeterminate', None))
        self.assertEqual(conflict['rule_checks'][0]['status'], 'conflicting')
        self.assertEqual(conflict['prerequisites'][0]['status'], 'disputed')
        self.assertEqual({item['text'] for item in conflict['opposing_evidence']}, {'93', '63'})
        self.assertEqual(conflict['material_claims'], [])
        self.assertEqual(self.request('GET', f"/api/decisions/{conflict['id']}/audit.json")[1]
                         ['inspection']['evidence']['opposing'], conflict['opposing_evidence'])

        session, pending = self.decide('Should this grant application be approved?', [policy])
        self.assertEqual((pending['status'], pending['outcome']), ('needs_evidence', None))
        self.assertEqual(pending['prerequisites'][0]['status'], 'unknown')
        self.assertEqual(pending['prerequisites'][0]['field'], 'volunteer hours')
        status, run = self.request('POST', f"/api/decisions/{pending['id']}/continue", {
            'answer': 'Volunteer hours: 86 HRS.'})
        self.assertEqual(status, 201)
        continued = self.wait_for(run['id'], 'completed')['decision']
        self.assertEqual((continued['status'], continued['outcome']), ('answered', 'approved'))
        self.assertEqual(continued['continued_from_decision_id'], pending['id'])
        self.assertEqual(continued['proof_obligations'][0]['status'], 'satisfied')
        self.assertEqual(self.request('GET', f"/api/decisions/{pending['id']}")[1], pending)
        self.assertEqual([item['id'] for item in self.request('GET',
                         f"/api/sessions/{session['id']}/decisions")[1]['decisions']],
                         [pending['id'], continued['id']])

    def test_held_out_equipment_correction_activates_evaluated_workspace_guard(self):
        self.assertEqual(self.request('POST', '/api/signup', {
            'email': 'relay-review@example.com', 'password': 'private passphrase'})[0], 201)
        old = self.upload('relay-inspection.pdf', test_pdf_flow.PdfFlowTest.pdf(
            'The emergency relay was inspected on 2 December 2026.'))
        session, original = self.decide('When was the emergency relay inspected?', [old], {
            'metric': 'Inspection day', 'expected_value': '2 December 2026',
            'conditions': 'The published inspection record remains current'})
        self.assertEqual(original['status'], 'answered')
        self.assertIn('2 December 2026', original['answer'])
        self.assertEqual(original['learner_version'], 0)

        result_source = self.upload('relay-result.pdf', test_pdf_flow.PdfFlowTest.pdf(
            'Inspection day: 4 December 2026.'))
        status, outcome = self.request('POST', f"/api/decisions/{original['id']}/outcomes", {
            'source_version_id': result_source['version_id']})
        self.assertEqual(status, 201)
        self.assertEqual((outcome['status'], outcome['prediction_comparison']), ('verified', 'mismatch'))
        self.assertEqual(outcome['error_category'], 'unknown')

        revised_file = test_pdf_flow.PdfFlowTest.pdf(
            'The emergency relay was inspected on 4 December 2026.')
        status, revised = self.request('POST', f"/api/sources/{old['id']}/versions", {
            'filename': 'relay-inspection.pdf',
            'content_base64': base64.b64encode(revised_file).decode()})
        self.assertEqual(status, 201)
        self.assertNotEqual(revised['version_id'], old['version_id'])
        _, updated = self.decide('When was the emergency relay inspected?', [revised])
        self.assertIn('4 December 2026', updated['answer'])
        status, correction = self.request('POST', f"/api/decisions/{original['id']}/corrections", {
            'claim_id': original['material_claims'][0]['id'],
            'source_region_id': updated['material_claims'][0]['source_region_id'],
            'outcome_id': outcome['id']})
        self.assertEqual(status, 201)
        self.assertEqual(correction['status'], 'activated')
        self.assertEqual(correction['component'], 'workspace_evidence_guard')
        self.assertGreater(correction['learner_version'], original['learner_version'])
        self.assertTrue(correction['evaluation']['regression_passed'])
        self.assertGreaterEqual(correction['evaluation']['broader_cases'], 2)
        self.assertTrue(correction['evaluation']['broader_passed'])
        self.assertEqual(self.request('GET', f"/api/decisions/{original['id']}")[1], original)
        self.assertEqual(self.request('GET', f"/api/decisions/{original['id']}/corrections")[1]
                         ['corrections'][0], correction)

        _, guarded = self.decide('When was the emergency relay inspected?', [old])
        self.assertEqual(guarded['status'], 'needs_evidence')
        self.assertNotIn('2 December 2026', guarded['answer'])
        self.assertEqual(guarded['learner_version'], correction['learner_version'])
        self.assertEqual(self.request('GET', f"/api/sessions/{session['id']}/decisions")[1]
                         ['decisions'][0], original)


if __name__ == '__main__':
    unittest.main()
