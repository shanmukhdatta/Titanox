import base64
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from trustchain.app import AppHandler, _initialize


class Transport:
    def __init__(self, request):
        self.input = io.BytesIO(request)
        self.output = io.BytesIO()

    def makefile(self, mode, buffer_size=None):
        return self.input if 'r' in mode else self.output

    def sendall(self, data):
        self.output.write(data)


class Server:
    def __init__(self, db_path):
        self.db_path = db_path


class PdfFlowTest(unittest.TestCase):
    def setUp(self):
        self._provider_disabled = patch.dict(os.environ, {'GROQ_API_KEY': ''})
        self._provider_disabled.start()
        self.directory = tempfile.TemporaryDirectory()
        self.db_path = Path(self.directory.name) / 'app.sqlite3'
        _initialize(self.db_path)
        self.server = Server(self.db_path)
        self.cookie = ''

    def tearDown(self):
        self.directory.cleanup()
        self._provider_disabled.stop()

    def request(self, method, path, body=None, cookie=None):
        data = json.dumps(body).encode() if body is not None else b''
        headers = [f'{method} {path} HTTP/1.1', 'Host: localhost', f'Content-Length: {len(data)}']
        if body is not None:
            headers.append('Content-Type: application/json')
        token = self.cookie if cookie is None else cookie
        if token:
            headers.append(f'Cookie: {token}')
        wire = ('\r\n'.join(headers) + '\r\n\r\n').encode() + data
        transport = Transport(wire)
        AppHandler(transport, ('127.0.0.1', 0), self.server)
        response_headers, content = transport.output.getvalue().split(b'\r\n\r\n', 1)
        for line in response_headers.decode().split('\r\n'):
            if line.lower().startswith('set-cookie:'):
                self.cookie = line.split(':', 1)[1].strip().split(';', 1)[0]
        status = int(response_headers.split(b' ', 2)[1])
        if b'application/json' in response_headers:
            content = json.loads(content)
        return status, content

    @staticmethod
    def pdf(text):
        # A real selectable-text PDF; content is deliberately independent of the app.
        escaped = text.replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')
        stream = f'BT /F1 16 Tf 72 700 Td ({escaped}) Tj ET'.encode()
        objects = [
            b'<< /Type /Catalog /Pages 2 0 R >>',
            b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>',
            b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>',
            b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>',
            b'<< /Length ' + str(len(stream)).encode() + b' >>\nstream\n' + stream + b'\nendstream',
        ]
        output = bytearray(b'%PDF-1.4\n')
        offsets = [0]
        for i, obj in enumerate(objects, 1):
            offsets.append(len(output))
            output += f'{i} 0 obj\n'.encode() + obj + b'\nendobj\n'
        xref = len(output)
        output += f'xref\n0 {len(offsets)}\n0000000000 65535 f \n'.encode()
        for offset in offsets[1:]:
            output += f'{offset:010d} 00000 n \n'.encode()
        output += f'trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n'.encode()
        return bytes(output)

    def test_user_uploads_selects_asks_and_opens_cited_pdf_page(self):
        self.assertEqual(self.request('POST', '/api/signup', {'email': 'a@example.com', 'password': 'private passphrase'})[0], 201)
        original = self.pdf('Policy: maximum cost is 500 USD.')
        status, source = self.request('POST', '/api/sources', {
            'filename': 'policy.pdf', 'content_base64': base64.b64encode(original).decode()})
        self.assertEqual(status, 201)
        self.assertEqual(source['status'], 'ready')
        self.assertEqual(source['page_count'], 1)
        self.assertEqual(self.request('GET', '/api/sources')[1]['sources'][0]['id'], source['id'])

        status, session = self.request('POST', '/api/sessions', {'question': 'What is the maximum cost?'})
        self.assertEqual(status, 201)
        sid = session['id']
        self.assertEqual(self.request('POST', f'/api/sessions/{sid}/sources', {'source_version_ids': [source['version_id']]})[0], 200)
        status, decision = self.request('POST', f'/api/sessions/{sid}/answer', {})
        self.assertEqual(status, 201)
        self.assertEqual(decision['status'], 'answered')
        self.assertIn('500 USD', decision['answer'])
        claim = decision['material_claims'][0]
        evidence = decision['used_evidence'][0]
        self.assertEqual(claim['status'], 'supported')
        self.assertEqual(claim['source_region_id'], evidence['source_region_id'])
        self.assertEqual(evidence['source_version_id'], source['version_id'])
        self.assertEqual(evidence['page'], 1)
        self.assertIn('500 USD', evidence['text'])
        self.assertTrue(evidence['viewer_url'].endswith('#page=1'))
        self.assertIn({'from': evidence['source_region_id'], 'to': claim['id'], 'type': 'supports'}, decision['graph']['edges'])
        self.assertEqual(self.request('GET', f'/api/sessions/{sid}')[1]['decision']['id'], decision['id'])
        page_url = evidence['viewer_url'].split('#', 1)[0]
        self.assertEqual(self.request('GET', page_url), (200, original))
        self.assertEqual(self.request('GET', f"/api/decisions/{decision['id']}")[1], decision)

        # A later run with no selected evidence does not rewrite this record.
        self.assertEqual(self.request('POST', f'/api/sessions/{sid}/sources', {'source_version_ids': []})[0], 200)
        status, later = self.request('POST', f'/api/sessions/{sid}/answer', {})
        self.assertEqual(status, 201)
        self.assertEqual(later['status'], 'needs_evidence')
        self.assertEqual(later['material_claims'], [])
        self.assertEqual(self.request('GET', f"/api/decisions/{decision['id']}")[1], decision)

    def test_selected_source_and_pdf_are_private(self):
        self.request('POST', '/api/signup', {'email': 'a@example.com', 'password': 'private passphrase'})
        status, source = self.request('POST', '/api/sources', {'filename': 'note.pdf', 'content_base64': base64.b64encode(self.pdf('Secret: gate closes at 9 PM.')).decode()})
        self.assertEqual(status, 201)
        alice_cookie = self.cookie
        self.request('POST', '/api/signup', {'email': 'b@example.com', 'password': 'another passphrase'})
        self.assertEqual(self.request('GET', '/api/sources')[1]['sources'], [])
        self.assertEqual(self.request('GET', f"/api/source-versions/{source['version_id']}/file")[0], 404)
        status, session = self.request('POST', '/api/sessions', {'question': 'When does the gate close?'})
        self.assertEqual(status, 201)
        self.assertEqual(self.request('POST', f"/api/sessions/{session['id']}/sources", {'source_version_ids': [source['version_id']]})[0], 400)
        self.assertEqual(self.request('GET', f"/api/source-versions/{source['version_id']}/file", cookie=alice_cookie)[0], 200)

    def test_correct_replace_rerun_and_compare_preserves_prior_decision(self):
        self.request('POST', '/api/signup', {'email': 'a@example.com', 'password': 'private passphrase'})
        old_pdf = self.pdf('Policy: maximum cost is 500 USD.')
        status, source = self.request('POST', '/api/sources', {
            'filename': 'policy.pdf', 'content_base64': base64.b64encode(old_pdf).decode()})
        self.assertEqual(status, 201)
        status, corrected = self.request('POST', f"/api/sources/{source['id']}/metadata", {
            'title': 'Purchasing policy', 'issuer': 'Finance', 'date': '2026-01-01',
            'role': 'policy', 'applicability': 'All purchases'})
        self.assertEqual(status, 201)
        self.assertNotEqual(corrected['version_id'], source['version_id'])
        self.assertEqual(corrected['metadata']['issuer'], 'Finance')
        self.assertEqual(self.request('GET', '/api/sources')[1]['sources'][0]['version_id'], corrected['version_id'])

        sid = self.request('POST', '/api/sessions', {'question': 'What is the maximum cost?'})[1]['id']
        self.request('POST', f'/api/sessions/{sid}/sources', {'source_version_ids': [corrected['version_id']]})
        first = self.request('POST', f'/api/sessions/{sid}/answer', {})[1]
        self.assertIn('500 USD', first['answer'])
        self.assertEqual(first['selected_source_version_ids'], [corrected['version_id']])
        self.assertEqual(first['selected_sources'][0]['metadata']['issuer'], 'Finance')

        new_pdf = self.pdf('Policy: maximum cost is 700 USD.')
        status, replacement = self.request('POST', f"/api/sources/{source['id']}/versions", {
            'filename': 'policy-revised.pdf', 'content_base64': base64.b64encode(new_pdf).decode()})
        self.assertEqual(status, 201)
        self.assertNotEqual(replacement['version_id'], corrected['version_id'])
        self.assertEqual(replacement['metadata'], corrected['metadata'])
        self.assertEqual(self.request('GET', '/api/sources')[1]['sources'][0]['version_id'], replacement['version_id'])
        versions = self.request('GET', f"/api/sources/{source['id']}/versions")[1]['versions']
        self.assertEqual([item['version_id'] for item in versions],
                         [source['version_id'], corrected['version_id'], replacement['version_id']])
        self.request('POST', f'/api/sessions/{sid}/sources', {'source_version_ids': [replacement['version_id']]})
        second = self.request('POST', f'/api/sessions/{sid}/answer', {})[1]
        self.assertIn('700 USD', second['answer'])
        self.assertEqual(second['selected_source_version_ids'], [replacement['version_id']])
        self.assertEqual(self.request('GET', f"/api/decisions/{first['id']}")[1], first)
        self.assertEqual(self.request('GET', f"/api/source-versions/{corrected['version_id']}/file"), (200, old_pdf))
        status, comparison = self.request('GET', f"/api/decisions/{first['id']}/compare/{second['id']}")
        self.assertEqual(status, 200)
        self.assertEqual(comparison['earlier']['id'], first['id'])
        self.assertEqual(comparison['later']['id'], second['id'])
        self.assertEqual(comparison['source_changes'][0]['from_version_id'], corrected['version_id'])
        self.assertEqual(comparison['source_changes'][0]['to_version_id'], replacement['version_id'])
        self.assertEqual(comparison['answer_changed'], True)

        self.request('POST', '/api/signup', {'email': 'b@example.com', 'password': 'another passphrase'})
        self.assertEqual(self.request('POST', f"/api/sources/{source['id']}/metadata", {'title': 'Wrong'})[0], 404)
        self.assertEqual(self.request('POST', f"/api/sources/{source['id']}/versions", {
            'filename': 'x.pdf', 'content_base64': base64.b64encode(new_pdf).decode()})[0], 404)
        self.assertEqual(self.request('GET', f"/api/decisions/{first['id']}/compare/{second['id']}")[0], 404)
        self.assertEqual(self.request('GET', f"/api/sources/{source['id']}/versions")[0], 404)
