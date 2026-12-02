"""Small offline-first HTTP application for private decision sessions."""

import argparse
import base64
import binascii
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

from trustchain.evidence import choose_region, extract_pdf, quote_answer, regions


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
            CREATE TABLE IF NOT EXISTS sources (
                id TEXT PRIMARY KEY, user_id TEXT NOT NULL, filename TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS source_versions (
                id TEXT PRIMARY KEY, source_id TEXT NOT NULL, user_id TEXT NOT NULL,
                content BLOB NOT NULL, page_count INTEGER NOT NULL,
                extraction_method TEXT NOT NULL, created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS source_regions (
                id TEXT PRIMARY KEY, source_version_id TEXT NOT NULL,
                page INTEGER NOT NULL, start_offset INTEGER NOT NULL,
                end_offset INTEGER NOT NULL, text TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS session_sources (
                session_id TEXT NOT NULL, source_version_id TEXT NOT NULL,
                PRIMARY KEY (session_id, source_version_id)
            );
            CREATE TABLE IF NOT EXISTS decision_records (
                id TEXT PRIMARY KEY, session_id TEXT NOT NULL, user_id TEXT NOT NULL,
                record_json TEXT NOT NULL, created_at TEXT NOT NULL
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

    def _body(self, limit=65536):
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if size > limit or size <= 0:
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

    def _session(self, row, db):
        result = {
            "id": row["id"], "question": row["question"], "created_at": row["created_at"],
            "decision": {"status": "needs_evidence", "request": row["evidence_request"]},
        }
        decision = db.execute("SELECT record_json FROM decision_records WHERE session_id = ? ORDER BY created_at DESC, id DESC LIMIT 1", (row["id"],)).fetchone()
        if decision:
            result["decision"] = json.loads(decision["record_json"])
        result["selected_source_version_ids"] = [item["source_version_id"] for item in db.execute(
            "SELECT source_version_id FROM session_sources WHERE session_id = ? ORDER BY source_version_id", (row["id"],))]
        return result

    def _source(self, row):
        return {"id": row["id"], "filename": row["filename"],
                "version_id": row["version_id"], "page_count": row["page_count"],
                "status": "ready", "extraction_method": row["extraction_method"]}

    def _source_rows(self, db, user_id):
        return db.execute("""SELECT s.*, v.id AS version_id, v.page_count, v.extraction_method
                             FROM sources s JOIN source_versions v ON v.source_id = s.id
                             WHERE s.user_id = ? ORDER BY s.created_at DESC, s.id DESC""", (user_id,)).fetchall()

    def _answer(self, db, user_id, session):
        selected = db.execute("""SELECT v.id FROM session_sources ss JOIN source_versions v
                                 ON v.id = ss.source_version_id
                                 WHERE ss.session_id = ? AND v.user_id = ?""",
                              (session["id"], user_id)).fetchall()
        version_ids = [row["id"] for row in selected]
        graph = {"nodes": [], "edges": []}
        for version_id in version_ids:
            graph["nodes"].append({"id": version_id, "type": "source_version"})
            for row in db.execute("SELECT * FROM source_regions WHERE source_version_id = ?", (version_id,)):
                graph["nodes"].append({"id": row["id"], "type": "source_region", "source_version_id": version_id,
                                       "page": row["page"], "start": row["start_offset"],
                                       "end": row["end_offset"], "text": row["text"]})
                graph["edges"].append({"from": version_id, "to": row["id"], "type": "contains"})
        region = choose_region(session["question"], graph)
        decision_id = secrets.token_hex(16)
        record = {"id": decision_id, "session_id": session["id"],
                  "selected_source_version_ids": version_ids, "graph": graph,
                  "material_claims": [], "used_evidence": []}
        if region:
            claim_id = secrets.token_hex(16)
            url = f'/api/source-versions/{region["source_version_id"]}/file#page={region["page"]}'
            record.update({"status": "answered", "answer": quote_answer(region)})
            record["used_evidence"].append({"source_region_id": region["id"],
                                            "source_version_id": region["source_version_id"],
                                            "page": region["page"], "text": region["text"],
                                            "viewer_url": url, "role": "used"})
            record["material_claims"].append({"id": claim_id, "text": region["text"],
                                               "status": "supported", "source_region_id": region["id"]})
            graph["nodes"].append({"id": claim_id, "type": "material_claim", "text": region["text"]})
            graph["nodes"].append({"id": decision_id, "type": "decision"})
            graph["edges"].extend([{"from": region["id"], "to": claim_id, "type": "supports"},
                                   {"from": claim_id, "to": decision_id, "type": "used_in"}])
        else:
            record.update({"status": "needs_evidence", "answer": "No selected PDF passage directly addresses the question. Provide a relevant source or ask a more specific question."})
            graph["nodes"].append({"id": decision_id, "type": "decision"})
        db.execute("INSERT INTO decision_records VALUES (?, ?, ?, ?, ?)",
                   (decision_id, session["id"], user_id, json.dumps(record), _now()))
        return record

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
        if path == "/api/sources":
            with self._db() as db:
                if not self._require_user(db):
                    return
            data = self._body(limit=8_000_000)
            if data is None:
                return
            filename = data.get("filename")
            encoded = data.get("content_base64")
            if not isinstance(filename, str) or not filename.lower().endswith(".pdf") or not isinstance(encoded, str):
                self._send(HTTPStatus.BAD_REQUEST, {"error": "Upload a PDF file"})
                return
            try:
                content = base64.b64decode(encoded, validate=True)
                if len(content) > 5_000_000 or not content.startswith(b"%PDF-"):
                    raise ValueError()
                pages = extract_pdf(content)
            except (ValueError, binascii.Error, OSError, TimeoutError):
                self._send(HTTPStatus.BAD_REQUEST, {"error": "PDF could not be extracted; upload a selectable-text PDF"})
                return
            with self._db() as db:
                user_id = self._require_user(db)
                if not user_id:
                    return
                source_id, version_id = secrets.token_hex(16), secrets.token_hex(16)
                db.execute("INSERT INTO sources VALUES (?, ?, ?, ?)", (source_id, user_id, filename, _now()))
                db.execute("INSERT INTO source_versions VALUES (?, ?, ?, ?, ?, ?, ?)",
                           (version_id, source_id, user_id, content, len(pages), "PDFKit selectable text", _now()))
                for region in regions(pages):
                    db.execute("INSERT INTO source_regions VALUES (?, ?, ?, ?, ?, ?)",
                               (secrets.token_hex(16), version_id, region["page"], region["start"], region["end"], region["text"]))
                source = self._source(self._source_rows(db, user_id)[0])
            self._send(HTTPStatus.CREATED, source)
            return
        if path.startswith("/api/sessions/") and path.endswith("/sources"):
            data = self._body()
            if data is None:
                return
            ids = data.get("source_version_ids")
            if not isinstance(ids, list) or len(ids) > 50 or any(not isinstance(i, str) for i in ids):
                self._send(HTTPStatus.BAD_REQUEST, {"error": "Select source versions"})
                return
            session_id = path.split("/")[3]
            with self._db() as db:
                user_id = self._require_user(db)
                if not user_id:
                    return
                session = db.execute("SELECT * FROM decision_sessions WHERE id = ? AND user_id = ?", (session_id, user_id)).fetchone()
                if not session:
                    self._send(HTTPStatus.NOT_FOUND, {"error": "Session not found"})
                    return
                allowed = {row["id"] for row in db.execute("SELECT id FROM source_versions WHERE user_id = ?", (user_id,))}
                if not set(ids) <= allowed:
                    self._send(HTTPStatus.BAD_REQUEST, {"error": "Unknown source version"})
                    return
                db.execute("DELETE FROM session_sources WHERE session_id = ?", (session_id,))
                db.executemany("INSERT INTO session_sources VALUES (?, ?)", [(session_id, i) for i in set(ids)])
                result = self._session(session, db)
            self._send(HTTPStatus.OK, result)
            return
        if path.startswith("/api/sessions/") and path.endswith("/answer"):
            data = self._body()
            if data is None:
                return
            session_id = path.split("/")[3]
            with self._db() as db:
                user_id = self._require_user(db)
                if not user_id:
                    return
                session = db.execute("SELECT * FROM decision_sessions WHERE id = ? AND user_id = ?", (session_id, user_id)).fetchone()
                if not session:
                    self._send(HTTPStatus.NOT_FOUND, {"error": "Session not found"})
                    return
                result = self._answer(db, user_id, session)
            self._send(HTTPStatus.CREATED, result)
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
                result = self._session(row, db)
            self._send(HTTPStatus.CREATED, result)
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
        if path == "/api/sources":
            with self._db() as db:
                user_id = self._require_user(db)
                if not user_id:
                    return
                result = {"sources": [self._source(row) for row in self._source_rows(db, user_id)]}
            self._send(HTTPStatus.OK, result)
            return
        if path.startswith("/api/decisions/"):
            decision_id = path.removeprefix("/api/decisions/")
            with self._db() as db:
                user_id = self._require_user(db)
                if not user_id:
                    return
                row = db.execute("SELECT record_json FROM decision_records WHERE id = ? AND user_id = ?",
                                 (decision_id, user_id)).fetchone()
            if not row:
                self._send(HTTPStatus.NOT_FOUND, {"error": "Decision not found"})
                return
            self._send(HTTPStatus.OK, json.loads(row["record_json"]))
            return
        if path.startswith("/api/source-versions/") and path.endswith("/file"):
            version_id = path.split("/")[3]
            with self._db() as db:
                user_id = self._require_user(db)
                if not user_id:
                    return
                row = db.execute("SELECT content FROM source_versions WHERE id = ? AND user_id = ?", (version_id, user_id)).fetchone()
            if not row:
                self._send(HTTPStatus.NOT_FOUND, {"error": "Source not found"})
                return
            body = row["content"]
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "application/pdf")
            self.send_header("Content-Disposition", "inline")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(body)
            return
        if path == "/api/sessions" or path.startswith("/api/sessions/"):
            with self._db() as db:
                user_id = self._require_user(db)
                if not user_id:
                    return
                if path == "/api/sessions":
                    rows = db.execute("SELECT * FROM decision_sessions WHERE user_id = ? ORDER BY created_at DESC, id DESC", (user_id,)).fetchall()
                    result = {"sessions": [self._session(row, db) for row in rows]}
                else:
                    session_id = path.removeprefix("/api/sessions/")
                    row = db.execute("SELECT * FROM decision_sessions WHERE id = ? AND user_id = ?", (session_id, user_id)).fetchone()
                    if not row:
                        self._send(HTTPStatus.NOT_FOUND, {"error": "Session not found"})
                        return
                    result = self._session(row, db)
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
