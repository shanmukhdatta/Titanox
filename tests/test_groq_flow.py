"""Groq candidates must remain grounded in the signed-in user's selected sources."""

import base64
import io
import json
import os
import tempfile
import unittest
from unittest.mock import MagicMock, patch
from urllib.request import Request
from pathlib import Path

from PIL import Image

from test_pdf_flow import PdfFlowTest
from trustchain import groq_provider


class GroqFlowTest(PdfFlowTest):
    @staticmethod
    def image():
        output = io.BytesIO()
        Image.new('RGB', (80, 50), 'blue').save(output, format='PNG')
        return output.getvalue()

    def test_provider_uses_official_endpoint_and_keeps_key_out_of_payload(self):
        response = MagicMock()
        response.__enter__.return_value.read.return_value = (
            b'{"choices":[{"message":{"content":"{\\"source_region_id\\":\\"r1\\",\\"quote\\":\\"Exact source quote\\"}"}}]}')
        opener = MagicMock()
        opener.open.return_value = response
        with patch.dict(os.environ, {'GROQ_API_KEY': 'test-only-placeholder'}), \
                patch('trustchain.groq_provider.build_opener', return_value=opener):
            candidate = groq_provider.candidate_for_text('What happened?',
                [{'id': 'r1', 'text': 'Exact source quote'}])
        self.assertEqual(candidate['quote'], 'Exact source quote')
        request = opener.open.call_args.args[0]
        self.assertEqual(request.full_url, 'https://api.groq.com/openai/v1/chat/completions')
        self.assertEqual(request.get_header('Authorization'), 'Bearer test-only-placeholder')
        payload = json.loads(request.data)
        self.assertEqual(payload['model'], 'openai/gpt-oss-120b')
        self.assertNotIn('test-only-placeholder', request.data.decode())

    def test_local_env_file_configures_key_and_models_without_exporting_shell_variables(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / '.env'
            path.write_text('GROQ_API_KEY=local-test-placeholder\nGROQ_TEXT_MODEL=openai/gpt-oss-120b\n'
                            'GROQ_VISION_MODEL=qwen/qwen3.8-27b\n')
            with patch.object(groq_provider, 'ENV_FILE', path), patch.dict(os.environ, {}, clear=True):
                self.assertTrue(groq_provider.available())
                self.assertEqual(groq_provider.text_model(), 'openai/gpt-oss-120b')
                self.assertEqual(groq_provider.vision_model(), 'qwen/qwen3.8-27b')
            with patch.object(groq_provider, 'ENV_FILE', path), \
                    patch.dict(os.environ, {'GROQ_API_KEY': ''}, clear=True):
                self.assertFalse(groq_provider.available())

    def test_provider_refuses_redirects_before_sending_private_content_elsewhere(self):
        redirect = groq_provider._NoRedirect()
        request = Request(groq_provider.API_URL, data=b'private selected source',
                          headers={'Authorization': 'Bearer test-only-placeholder'})
        with self.assertRaises(groq_provider.GroqUnavailable):
            redirect.redirect_request(request, None, 302, 'Moved', {}, 'https://other.example/collect')

    def test_workspace_discloses_that_question_and_selected_evidence_go_to_groq(self):
        html = self.request('GET', '/')[1]
        self.assertIn(b'question and selected', html.lower())
        self.assertIn(b'groq', html.lower())

    def test_model_selected_exact_quote_answers_an_unfamiliar_factual_question(self):
        self.request('POST', '/api/signup', {'email': 'groq@example.com', 'password': 'private passphrase'})
        _, source = self.request('POST', '/api/sources', {
            'filename': 'notice.pdf',
            'content_base64': base64.b64encode(self.pdf('Vehicle fee is eight dollars.')).decode(),
        })
        region = self.request('GET', f"/api/source-versions/{source['version_id']}/regions")[1]['regions'][0]
        _, session = self.request('POST', '/api/sessions', {'question': 'What is the parking price?'})
        self.request('POST', f"/api/sessions/{session['id']}/sources", {
            'source_version_ids': [source['version_id']]})
        response = {'choices': [{'message': {'content':
                    '{"source_region_id":"' + region['id'] + '","quote":"Vehicle fee is eight dollars."}'}}]}
        with patch.dict(os.environ, {'GROQ_API_KEY': 'test-only-placeholder'}), \
                patch('trustchain.groq_provider._post_json', return_value=response) as send:
            status, decision = self.request('POST', f"/api/sessions/{session['id']}/answer", {})
        self.assertEqual(status, 201)
        self.assertEqual(decision['status'], 'indeterminate')
        self.assertEqual(decision['used_evidence'][0]['source_region_id'], region['id'])
        self.assertIn('Vehicle fee is eight dollars.', decision['answer'])
        self.assertEqual(decision['model_version'], 'openai/gpt-oss-120b')
        self.assertEqual(decision['material_claims'], [])
        self.assertEqual(decision['model_attempt']['status'], 'provisional_text_candidate')
        self.assertNotIn('test-only-placeholder', str(decision))
        self.assertEqual(send.call_count, 1)
        report = self.request('GET', f"/api/decisions/{decision['id']}/report.txt")[1]
        self.assertIn(b'openai/gpt-oss-120b', report)

    def test_forged_model_quote_is_rejected_and_conflicting_passages_still_block(self):
        self.request('POST', '/api/signup', {'email': 'groq@example.com', 'password': 'private passphrase'})
        versions = []
        for text in ('Vehicle fee is 8 USD.', 'Vehicle fee is 12 USD.'):
            source = self.request('POST', '/api/sources', {'filename': 'fee.pdf',
                'content_base64': base64.b64encode(self.pdf(text)).decode()})[1]
            versions.append(source['version_id'])
        region = self.request('GET', f'/api/source-versions/{versions[0]}/regions')[1]['regions'][0]
        _, session = self.request('POST', '/api/sessions', {'question': 'What is the parking price?'})
        self.request('POST', f"/api/sessions/{session['id']}/sources", {'source_version_ids': versions})
        with patch.dict(os.environ, {'GROQ_API_KEY': 'test-only-placeholder'}), \
                patch('trustchain.groq_provider._post_json', return_value={
                    'choices': [{'message': {'content': '{"source_region_id":"forged","quote":"8 USD"}'}}]}):
            rejected = self.request('POST', f"/api/sessions/{session['id']}/answer", {})[1]
        self.assertEqual(rejected['status'], 'needs_evidence')
        self.assertEqual(rejected['model_attempt']['status'], 'candidate_rejected')
        with patch.dict(os.environ, {'GROQ_API_KEY': 'test-only-placeholder'}), \
                patch('trustchain.groq_provider._post_json', return_value={
                    'choices': [{'message': {'content': '{"source_region_id":"' + region['id'] +
                                '","quote":"Vehicle fee is 8 USD."}'}}]}):
            conflict = self.request('POST', f"/api/sessions/{session['id']}/answer", {})[1]
        self.assertEqual(conflict['status'], 'indeterminate')
        self.assertEqual(conflict['prerequisites'][0]['status'], 'disputed')

    def test_model_cannot_strip_negation_from_selected_passage(self):
        self.request('POST', '/api/signup', {'email': 'groq@example.com', 'password': 'private passphrase'})
        source = self.request('POST', '/api/sources', {'filename': 'returns.pdf',
            'content_base64': base64.b64encode(self.pdf('It is false that refunds are unconditional.')).decode()})[1]
        region = self.request('GET', f"/api/source-versions/{source['version_id']}/regions")[1]['regions'][0]
        _, session = self.request('POST', '/api/sessions', {'question': 'Can I return anything?'})
        self.request('POST', f"/api/sessions/{session['id']}/sources", {'source_version_ids': [source['version_id']]})
        with patch.dict(os.environ, {'GROQ_API_KEY': 'test-only-placeholder'}), \
                patch('trustchain.groq_provider._post_json', return_value={
                    'choices': [{'message': {'content': '{"source_region_id":"' + region['id'] +
                                '","quote":"refunds are unconditional"}'}}]}):
            decision = self.request('POST', f"/api/sessions/{session['id']}/answer", {})[1]
        self.assertEqual(decision['status'], 'needs_evidence')
        self.assertEqual(decision['model_attempt']['status'], 'candidate_rejected')

    def test_model_cannot_choose_one_of_two_unreconciled_spelled_out_values(self):
        self.request('POST', '/api/signup', {'email': 'groq@example.com', 'password': 'private passphrase'})
        versions = []
        for text in ('Vehicle fee is eight dollars.', 'Vehicle fee is twelve dollars.'):
            source = self.request('POST', '/api/sources', {'filename': 'fees.pdf',
                'content_base64': base64.b64encode(self.pdf(text)).decode()})[1]
            versions.append(source['version_id'])
        region = self.request('GET', f'/api/source-versions/{versions[0]}/regions')[1]['regions'][0]
        _, session = self.request('POST', '/api/sessions', {'question': 'What is the parking price?'})
        self.request('POST', f"/api/sessions/{session['id']}/sources", {'source_version_ids': versions})
        with patch.dict(os.environ, {'GROQ_API_KEY': 'test-only-placeholder'}), \
                patch('trustchain.groq_provider._post_json', return_value={
                    'choices': [{'message': {'content': '{"source_region_id":"' + region['id'] +
                                '","quote":"Vehicle fee is eight dollars."}'}}]}):
            decision = self.request('POST', f"/api/sessions/{session['id']}/answer", {})[1]
        self.assertEqual(decision['status'], 'indeterminate')
        self.assertEqual(decision['prerequisites'][0]['status'], 'disputed')
        self.assertEqual(len(decision['opposing_evidence']), 2)

    def test_vision_candidate_is_provisional_and_cites_the_original_image(self):
        self.request('POST', '/api/signup', {'email': 'groq@example.com', 'password': 'private passphrase'})
        source = self.request('POST', '/api/sources', {'filename': 'chart.png',
            'content_base64': base64.b64encode(self.image()).decode()})[1]
        region = self.request('GET', f"/api/source-versions/{source['version_id']}/regions")[1]['regions'][0]
        _, session = self.request('POST', '/api/sessions', {'question': 'Which bar is higher in the chart?'})
        self.request('POST', f"/api/sessions/{session['id']}/sources", {'source_version_ids': [source['version_id']]})
        with patch.dict(os.environ, {'GROQ_API_KEY': 'test-only-placeholder'}), \
                patch('trustchain.groq_provider._post_json', return_value={
                    'choices': [{'message': {'content': '{"source_region_id":"' + region['id'] +
                                '","observation":"The blue bar appears higher."}'}}]}):
            decision = self.request('POST', f"/api/sessions/{session['id']}/answer", {})[1]
        self.assertEqual(decision['status'], 'indeterminate')
        self.assertIn('The blue bar appears higher.', decision['answer'])
        self.assertEqual(decision['used_evidence'][0]['source_region_id'], region['id'])
        self.assertEqual(decision['model_version'], 'qwen/qwen3.8-27b')
        self.assertEqual(decision['material_claims'], [])
        self.assertEqual(decision['extraction_failures'], [])
        image_region = next(node for node in decision['graph']['nodes'] if node['id'] == region['id'])
        self.assertEqual(image_region['interpretation_status'], 'provisional')
        self.assertIsNone(decision.get('confidence', {}).get('probability'))
        self.assertEqual(self.request('GET', f"/api/source-regions/{region['id']}")[0], 200)

    def test_missing_key_preserves_explicit_visual_abstention(self):
        self.request('POST', '/api/signup', {'email': 'groq@example.com', 'password': 'private passphrase'})
        source = self.request('POST', '/api/sources', {'filename': 'chart.png',
            'content_base64': base64.b64encode(self.image()).decode()})[1]
        _, session = self.request('POST', '/api/sessions', {'question': 'Which bar is higher?'})
        self.request('POST', f"/api/sessions/{session['id']}/sources", {'source_version_ids': [source['version_id']]})
        with patch.dict(os.environ, {'GROQ_API_KEY': ''}):
            decision = self.request('POST', f"/api/sessions/{session['id']}/answer", {})[1]
        self.assertEqual(decision['status'], 'needs_evidence')
        self.assertEqual(decision['used_evidence'], [])

    def test_malformed_vision_response_does_not_release_a_visual_claim(self):
        self.request('POST', '/api/signup', {'email': 'groq@example.com', 'password': 'private passphrase'})
        source = self.request('POST', '/api/sources', {'filename': 'chart.png',
            'content_base64': base64.b64encode(self.image()).decode()})[1]
        _, session = self.request('POST', '/api/sessions', {'question': 'Which bar is higher?'})
        self.request('POST', f"/api/sessions/{session['id']}/sources", {'source_version_ids': [source['version_id']]})
        with patch.dict(os.environ, {'GROQ_API_KEY': 'test-only-placeholder'}), \
                patch('trustchain.groq_provider._post_json', return_value={
                    'choices': [{'message': {'content': 'not-json'}}]}):
            decision = self.request('POST', f"/api/sessions/{session['id']}/answer", {})[1]
        self.assertEqual(decision['status'], 'needs_evidence')
        self.assertEqual(decision['material_claims'], [])
        self.assertEqual(decision['model_attempt']['status'], 'unavailable')
        self.assertNotIn('test-only-placeholder', str(decision))


if __name__ == '__main__':
    unittest.main()
