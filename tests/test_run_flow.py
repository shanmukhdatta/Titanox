import base64
import json
import sqlite3
import tempfile
import threading
import time
import unittest
from pathlib import Path

from trustchain.app import AppHandler, _initialize
from tests import test_pdf_flow
from tests.test_docx_policy_flow import docx


class Server:
    def __init__(self, db_path):
        self.db_path = db_path


class RunFlowTest(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.db_path = Path(self.directory.name) / 'app.sqlite3'
        _initialize(self.db_path)
        self.server = Server(self.db_path)
        self.cookie = ''

    def tearDown(self):
        self.directory.cleanup()

    def request(self, method, path, body=None, cookie=None):
        data = json.dumps(body).encode() if body is not None else b''
        headers = [f'{method} {path} HTTP/1.1', 'Host: localhost', f'Content-Length: {len(data)}']
        if body is not None:
            headers.append('Content-Type: application/json')
        token = self.cookie if cookie is None else cookie
        if token:
            headers.append(f'Cookie: {token}')
        wire = ('\r\n'.join(headers) + '\r\n\r\n').encode() + data
        transport = test_pdf_flow.Transport(wire)
        AppHandler(transport, ('127.0.0.1', 0), self.server)
        response_headers, content = transport.output.getvalue().split(b'\r\n\r\n', 1)
        for line in response_headers.decode().split('\r\n'):
            if line.lower().startswith('set-cookie:'):
                self.cookie = line.split(':', 1)[1].strip().split(';', 1)[0]
        return int(response_headers.split(b' ', 2)[1]), json.loads(content)

    def setup_case(self):
        self.assertEqual(self.request('POST', '/api/signup', {'email': 'run@example.com', 'password': 'private passphrase'})[0], 201)
        source = self.request('POST', '/api/sources', {'filename': 'policy.pdf', 'content_base64': base64.b64encode(test_pdf_flow.PdfFlowTest.pdf('Policy: maximum cost is 500 USD.')).decode()})[1]
        session = self.request('POST', '/api/sessions', {'question': 'What is the maximum cost?'})[1]
        self.request('POST', f"/api/sessions/{session['id']}/sources", {'source_version_ids': [source['version_id']]})
        return source, session

    def wait_for(self, run_id, state):
        for _ in range(100):
            run = self.request('GET', f'/api/runs/{run_id}')[1]
            if run['status'] == state:
                return run
            time.sleep(.01)
        self.fail(f'Run did not reach {state}: {run}')

    def test_completed_run_has_recorded_work_and_keeps_frozen_sources(self):
        source, session = self.setup_case()
        status, run = self.request('POST', f"/api/sessions/{session['id']}/runs", {})
        self.assertEqual(status, 201)
        self.assertEqual(run['selected_source_version_ids'], [source['version_id']])
        self.request('POST', f"/api/sessions/{session['id']}/sources", {'source_version_ids': []})
        finished = self.wait_for(run['id'], 'completed')
        self.assertEqual([e['status'] for e in finished['events']], ['queued', 'answering', 'completed'])
        self.assertEqual(finished['decision']['status'], 'answered')
        self.assertIn('500 USD', finished['decision']['answer'])
        self.assertEqual(self.request('GET', f"/api/sessions/{session['id']}")[1]['question'], session['question'])
        self.assertEqual(self.request('GET', f"/api/runs/{run['id']}", cookie='')[0], 401)

    def test_cancelled_run_can_retry_without_losing_question_or_sources(self):
        source, session = self.setup_case()
        started = threading.Event()
        release = threading.Event()
        original = AppHandler._answer
        def slow_answer(handler, db, user_id, saved_session, selected_version_ids=None):
            started.set()
            release.wait(2)
            return original(handler, db, user_id, saved_session, selected_version_ids)
        AppHandler._answer = slow_answer
        try:
            run = self.request('POST', f"/api/sessions/{session['id']}/runs", {})[1]
            self.assertTrue(started.wait(2))
            cancelled = self.request('POST', f"/api/runs/{run['id']}/cancel", {})[1]
            self.assertEqual(cancelled['status'], 'cancelled')
            release.set()
            self.assertEqual(self.wait_for(run['id'], 'cancelled')['decision'], None)
        finally:
            release.set()
            AppHandler._answer = original
        status, retried = self.request('POST', f"/api/runs/{run['id']}/retry", {})
        self.assertEqual(status, 201)
        self.assertEqual(retried['retry_of'], run['id'])
        self.assertEqual(retried['selected_source_version_ids'], [source['version_id']])
        self.assertEqual(self.wait_for(retried['id'], 'completed')['decision']['status'], 'answered')
        self.assertEqual(self.request('GET', f"/api/sessions/{session['id']}")[1]['question'], session['question'])

    def test_failed_run_is_inspectable_and_retryable(self):
        source, session = self.setup_case()
        original = AppHandler._answer
        def broken_answer(*args):
            raise RuntimeError('temporary answer failure')
        AppHandler._answer = broken_answer
        try:
            failed_run = self.request('POST', f"/api/sessions/{session['id']}/runs", {})[1]
            failed = self.wait_for(failed_run['id'], 'failed')
            self.assertIn('temporary answer failure', failed['error'])
            self.assertEqual([event['status'] for event in failed['events']], ['queued', 'answering', 'failed'])
        finally:
            AppHandler._answer = original
        self.assertEqual(self.request('GET', f"/api/sessions/{session['id']}/runs")[1]['runs'][0]['id'], failed_run['id'])
        retry = self.request('POST', f"/api/runs/{failed_run['id']}/retry", {})[1]
        self.assertEqual(retry['selected_source_version_ids'], [source['version_id']])
        self.assertEqual(self.wait_for(retry['id'], 'completed')['decision']['status'], 'answered')

    def test_startup_recovers_orphaned_answering_run_without_rewriting_events(self):
        source, session = self.setup_case()
        started = threading.Event()
        release = threading.Event()
        original = AppHandler._answer

        def slow_answer(handler, db, user_id, saved_session, selected_version_ids=None):
            started.set()
            release.wait(2)
            return original(handler, db, user_id, saved_session, selected_version_ids)

        AppHandler._answer = slow_answer
        try:
            run = self.request('POST', f"/api/sessions/{session['id']}/runs", {})[1]
            self.assertTrue(started.wait(2))
            before = self.request('GET', f"/api/runs/{run['id']}")[1]
            self.assertEqual([event['status'] for event in before['events']], ['queued', 'answering'])

            _initialize(self.db_path)  # Simulate startup against a database left by an old worker.
            recovered = self.request('GET', f"/api/runs/{run['id']}")[1]
            self.assertEqual(recovered['status'], 'failed')
            self.assertIn('restart', recovered['error'].lower())
            self.assertEqual(recovered['events'][:2], before['events'])
            self.assertEqual([event['status'] for event in recovered['events']],
                             ['queued', 'answering', 'failed'])
            self.assertIsNone(recovered['decision'])

            _initialize(self.db_path)
            self.assertEqual(self.request('GET', f"/api/runs/{run['id']}")[1]['events'], recovered['events'])
        finally:
            release.set()
            AppHandler._answer = original

        retry = self.request('POST', f"/api/runs/{run['id']}/retry", {})[1]
        self.assertEqual(retry['retry_of'], run['id'])
        self.assertEqual(retry['selected_source_version_ids'], [source['version_id']])
        self.assertEqual(self.wait_for(retry['id'], 'completed')['decision']['status'], 'answered')
        time.sleep(.05)
        recovered = self.request('GET', f"/api/runs/{run['id']}")[1]
        self.assertEqual(recovered['status'], 'failed')
        self.assertEqual([event['status'] for event in recovered['events']],
                         ['queued', 'answering', 'failed'])
        self.assertIsNone(recovered['decision'])

    def test_startup_recovers_queued_run_and_keeps_owner_access(self):
        source, session = self.setup_case()
        owner_cookie = self.cookie
        with sqlite3.connect(self.db_path) as db:
            db.execute('INSERT INTO decision_runs VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)',
                       ('orphan-queued', session['id'], self._user_id(db),
                        json.dumps([source['version_id']]), 'queued', None, None, None,
                        '2026-01-01T00:00:00+00:00'))
            db.execute('INSERT INTO run_events (run_id, status, occurred_at) VALUES (?, ?, ?)',
                       ('orphan-queued', 'queued', '2026-01-01T00:00:00+00:00'))
        _initialize(self.db_path)
        recovered = self.request('GET', '/api/runs/orphan-queued')[1]
        self.assertEqual(recovered['status'], 'failed')
        self.assertEqual([event['status'] for event in recovered['events']], ['queued', 'failed'])
        self.cookie = ''
        self.request('POST', '/api/signup', {'email': 'queued-other@example.com', 'password': 'private passphrase'})
        self.assertEqual(self.request('GET', '/api/runs/orphan-queued')[0], 404)
        self.assertEqual(self.request('POST', '/api/runs/orphan-queued/retry', {})[0], 404)
        self.cookie = owner_cookie
        retry = self.request('POST', '/api/runs/orphan-queued/retry', {})[1]
        self.assertEqual(self.wait_for(retry['id'], 'completed')['decision']['status'], 'answered')

    def _user_id(self, db):
        return db.execute('SELECT id FROM users WHERE email = ?', ('run@example.com',)).fetchone()[0]

    def test_docx_run_uses_frozen_versions_and_policy_checks(self):
        self.request('POST', '/api/signup', {'email': 'docx-run@example.com', 'password': 'private passphrase'})
        sources = []
        for name, passage in (
            ('policy.docx', 'Approve applications when annual income is at least 50000 USD; otherwise reject.'),
            ('application.docx', 'Annual income: 62000 USD.'),
        ):
            status, source = self.request('POST', '/api/sources', {
                'filename': name, 'content_base64': base64.b64encode(docx(passage)).decode()})
            self.assertEqual(status, 201)
            sources.append(source['version_id'])
        session = self.request('POST', '/api/sessions', {'question': 'Should this application be approved?'})[1]
        self.request('POST', f"/api/sessions/{session['id']}/sources", {'source_version_ids': sources})
        run = self.request('POST', f"/api/sessions/{session['id']}/runs", {})[1]
        self.request('POST', f"/api/sessions/{session['id']}/sources", {'source_version_ids': []})
        finished = self.wait_for(run['id'], 'completed')
        self.assertEqual(set(finished['selected_source_version_ids']), set(sources))
        self.assertEqual(finished['decision']['outcome'], 'approved')
        self.assertEqual(finished['decision']['rule_checks'][0]['status'], 'satisfied')
        self.assertEqual(set(finished['decision']['selected_source_version_ids']), set(sources))

    def test_run_access_is_private_between_users(self):
        _, session = self.setup_case()
        run = self.request('POST', f"/api/sessions/{session['id']}/runs", {})[1]
        owner_cookie = self.cookie
        self.cookie = ''
        self.request('POST', '/api/signup', {'email': 'other@example.com', 'password': 'private passphrase'})
        self.assertEqual(self.request('GET', f"/api/runs/{run['id']}")[0], 404)
        self.assertEqual(self.request('POST', f"/api/runs/{run['id']}/cancel", {})[0], 404)
        self.assertEqual(self.request('POST', f"/api/runs/{run['id']}/retry", {})[0], 404)
        self.assertEqual(self.request('GET', f"/api/sessions/{session['id']}/runs")[0], 404)
        self.cookie = owner_cookie
        self.assertEqual(self.wait_for(run['id'], 'completed')['decision']['status'], 'answered')
