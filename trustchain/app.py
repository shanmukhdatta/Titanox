"""Small offline-first HTTP application for private decision sessions."""

import argparse
import hashlib
import hmac
import json
import secrets
import sqlite3
from datetime import datetime, timezone
from http import HTTPStatus
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit


STATIC = Path(__file__).parent / "static"


def _now():
    return datetime.now(timezone.utc).isoformat()


def _hash_password(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 240000).hex()


def _evidence_request(question):
    return (
        f"Please provide a document or record that directly addresses: {question} "
        "Include any applicable rules, exceptions, and facts needed to answer. "
        "I cannot answer this from the question alone."
    )


def _initialize(db_path):
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as db:
        db.executescript("""
            PRAGMA journal_mode=WAL;
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY, email TEXT NOT NULL UNIQUE,
                salt TEXT NOT NULL, password_hash TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS auth_sessions (
                token_hash TEXT PRIMARY KEY, user_id TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id)
            );
            CREATE TABLE IF NOT EXISTS decision_sessions (
                id TEXT PRIMARY KEY, user_id TEXT NOT NULL,
                question TEXT NOT NULL, evidence_request TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id)
            );
        """)


class AppHandler(BaseHTTPRequestHandler):
    server_version = "TrustChain/0.1"

    def log_message(self, format, *args):
        pass

    def _db(self):
        db = sqlite3.connect(self.server.db_path)
        db.row_factory = sqlite3.Row
        return db

    def _send(self, status, value, cookie=None):
        body = json.dumps(value).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        if cookie:
            self.send_header("Set-Cookie", cookie)
        self.end_headers()
        self.wfile.write(body)

    def _body(self):
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if size > 65536 or size <= 0:
                raise ValueError()
            value = json.loads(self.rfile.read(size))
            if not isinstance(value, dict):
                raise ValueError()
            return value
        except (ValueError, json.JSONDecodeError):
            self._send(HTTPStatus.BAD_REQUEST, {"error": "Invalid JSON request"})
            return None

    def _user_id(self, db):
        cookie = SimpleCookie()
        try:
            cookie.load(self.headers.get("Cookie", ""))
            token = cookie["trustchain_session"].value
        except Exception:
            return None
        digest = hashlib.sha256(token.encode()).hexdigest()
        row = db.execute("SELECT user_id FROM auth_sessions WHERE token_hash = ?", (digest,)).fetchone()
        return row["user_id"] if row else None

    def _require_user(self, db):
        user_id = self._user_id(db)
        if not user_id:
            self._send(HTTPStatus.UNAUTHORIZED, {"error": "Sign in required"})
        return user_id

    def _session(self, row):
        return {
            "id": row["id"], "question": row["question"], "created_at": row["created_at"],
            "decision": {"status": "needs_evidence", "request": row["evidence_request"]},
        }

    def _auth(self, signup):
        data = self._body()
        if data is None:
            return
        email = str(data.get("email", "")).strip().lower()
        password = data.get("password", "")
        if "@" not in email or not isinstance(password, str) or len(password) < 12:
            self._send(HTTPStatus.BAD_REQUEST, {"error": "Use an email and a password of at least 12 characters"})
            return
        with self._db() as db:
            if signup:
                user_id, salt = secrets.token_hex(16), secrets.token_hex(16)
                try:
                    db.execute("INSERT INTO users VALUES (?, ?, ?, ?)", (user_id, email, salt, _hash_password(password, salt)))
                except sqlite3.IntegrityError:
                    self._send(HTTPStatus.CONFLICT, {"error": "Email already registered"})
                    return
            else:
                row = db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
                if not row or not hmac.compare_digest(_hash_password(password, row["salt"]), row["password_hash"]):
                    self._send(HTTPStatus.UNAUTHORIZED, {"error": "Invalid credentials"})
                    return
                user_id = row["id"]
            token = secrets.token_urlsafe(32)
            db.execute("INSERT INTO auth_sessions VALUES (?, ?)", (hashlib.sha256(token.encode()).hexdigest(), user_id))
        cookie = f"trustchain_session={token}; HttpOnly; SameSite=Lax; Path=/"
        self._send(HTTPStatus.CREATED if signup else HTTPStatus.OK, {"email": email}, cookie)

    def do_POST(self):
        path = urlsplit(self.path).path
        if path == "/api/signup":
            self._auth(True)
            return
        if path == "/api/signin":
            self._auth(False)
            return
        if path == "/api/sessions":
            data = self._body()
            if data is None:
                return
            question = data.get("question")
            if not isinstance(question, str) or not question.strip() or len(question) > 2000:
                self._send(HTTPStatus.BAD_REQUEST, {"error": "Enter a question of at most 2000 characters"})
                return
            question = question.strip()
            with self._db() as db:
                user_id = self._require_user(db)
                if not user_id:
                    return
                session_id = secrets.token_hex(16)
                db.execute("INSERT INTO decision_sessions VALUES (?, ?, ?, ?, ?)",
                           (session_id, user_id, question, _evidence_request(question), _now()))
                row = db.execute("SELECT * FROM decision_sessions WHERE id = ?", (session_id,)).fetchone()
            self._send(HTTPStatus.CREATED, self._session(row))
            return
        self._send(HTTPStatus.NOT_FOUND, {"error": "Not found"})

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/":
            body = (STATIC / "index.html").read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(body)
            return
        if path == "/api/me":
            with self._db() as db:
                user_id = self._require_user(db)
                if not user_id:
                    return
                row = db.execute("SELECT email FROM users WHERE id = ?", (user_id,)).fetchone()
            self._send(HTTPStatus.OK, {"email": row["email"]})
            return
        if path == "/api/sessions" or path.startswith("/api/sessions/"):
            with self._db() as db:
                user_id = self._require_user(db)
                if not user_id:
                    return
                if path == "/api/sessions":
                    rows = db.execute("SELECT * FROM decision_sessions WHERE user_id = ? ORDER BY created_at DESC, id DESC", (user_id,)).fetchall()
                    result = {"sessions": [self._session(row) for row in rows]}
                else:
                    session_id = path.removeprefix("/api/sessions/")
                    row = db.execute("SELECT * FROM decision_sessions WHERE id = ? AND user_id = ?", (session_id, user_id)).fetchone()
                    if not row:
                        self._send(HTTPStatus.NOT_FOUND, {"error": "Session not found"})
                        return
                    result = self._session(row)
            self._send(HTTPStatus.OK, result)
            return
        self._send(HTTPStatus.NOT_FOUND, {"error": "Not found"})


def create_server(host="127.0.0.1", port=8000, db_path=Path("trustchain.sqlite3")):
    db_path = Path(db_path)
    _initialize(db_path)
    server = ThreadingHTTPServer((host, port), AppHandler)
    server.db_path = db_path
    return server


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--db", type=Path, default=Path("trustchain.sqlite3"))
    args = parser.parse_args()
    server = create_server(args.host, args.port, args.db)
    print(f"TrustChain AI: http://{args.host}:{server.server_port}", flush=True)
    server.serve_forever()
