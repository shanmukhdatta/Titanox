import io
import json
import tempfile
import unittest
from pathlib import Path

from trustchain.app import AppHandler, _initialize


class Transport:
    def __init__(self, request):
        self.input = io.BytesIO(request)
        self.output = io.BytesIO()

    def makefile(self, mode, buffer_size=None):
        return self.input if "r" in mode else self.output

    def sendall(self, data):
        self.output.write(data)


class Server:
    def __init__(self, db_path):
        self.db_path = db_path


class Client:
    def __init__(self):
        self.cookie = ""


class SessionFlowTest(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        db_path = Path(self.directory.name) / "app.sqlite3"
        _initialize(db_path)
        self.server = Server(db_path)

    def tearDown(self):
        self.directory.cleanup()

    def client(self):
        return Client()

    def request(self, client, method, path, body=None):
        data = json.dumps(body).encode() if body is not None else b""
        lines = [f"{method} {path} HTTP/1.1", "Host: localhost", f"Content-Length: {len(data)}"]
        if body is not None:
            lines.append("Content-Type: application/json")
        if client.cookie:
            lines.append(f"Cookie: {client.cookie}")
        wire = ("\r\n".join(lines) + "\r\n\r\n").encode() + data
        transport = Transport(wire)
        AppHandler(transport, ("127.0.0.1", 0), self.server)
        headers, content = transport.output.getvalue().split(b"\r\n\r\n", 1)
        for line in headers.decode().split("\r\n"):
            if line.lower().startswith("set-cookie:"):
                client.cookie = line.split(":", 1)[1].strip().split(";", 1)[0]
        return int(headers.split(b" ", 2)[1]), json.loads(content)

    def test_private_session_and_evidence_request_survive_reload(self):
        alice = self.client()
        bob = self.client()
        status, _ = self.request(alice, "POST", "/api/signup", {"email": "alice@example.com", "password": "private passphrase"})
        self.assertEqual(status, 201)
        status, _ = self.request(bob, "POST", "/api/signup", {"email": "bob@example.com", "password": "another passphrase"})
        self.assertEqual(status, 201)

        question = "Can I park overnight in the visitor lot?"
        status, session = self.request(alice, "POST", "/api/sessions", {"question": question})
        self.assertEqual(status, 201)
        self.assertEqual(session["question"], question)
        self.assertEqual(session["decision"]["status"], "needs_evidence")
        self.assertIn("visitor lot", session["decision"]["request"])
        self.assertIn("document or record", session["decision"]["request"])
        self.assertIn("applicable rules", session["decision"]["request"])

        status, reopened = self.request(alice, "GET", f"/api/sessions/{session['id']}")
        self.assertEqual(status, 200)
        self.assertEqual(reopened, session)
        status, listing = self.request(alice, "GET", "/api/sessions")
        self.assertEqual(status, 200)
        self.assertEqual([item["id"] for item in listing["sessions"]], [session["id"]])

        self.assertEqual(self.request(bob, "GET", f"/api/sessions/{session['id']}")[0], 404)
        self.assertEqual(self.request(bob, "GET", "/api/sessions")[1]["sessions"], [])

        # A new browser can sign in and reopen the saved Session.
        returning_alice = self.client()
        status, _ = self.request(returning_alice, "POST", "/api/signin", {"email": "alice@example.com", "password": "private passphrase"})
        self.assertEqual(status, 200)
        self.assertEqual(self.request(returning_alice, "GET", f"/api/sessions/{session['id']}")[1], session)
        self.assertEqual(self.request(self.client(), "GET", f"/api/sessions/{session['id']}")[0], 401)


if __name__ == "__main__":
    unittest.main()
