"""Visual uploads remain inspectable when this runtime cannot interpret them."""

import base64
import io
import sqlite3
import unittest
from test_pdf_flow import PdfFlowTest

from PIL import Image, ImageDraw

from test_pdf_flow import PdfFlowTest


class VisualFlowTest(PdfFlowTest):
    @staticmethod
    def chart(fmt):
        image = Image.new('RGB', (240, 120), 'white')
        draw = ImageDraw.Draw(image)
        draw.rectangle((30, 65, 75, 105), fill='blue')
        draw.rectangle((105, 25, 150, 105), fill='red')
        output = io.BytesIO()
        image.save(output, format=fmt)
        return output.getvalue()

    def test_png_and_jpeg_are_saved_viewable_and_block_unsupported_chart_answer(self):
        self.request('POST', '/api/signup', {'email': 'visual@example.com', 'password': 'private passphrase'})
        for fmt, extension in (('PNG', 'png'), ('JPEG', 'jpg')):
            with self.subTest(fmt=fmt):
                original = self.chart(fmt)
                status, source = self.request('POST', '/api/sources', {
                    'filename': f'quarterly-chart.{extension}',
                    'content_base64': base64.b64encode(original).decode()})
                self.assertEqual(status, 201)
                self.assertEqual(source['status'], 'failed')
                self.assertIn('visual interpretation', source['extraction_error'].lower())
                self.assertEqual(source['image_width'], 240)
                self.assertEqual(source['image_height'], 120)
                self.assertEqual(self.request('GET', f"/api/source-versions/{source['version_id']}/file"), (200, original))

                _, session = self.request('POST', '/api/sessions', {'question': 'Which bar is higher in the chart?'})
                self.request('POST', f"/api/sessions/{session['id']}/sources", {
                    'source_version_ids': [source['version_id']]})
                status, decision = self.request('POST', f"/api/sessions/{session['id']}/answer", {})
                self.assertEqual(status, 201)
                self.assertEqual(decision['status'], 'needs_evidence')
                self.assertEqual(decision['learner_version'], 0)
                self.assertEqual(decision['material_claims'], [])
                self.assertEqual(decision['used_evidence'], [])
                self.assertIn('visual interpretation', decision['answer'].lower())
                self.assertIn(source['version_id'], decision['selected_source_version_ids'])
                region = next(node for node in decision['graph']['nodes'] if node['type'] == 'source_region')
                self.assertEqual(region['image_width'], 240)
                self.assertEqual(region['image_height'], 120)
                self.assertEqual(region['text'], '')
                viewer_status, viewer = self.request('GET', f"/api/source-regions/{region['id']}")
                self.assertEqual(viewer_status, 200)
                self.assertIn(b'<img', viewer)
                self.assertIn(f"/api/source-versions/{source['version_id']}/file".encode(), viewer)
                inspection = self.request('GET', f"/api/decisions/{decision['id']}/inspection")[1]
                self.assertEqual(inspection['extraction_failures'][0]['source_version_id'], source['version_id'])
                self.assertIn('visual interpretation', inspection['extraction_failures'][0]['reason'].lower())
                self.assertEqual(self.request('GET', f"/api/decisions/{decision['id']}")[1], decision)

    def test_invalid_image_is_rejected_and_image_region_respects_owner(self):
        self.request('POST', '/api/signup', {'email': 'visual@example.com', 'password': 'private passphrase'})
        status, _ = self.request('POST', '/api/sources', {
            'filename': 'broken.png', 'content_base64': base64.b64encode(b'\x89PNG\r\n\x1a\nnot an image').decode()})
        self.assertEqual(status, 400)
        status, source = self.request('POST', '/api/sources', {
            'filename': 'chart.png', 'content_base64': base64.b64encode(self.chart('PNG')).decode()})
        self.assertEqual(status, 201)
        _, session = self.request('POST', '/api/sessions', {'question': 'Which bar is higher?'})
        self.request('POST', f"/api/sessions/{session['id']}/sources", {'source_version_ids': [source['version_id']]})
        _, decision = self.request('POST', f"/api/sessions/{session['id']}/answer", {})
        region_id = next(n['id'] for n in decision['graph']['nodes'] if n['type'] == 'source_region')
        self.request('POST', '/api/signup', {'email': 'other@example.com', 'password': 'another passphrase'})
        self.assertEqual(self.request('GET', f'/api/source-regions/{region_id}')[0], 404)
        self.assertEqual(self.request('GET', f"/api/source-versions/{source['version_id']}/file")[0], 404)

    def test_unreadable_selected_image_does_not_block_independent_pdf_fact(self):
        self.request('POST', '/api/signup', {'email': 'visual@example.com', 'password': 'private passphrase'})
        _, image = self.request('POST', '/api/sources', {
            'filename': 'chart.png', 'content_base64': base64.b64encode(self.chart('PNG')).decode()})
        _, pdf = self.request('POST', '/api/sources', {
            'filename': 'report.pdf', 'content_base64': base64.b64encode(self.pdf('Maximum cost is 500 USD.')).decode()})
        _, session = self.request('POST', '/api/sessions', {'question': 'What is the maximum cost?'})
        self.request('POST', f"/api/sessions/{session['id']}/sources", {
            'source_version_ids': [image['version_id'], pdf['version_id']]})
        decision = self.request('POST', f"/api/sessions/{session['id']}/answer", {})[1]
        self.assertEqual(decision['status'], 'answered')
        self.assertIn('500 USD', decision['answer'])
        self.assertEqual(decision['extraction_failures'][0]['source_version_id'], image['version_id'])
        self.assertEqual(decision['excluded_evidence'][0]['source_version_id'], image['version_id'])

    def test_visual_question_still_blocks_with_text_source_selected(self):
        self.request('POST', '/api/signup', {'email': 'visual@example.com', 'password': 'private passphrase'})
        _, image = self.request('POST', '/api/sources', {
            'filename': 'chart.jpg', 'content_base64': base64.b64encode(self.chart('JPEG')).decode()})
        _, pdf = self.request('POST', '/api/sources', {
            'filename': 'report.pdf', 'content_base64': base64.b64encode(self.pdf('Red bar is higher.')).decode()})
        _, session = self.request('POST', '/api/sessions', {'question': 'Which bar is higher?'})
        self.request('POST', f"/api/sessions/{session['id']}/sources", {
            'source_version_ids': [image['version_id'], pdf['version_id']]})
        decision = self.request('POST', f"/api/sessions/{session['id']}/answer", {})[1]
        self.assertEqual(decision['status'], 'needs_evidence')
        self.assertIn('visual interpretation', decision['answer'].lower())

    def test_replacement_image_creates_new_viewable_version(self):
        self.request('POST', '/api/signup', {'email': 'visual@example.com', 'password': 'private passphrase'})
        first = self.chart('PNG')
        second = self.chart('JPEG')
        _, source = self.request('POST', '/api/sources', {
            'filename': 'chart.png', 'content_base64': base64.b64encode(first).decode()})
        status, replaced = self.request('POST', f"/api/sources/{source['id']}/versions", {
            'filename': 'chart.jpeg', 'content_base64': base64.b64encode(second).decode()})
        self.assertEqual(status, 201)
        self.assertNotEqual(source['version_id'], replaced['version_id'])
        self.assertEqual(replaced['status'], 'failed')
        self.assertEqual(self.request('GET', f"/api/source-versions/{source['version_id']}/file"), (200, first))
        self.assertEqual(self.request('GET', f"/api/source-versions/{replaced['version_id']}/file"), (200, second))

    def test_deleting_visual_source_removes_region_and_original_and_marks_audit_gap(self):
        self.request('POST', '/api/signup', {'email': 'visual@example.com', 'password': 'private passphrase'})
        _, source = self.request('POST', '/api/sources', {
            'filename': 'chart.png', 'content_base64': base64.b64encode(self.chart('PNG')).decode()})
        _, session = self.request('POST', '/api/sessions', {'question': 'Which bar is higher?'})
        self.request('POST', f"/api/sessions/{session['id']}/sources", {'source_version_ids': [source['version_id']]})
        _, decision = self.request('POST', f"/api/sessions/{session['id']}/answer", {})
        region_id = next(n['id'] for n in decision['graph']['nodes'] if n['type'] == 'source_region')
        self.assertEqual(self.request('DELETE', f"/api/sources/{source['id']}")[0], 200)
        self.assertEqual(self.request('GET', f'/api/source-regions/{region_id}')[0], 404)
        self.assertEqual(self.request('GET', f"/api/source-versions/{source['version_id']}/file")[0], 404)
        saved = self.request('GET', f"/api/decisions/{decision['id']}")[1]
        self.assertEqual(saved['evidence_gaps'][0]['source_version_id'], source['version_id'])
        self.assertEqual(saved['graph']['nodes'], [])
        with sqlite3.connect(self.db_path) as db:
            self.assertEqual(db.execute('SELECT COUNT(*) FROM image_regions WHERE region_id = ?',
                                        (region_id,)).fetchone()[0], 0)


if __name__ == '__main__':
    unittest.main()
