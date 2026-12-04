"""Small offline-first HTTP application for private decision sessions."""

import argparse
import base64
import binascii
import hashlib
import hmac
import json
import re
import secrets
import sqlite3
from datetime import datetime, timezone
from http import HTTPStatus
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from trustchain.audit import evidence_ref, gate, record_factual_search
from trustchain.confidence import annotate as annotate_confidence
from trustchain.evidence import extract_pdf, quote_answer, regions, search_regions
from trustchain.policy import decide as decide_policy, extract_docx, region_html
from trustchain import source_versions, runs, continuation, outcomes, spreadsheet, inspection, data_control, analytics, visual, feedback, groq_provider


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
            CREATE TABLE IF NOT EXISTS spreadsheet_cells (
                region_id TEXT PRIMARY KEY, sheet TEXT NOT NULL, cell TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS image_regions (
                region_id TEXT PRIMARY KEY, width INTEGER NOT NULL, height INTEGER NOT NULL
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
        source_versions.initialize(db)
        runs.initialize(db)
        outcomes.initialize(db)
        feedback.initialize(db)
        runs.recover_interrupted(db)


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
            "prediction": outcomes.frozen_prediction(row),
            "decision": {"status": "needs_evidence", "request": row["evidence_request"]},
        }
        decision = db.execute("SELECT record_json FROM decision_records WHERE session_id = ? ORDER BY created_at DESC, id DESC LIMIT 1", (row["id"],)).fetchone()
        if decision:
            result["decision"] = json.loads(decision["record_json"])
        result["selected_source_version_ids"] = [item["source_version_id"] for item in db.execute(
            "SELECT source_version_id FROM session_sources WHERE session_id = ? ORDER BY source_version_id", (row["id"],))]
        return result

    def _source(self, row):
        is_visual = visual.is_image(row["filename"])
        result = {"id": row["id"], "filename": row["filename"],
                "version_id": row["version_id"], "page_count": row["page_count"],
                "status": "failed" if is_visual else "ready", "extraction_method": row["extraction_method"],
                "format": row["filename"].rsplit(".", 1)[-1].lower(),
                "metadata": json.loads(row["metadata_json"]) if row["metadata_json"] else
                {"title": row["filename"], "issuer": "", "date": "", "role": "", "applicability": ""}}
        if is_visual:
            result["extraction_error"] = visual.EXTRACTION_ERROR
            result["image_width"] = row["image_width"]
            result["image_height"] = row["image_height"]
        return result

    def _source_rows(self, db, user_id):
        return source_versions.latest_rows(db, user_id)

    def _answer(self, db, user_id, session, selected_version_ids=None, continued_from=None):
        learner_version, suppressed_regions = feedback.active(db, user_id)
        selected = db.execute("""SELECT v.id FROM session_sources ss JOIN source_versions v
                                 ON v.id = ss.source_version_id
                                 WHERE ss.session_id = ? AND v.user_id = ?""",
                              (session["id"], user_id)).fetchall()
        version_ids = [row["id"] for row in selected] if selected_version_ids is None else selected_version_ids
        graph = {"nodes": [], "edges": []}
        formats = {}
        for version_id in version_ids:
            source = db.execute("""SELECT COALESCE(d.filename, s.filename) AS filename
                                   FROM source_versions v JOIN sources s ON s.id = v.source_id
                                   LEFT JOIN source_version_details d ON d.version_id = v.id
                                   WHERE v.id = ?""", (version_id,)).fetchone()
            formats[version_id] = source["filename"].rsplit(".", 1)[-1].lower()
            graph["nodes"].append({"id": version_id, "type": "source_version"})
            for row in db.execute("""SELECT r.*, c.sheet, c.cell, i.width AS image_width, i.height AS image_height FROM source_regions r
                                     LEFT JOIN spreadsheet_cells c ON c.region_id = r.id
                                     LEFT JOIN image_regions i ON i.region_id = r.id
                                     WHERE r.source_version_id = ?""", (version_id,)):
                location = ({"sheet": row["sheet"], "cell": row["cell"], "row": row["page"]}
                            if formats[version_id] in ("csv", "xlsx") else
                            {"paragraph": row["page"]} if formats[version_id] == "docx" else {"page": row["page"]})
                graph["nodes"].append({"id": row["id"], "type": "source_region", "source_version_id": version_id,
                                       **location, "start": row["start_offset"],
                                       "end": row["end_offset"], "text": row["text"],
                                       "format": formats[version_id],
                                       **({"image_width": row["image_width"], "image_height": row["image_height"],
                                           "interpretation_status": "failed"} if row["image_width"] is not None else {})})
                graph["edges"].append({"from": version_id, "to": row["id"], "type": "contains"})
        decision_id = secrets.token_hex(16)
        image_ids = [version_id for version_id, fmt in formats.items() if visual.is_image('.' + fmt)]
        extraction_failures = [{'source_version_id': version_id, 'reason': visual.EXTRACTION_ERROR}
                               for version_id in image_ids]
        question = session['question']
        needs_visual = bool(re.search(r'\b(image|picture|photo|chart|graph|diagram|bar|visual)\b', question, re.I))
        if image_ids and (needs_visual or len(image_ids) == len(version_ids)):
            record = {"id": decision_id, "session_id": session["id"], "status": "needs_evidence",
                      "answer": visual.EXTRACTION_ERROR, "selected_source_version_ids": version_ids,
                      "selected_sources": source_versions.selected_sources(db, version_ids), "graph": graph,
                      "material_claims": [], "used_evidence": [],
                      "extraction_failures": extraction_failures}
            graph["nodes"].append({"id": decision_id, "type": "decision"})
            if groq_provider.available():
                image_id = image_ids[0]
                region = next((node for node in graph['nodes'] if node['type'] == 'source_region'
                               and node['source_version_id'] == image_id), None)
                source = db.execute('SELECT content FROM source_versions WHERE id = ? AND user_id = ?',
                                    (image_id, user_id)).fetchone()
                if region and source:
                    mime = 'image/png' if formats[image_id] == 'png' else 'image/jpeg'
                    try:
                        proposal = groq_provider.candidate_for_image(question, source['content'], mime, region['id'])
                        observation = proposal.get('observation')
                        if (proposal.get('source_region_id') == region['id'] and
                                isinstance(observation, str) and 1 <= len(observation.strip()) <= 500):
                            candidate_id = 'candidate:' + decision_id
                            graph['nodes'].append({'id': candidate_id, 'type': 'candidate_claim',
                                                   'status': 'unverified', 'text': observation})
                            graph['edges'].extend([
                                {'from': region['id'], 'to': candidate_id, 'type': 'proposes'},
                                {'from': candidate_id, 'to': decision_id, 'type': 'considered_in'},
                            ])
                            record.update(status='indeterminate',
                                          answer='Provisional visual observation: ' + observation +
                                                 ' Review the original image before relying on it.',
                                          used_evidence=[{'source_region_id': region['id'],
                                                          'source_version_id': image_id,
                                                          'viewer_url': '/api/source-regions/' + region['id'],
                                                          'role': 'provisional_visual_source'}],
                                          model_version=groq_provider.vision_model(),
                                          model_attempt={'provider': 'Groq', 'model': groq_provider.vision_model(),
                                                         'status': 'provisional_visual_observation'})
                            region['interpretation_status'] = 'provisional'
                            record['extraction_failures'] = []
                        else:
                            record['model_attempt'] = {'provider': 'Groq', 'model': groq_provider.vision_model(),
                                                       'status': 'candidate_rejected'}
                    except groq_provider.GroqUnavailable:
                        record['model_attempt'] = {'provider': 'Groq', 'model': groq_provider.vision_model(),
                                                   'status': 'unavailable'}
            record = gate(record)
            record["prediction"] = outcomes.frozen_prediction(session)
            record["learner_version"] = learner_version
            annotate_confidence(record)
            if continued_from:
                record["continued_from_decision_id"] = continued_from
            db.execute("INSERT INTO decision_records VALUES (?, ?, ?, ?, ?)",
                       (decision_id, session["id"], user_id, json.dumps(record), _now()))
            return record
        policy_question = bool(
            re.match(r'^\s*(should|can|is|was|would|may|could|does|will|approve|reject)\b', question, re.I)
            and re.search(r'\b(approv\w*|reject\w*|eligib\w*)\b', question, re.I))
        has_sheet = any(fmt in ('csv', 'xlsx') for fmt in formats.values())
        has_text_document = any(fmt in ('pdf', 'docx') for fmt in formats.values())
        sheet_matches = spreadsheet.matching_cells(question, graph) if has_sheet else []
        excluded_images = [{'source_region_id': node['id'], 'source_version_id': node['source_version_id'],
                            'reason': visual.EXTRACTION_ERROR}
                           for node in graph['nodes'] if node['type'] == 'source_region'
                           and node.get('interpretation_status') == 'failed']
        if (policy_question and 'docx' in formats.values()) or (has_sheet and (sheet_matches or not has_text_document)):
            record = gate(decide_policy(question, graph, decision_id, version_ids)
                          if policy_question and 'docx' in formats.values() else spreadsheet.decide(question, graph, decision_id, version_ids))
            if extraction_failures:
                record['extraction_failures'] = extraction_failures
                record['excluded_evidence'] = excluded_images
            record["prediction"] = outcomes.frozen_prediction(session)
            record["session_id"] = session["id"]
            if continued_from:
                record["continued_from_decision_id"] = continued_from
            record["selected_sources"] = source_versions.selected_sources(db, version_ids)
            record["learner_version"] = learner_version
            annotate_confidence(record)
            db.execute("INSERT INTO decision_records VALUES (?, ?, ?, ?, ?)",
                       (decision_id, session["id"], user_id, json.dumps(record), _now()))
            return record
        excluded = set(suppressed_regions)
        if has_sheet and not sheet_matches:
            excluded.update(node['id'] for node in graph['nodes'] if node['type'] == 'source_region'
                            and node.get('format') in ('csv', 'xlsx'))
        if not re.search(r'\b(policy|rule|threshold|requirement)\b', question, re.I):
            excluded.update(node['id'] for node in graph['nodes'] if node['type'] == 'source_region'
                            and node.get('format') == 'docx' and
                            re.search(r'\b(approve|approval|reject|must|shall|required)\b', node['text'], re.I))
        matches = search_regions(question, graph, excluded_region_ids=excluded)
        model_quote = None
        model_attempt = None
        if not matches and groq_provider.available():
            candidates = [node for node in graph['nodes'] if node['type'] == 'source_region'
                          and node.get('format') in ('pdf', 'docx') and node['id'] not in excluded
                          and node.get('text')]
            if candidates:
                try:
                    proposal = groq_provider.candidate_for_text(question, candidates)
                    selected = next((node for node in candidates[:32]
                                     if node['id'] == proposal.get('source_region_id')), None)
                    quote = proposal.get('quote')
                    if selected and isinstance(quote, str) and len(quote.strip()) >= 12 and quote == selected['text']:
                        matches = [selected, *[node for node in candidates if node['id'] != selected['id']]]
                        model_quote = quote
                        model_attempt = {'provider': 'Groq', 'model': groq_provider.text_model(),
                                         'status': 'provisional_text_candidate'}
                    else:
                        model_attempt = {'provider': 'Groq', 'model': groq_provider.text_model(),
                                         'status': 'candidate_rejected'}
                except groq_provider.GroqUnavailable:
                    model_attempt = {'provider': 'Groq', 'model': groq_provider.text_model(),
                                     'status': 'unavailable'}
        region = matches[0] if matches else None
        record = {"id": decision_id, "session_id": session["id"],
                  "selected_source_version_ids": version_ids,
                  "selected_sources": source_versions.selected_sources(db, version_ids), "graph": graph,
                  "material_claims": [], "used_evidence": []}
        if extraction_failures:
            record['extraction_failures'] = extraction_failures
            record['excluded_evidence'] = excluded_images
        if model_attempt:
            record['model_attempt'] = model_attempt
            record['model_version'] = groq_provider.text_model()
        disputed = record_factual_search(record, session["question"], matches)
        if model_quote and len({node['text'] for node in matches}) > 1:
            record['opposing_evidence'] = [evidence_ref(node) for node in matches]
            record['prerequisites'] = [{'field': question, 'status': 'disputed',
                                        'source_region_ids': [node['id'] for node in matches]}]
            conflict_id = 'conflict:' + decision_id
            graph['nodes'].append({'id': conflict_id, 'type': 'conflict', 'status': 'disputed'})
            graph['edges'].extend({'from': node['id'], 'to': conflict_id, 'type': 'opposes'}
                                  for node in matches)
            disputed = True
        if disputed:
            record.update({"status": "indeterminate", "answer": "Selected passages conflict on the requested value. Review the cited passages."})
            record["used_evidence"] = [dict(ref, role="conflicting_passage") for ref in record["opposing_evidence"]]
            graph["nodes"].append({"id": decision_id, "type": "decision"})
        elif region:
            claim_id = secrets.token_hex(16)
            url = ('/api/source-regions/' + region['id'] if region.get('format') == 'docx' else
                   f'/api/source-versions/{region["source_version_id"]}/file#page={region["page"]}')
            record.update({"status": "indeterminate" if model_quote else "answered", "answer":
                           f'Provisional source passage: “{model_quote}” Review its relevance before relying on it.'
                           if model_quote else quote_answer(region)})
            record["used_evidence"].append({"source_region_id": region["id"],
                                            "source_version_id": region["source_version_id"],
                                            **({'paragraph': region['paragraph']} if 'paragraph' in region else
                                               {'page': region['page']}), "text": region["text"],
                                            "viewer_url": url, "role":
                                            "provisional_source" if model_quote else "used"})
            if not model_quote:
                record["material_claims"].append({"id": claim_id, "text": region["text"],
                                                   "status": "supported", "source_region_id": region["id"]})
            graph["nodes"].append({"id": claim_id, "type": "candidate_claim" if model_quote else "material_claim",
                                   "status": "unverified" if model_quote else "supported", "text": region["text"]})
            graph["nodes"].append({"id": decision_id, "type": "decision"})
            graph["edges"].extend([{"from": region["id"], "to": claim_id,
                                    "type": "proposes" if model_quote else "supports"},
                                   {"from": claim_id, "to": decision_id,
                                    "type": "considered_in" if model_quote else "used_in"}])
        else:
            record.update({"status": "needs_evidence", "answer": "No selected PDF passage directly addresses the question. Provide a relevant source or ask a more specific question."})
            graph["nodes"].append({"id": decision_id, "type": "decision"})
        record = gate(record)
        record["learner_version"] = learner_version
        record["prediction"] = outcomes.frozen_prediction(session)
        annotate_confidence(record)
        if continued_from:
            record["continued_from_decision_id"] = continued_from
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
        if path.startswith('/api/decisions/') and path.endswith('/corrections'):
            parts = path.split('/')
            if len(parts) != 5:
                self._send(HTTPStatus.NOT_FOUND, {'error': 'Not found'})
                return
            data = self._body()
            if data is None:
                return
            with self._db() as db:
                user_id = self._require_user(db)
                if not user_id:
                    return
                try:
                    result = feedback.submit(db, user_id, parts[3], data.get('claim_id'),
                                             data.get('source_region_id'), data.get('outcome_id'))
                except ValueError as exc:
                    self._send(HTTPStatus.BAD_REQUEST, {'error': str(exc)})
                    return
            self._send(HTTPStatus.NOT_FOUND if result is None else HTTPStatus.CREATED,
                       {'error': 'Decision not found'} if result is None else result)
            return
        if path.startswith('/api/decisions/') and path.endswith('/outcomes'):
            parts = path.split('/')
            if len(parts) != 5:
                self._send(HTTPStatus.NOT_FOUND, {'error': 'Not found'})
                return
            data = self._body()
            if data is None:
                return
            with self._db() as db:
                user_id = self._require_user(db)
                if not user_id:
                    return
                try:
                    result, error = outcomes.report(db, user_id, parts[3], data.get('source_version_id'))
                except ValueError as exc:
                    self._send(HTTPStatus.BAD_REQUEST, {'error': str(exc)})
                    return
            if error:
                self._send(HTTPStatus.NOT_FOUND if result is None else HTTPStatus.CONFLICT, {'error': error})
            else:
                self._send(HTTPStatus.CREATED, result)
            return
        if path.startswith('/api/decisions/') and path.endswith('/continue'):
            parts = path.split('/')
            if len(parts) != 5:
                self._send(HTTPStatus.NOT_FOUND, {'error': 'Not found'})
                return
            data = self._body()
            if data is None:
                return
            with self._db() as db:
                user_id = self._require_user(db)
                if not user_id:
                    return
                prior = continuation.pending(db, user_id, parts[3])
                if prior is None:
                    self._send(HTTPStatus.NOT_FOUND, {'error': 'Decision not found'})
                    return
                if prior is False:
                    self._send(HTTPStatus.CONFLICT, {'error': 'Decision is not pending'})
                    return
                try:
                    source_ids = continuation.context(db, user_id, prior, data.get('answer'))
                except ValueError as exc:
                    self._send(HTTPStatus.BAD_REQUEST, {'error': str(exc)})
                    return
            result = runs.start(self.server.db_path, prior['session_id'], user_id,
                                source_ids, self._answer, continued_from=parts[3])
            self._send(HTTPStatus.CREATED, result)
            return
        if path == "/api/signup":
            self._auth(True)
            return
        if path == "/api/signin":
            self._auth(False)
            return
        if path.startswith("/api/sources/") and (path.endswith("/metadata") or path.endswith("/versions")):
            parts = path.split("/")
            if len(parts) != 5:
                self._send(HTTPStatus.NOT_FOUND, {"error": "Not found"})
                return
            data = self._body(limit=8_000_000 if parts[4] == "versions" else 65536)
            if data is None:
                return
            with self._db() as db:
                user_id = self._require_user(db)
                if not user_id:
                    return
                if not source_versions.current(db, user_id, parts[3]):
                    self._send(HTTPStatus.NOT_FOUND, {"error": "Source not found"})
                    return
                try:
                    if parts[4] == "metadata":
                        source_versions.add_metadata_version(db, user_id, parts[3], data)
                    else:
                        source_versions.replace_file(db, user_id, parts[3], data.get("filename"), data.get("content_base64"))
                except ValueError as exc:
                    self._send(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                    return
                row = next(row for row in self._source_rows(db, user_id) if row["id"] == parts[3])
                result = self._source(row)
            self._send(HTTPStatus.CREATED, result)
            return
        if path.startswith('/api/runs/') and (path.endswith('/cancel') or path.endswith('/retry')):
            parts = path.split('/')
            if len(parts) != 5:
                self._send(HTTPStatus.NOT_FOUND, {'error': 'Not found'})
                return
            data = self._body()
            if data is None:
                return
            run_id, action = parts[3:5]
            with self._db() as db:
                user_id = self._require_user(db)
                if not user_id:
                    return
                run = runs.view(db, run_id, user_id)
                if run is None:
                    self._send(HTTPStatus.NOT_FOUND, {'error': 'Run not found'})
                    return
                if action == 'cancel':
                    if run['status'] not in ('queued', 'answering'):
                        self._send(HTTPStatus.CONFLICT, {'error': 'Run is no longer active'})
                        return
                    result = runs.cancel(db, run_id, user_id)
                    self._send(HTTPStatus.OK, result)
                    return
                if run['status'] not in ('failed', 'cancelled'):
                    self._send(HTTPStatus.CONFLICT, {'error': 'Only failed or cancelled runs can be retried'})
                    return
            result = runs.start(self.server.db_path, run['session_id'], user_id,
                                run['selected_source_version_ids'], self._answer, retry_of=run_id,
                                continued_from=run['continued_from_decision_id'])
            self._send(HTTPStatus.CREATED, result)
            return
        if path.startswith('/api/sessions/') and path.endswith('/runs'):
            parts = path.split('/')
            if len(parts) != 5:
                self._send(HTTPStatus.NOT_FOUND, {'error': 'Not found'})
                return
            data = self._body()
            if data is None:
                return
            session_id = parts[3]
            with self._db() as db:
                user_id = self._require_user(db)
                if not user_id:
                    return
                session = db.execute('SELECT * FROM decision_sessions WHERE id = ? AND user_id = ?',
                                     (session_id, user_id)).fetchone()
                if session is None:
                    self._send(HTTPStatus.NOT_FOUND, {'error': 'Session not found'})
                    return
                source_ids = [row['source_version_id'] for row in db.execute(
                    'SELECT source_version_id FROM session_sources WHERE session_id = ? ORDER BY source_version_id',
                    (session_id,))]
            result = runs.start(self.server.db_path, session_id, user_id, source_ids, self._answer)
            self._send(HTTPStatus.CREATED, result)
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
            if not isinstance(filename, str) or len(filename) > 255 or not filename.lower().endswith((".pdf", ".docx", ".csv", ".xlsx", ".png", ".jpg", ".jpeg")) or not isinstance(encoded, str):
                self._send(HTTPStatus.BAD_REQUEST, {"error": "Upload a PDF, DOCX, CSV, XLSX, PNG, or JPEG file"})
                return
            is_sheet = filename.lower().endswith((".csv", ".xlsx"))
            is_visual = visual.is_image(filename)
            try:
                content = base64.b64decode(encoded, validate=True)
                is_docx = filename.lower().endswith(".docx")
                signature = b"PK" if filename.lower().endswith((".docx", ".xlsx")) else b"%PDF-" if not is_sheet and not is_visual else b""
                if len(content) > 5_000_000 or not content.startswith(signature):
                    raise ValueError()
                dimensions = visual.decode(filename, content) if is_visual else None
                pages = ([{"page": 1, "text": ""}] if is_visual else
                         spreadsheet.extract(filename, content) if is_sheet else extract_docx(content) if is_docx else extract_pdf(content))
            except (ValueError, binascii.Error, OSError, TimeoutError) as exc:
                detail = str(exc) if (is_sheet or is_visual) and isinstance(exc, ValueError) else "upload a readable supported file"
                self._send(HTTPStatus.BAD_REQUEST, {"error": "Source could not be extracted: " + detail})
                return
            with self._db() as db:
                user_id = self._require_user(db)
                if not user_id:
                    return
                source_id, version_id = secrets.token_hex(16), secrets.token_hex(16)
                db.execute("INSERT INTO sources VALUES (?, ?, ?, ?)", (source_id, user_id, filename, _now()))
                db.execute("INSERT INTO source_versions VALUES (?, ?, ?, ?, ?, ?, ?)",
                           (version_id, source_id, user_id, content, len(pages), visual.METHOD if is_visual else "CSV UTF-8 cells" if filename.lower().endswith('.csv') else "OOXML cells" if is_sheet else "WordprocessingML paragraphs" if is_docx else "PDFKit selectable text", _now()))
                for region in (pages if is_docx or is_sheet or is_visual else regions(pages)):
                    region_id = secrets.token_hex(16)
                    db.execute("INSERT INTO source_regions VALUES (?, ?, ?, ?, ?, ?)",
                               (region_id, version_id, region["row"] if is_sheet else region["paragraph" if is_docx else "page"], region.get("start", 0), region.get("end", len(region["text"])), region["text"]))
                    if is_sheet:
                        db.execute("INSERT INTO spreadsheet_cells VALUES (?, ?, ?)", (region_id, region["sheet"], region["cell"]))
                    if is_visual:
                        db.execute("INSERT INTO image_regions VALUES (?, ?, ?)", (region_id, *dimensions))
                source_versions.details(db, version_id, filename,
                                        {"title": filename, "issuer": "", "date": "", "role": "", "applicability": ""})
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
            try:
                prediction = outcomes.validate_prediction(data.get('prediction'))
            except ValueError as exc:
                self._send(HTTPStatus.BAD_REQUEST, {'error': str(exc)})
                return
            with self._db() as db:
                user_id = self._require_user(db)
                if not user_id:
                    return
                session_id = secrets.token_hex(16)
                db.execute("INSERT INTO decision_sessions (id, user_id, question, evidence_request, created_at) VALUES (?, ?, ?, ?, ?)",
                           (session_id, user_id, question, _evidence_request(question), _now()))
                db.execute('UPDATE decision_sessions SET prediction_json = ? WHERE id = ?',
                           (json.dumps(prediction) if prediction else None, session_id))
                row = db.execute("SELECT * FROM decision_sessions WHERE id = ?", (session_id,)).fetchone()
                result = self._session(row, db)
            self._send(HTTPStatus.CREATED, result)
            return
        self._send(HTTPStatus.NOT_FOUND, {"error": "Not found"})

    def do_GET(self):
        path = urlsplit(self.path).path
        parts = path.split('/')
        if len(parts) == 5 and parts[1:3] == ['api', 'source-versions'] and parts[4] == 'regions':
            with self._db() as db:
                user_id = self._require_user(db)
                if not user_id:
                    return
                source = db.execute('SELECT 1 FROM source_versions WHERE id = ? AND user_id = ?',
                                    (parts[3], user_id)).fetchone()
                regions = ([{'id': row['id'], 'text': row['text'], 'location': row['page']}
                            for row in db.execute('SELECT id, text, page FROM source_regions WHERE source_version_id = ? ORDER BY page, start_offset',
                                                  (parts[3],))] if source else None)
            self._send(HTTPStatus.OK if source else HTTPStatus.NOT_FOUND,
                       {'regions': regions} if source else {'error': 'Source version not found'})
            return
        if path.startswith('/api/decisions/') and path.endswith('/corrections'):
            if len(parts) != 5:
                self._send(HTTPStatus.NOT_FOUND, {'error': 'Not found'})
                return
            with self._db() as db:
                user_id = self._require_user(db)
                if not user_id:
                    return
                corrections = feedback.list_corrections(db, user_id, parts[3])
            self._send(HTTPStatus.NOT_FOUND if corrections is None else HTTPStatus.OK,
                       {'error': 'Decision not found'} if corrections is None else {'corrections': corrections})
            return
        if path == '/api/analytics':
            with self._db() as db:
                user_id = self._require_user(db)
                if not user_id:
                    return
                result = analytics.workspace(db, user_id)
            self._send(HTTPStatus.OK, result)
            return
        if len(parts) == 5 and parts[1:3] == ['api', 'sources'] and parts[4] in ('export.json', 'deletion-impact'):
            with self._db() as db:
                user_id = self._require_user(db)
                if not user_id:
                    return
                result = (data_control.source_export(db, user_id, parts[3]) if parts[4] == 'export.json'
                          else data_control.source_impact(db, user_id, parts[3]))
            self._send(HTTPStatus.OK if result else HTTPStatus.NOT_FOUND,
                       result or {'error': 'Source not found'})
            return
        if len(parts) == 5 and parts[1:3] == ['api', 'sessions'] and parts[4] == 'export.json':
            with self._db() as db:
                user_id = self._require_user(db)
                if not user_id:
                    return
                result = data_control.session_export(db, user_id, parts[3])
            self._send(HTTPStatus.OK if result else HTTPStatus.NOT_FOUND,
                       result or {'error': 'Session not found'})
            return
        if path.startswith('/api/decisions/') and path.endswith('/outcomes'):
            parts = path.split('/')
            if len(parts) != 5:
                self._send(HTTPStatus.NOT_FOUND, {'error': 'Not found'})
                return
            with self._db() as db:
                user_id = self._require_user(db)
                if not user_id:
                    return
                reports = outcomes.list_reports(db, user_id, parts[3])
            self._send(HTTPStatus.NOT_FOUND if reports is None else HTTPStatus.OK,
                       {'error': 'Decision not found'} if reports is None else {'outcomes': reports})
            return
        if path.startswith('/api/decisions/') and path.rsplit('/', 1)[-1] in ('inspection', 'audit.json', 'report.txt'):
            parts = path.split('/')
            if len(parts) != 5:
                self._send(HTTPStatus.NOT_FOUND, {'error': 'Not found'})
                return
            with self._db() as db:
                user_id = self._require_user(db)
                if not user_id:
                    return
                row = db.execute('SELECT record_json FROM decision_records WHERE id = ? AND user_id = ?',
                                 (parts[3], user_id)).fetchone()
            if row is None:
                self._send(HTTPStatus.NOT_FOUND, {'error': 'Decision not found'})
                return
            record = json.loads(row['record_json'])
            if parts[4] == 'inspection':
                self._send(HTTPStatus.OK, inspection.inspect(record))
            elif parts[4] == 'audit.json':
                self._send(HTTPStatus.OK, inspection.audit(record))
            else:
                body = inspection.report(record).encode('utf-8')
                self.send_response(HTTPStatus.OK)
                self.send_header('Content-Type', 'text/plain; charset=utf-8')
                self.send_header('Content-Disposition', f'attachment; filename="decision-{parts[3]}.txt"')
                self.send_header('Content-Length', str(len(body)))
                self.send_header('Cache-Control', 'no-store')
                self.send_header('X-Content-Type-Options', 'nosniff')
                self.end_headers()
                self.wfile.write(body)
            return
        if path.startswith('/api/runs/') or (path.startswith('/api/sessions/') and path.endswith('/runs')):
            with self._db() as db:
                user_id = self._require_user(db)
                if not user_id:
                    return
                if path.startswith('/api/runs/'):
                    run = runs.view(db, path.split('/')[3], user_id)
                    if run is None:
                        self._send(HTTPStatus.NOT_FOUND, {'error': 'Run not found'})
                        return
                    self._send(HTTPStatus.OK, run)
                    return
                session_id = path.split('/')[3]
                session = db.execute('SELECT id FROM decision_sessions WHERE id = ? AND user_id = ?',
                                     (session_id, user_id)).fetchone()
                if session is None:
                    self._send(HTTPStatus.NOT_FOUND, {'error': 'Session not found'})
                    return
                ids = [row['id'] for row in db.execute(
                    'SELECT id FROM decision_runs WHERE session_id = ? AND user_id = ? ORDER BY created_at DESC, id DESC',
                    (session_id, user_id))]
                self._send(HTTPStatus.OK, {'runs': [runs.view(db, run_id, user_id) for run_id in ids]})
                return
        if path == "/":
            body = (STATIC / "index.html").read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(body)
            return
        if path == '/static/inspection.js':
            body = (STATIC / 'inspection.js').read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header('Content-Type', 'text/javascript; charset=utf-8')
            self.send_header('Content-Length', str(len(body)))
            self.send_header('X-Content-Type-Options', 'nosniff')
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
        if path.startswith("/api/sources/") and path.endswith("/versions"):
            parts = path.split("/")
            if len(parts) != 5:
                self._send(HTTPStatus.NOT_FOUND, {"error": "Not found"})
                return
            with self._db() as db:
                user_id = self._require_user(db)
                if not user_id:
                    return
                versions = source_versions.list_versions(db, user_id, parts[3])
            if versions is None:
                self._send(HTTPStatus.NOT_FOUND, {"error": "Source not found"})
            else:
                self._send(HTTPStatus.OK, {"versions": versions})
            return
        if path.startswith("/api/decisions/") and "/compare/" in path:
            parts = path.split("/")
            if len(parts) != 6 or parts[4] != "compare":
                self._send(HTTPStatus.NOT_FOUND, {"error": "Not found"})
                return
            with self._db() as db:
                user_id = self._require_user(db)
                if not user_id:
                    return
                rows = [db.execute("SELECT record_json FROM decision_records WHERE id = ? AND user_id = ?",
                                   (decision_id, user_id)).fetchone() for decision_id in (parts[3], parts[5])]
            if any(row is None for row in rows):
                self._send(HTTPStatus.NOT_FOUND, {"error": "Decision not found"})
                return
            earlier, later = (json.loads(row["record_json"]) for row in rows)
            if earlier["session_id"] != later["session_id"]:
                self._send(HTTPStatus.BAD_REQUEST, {"error": "Decisions belong to different sessions"})
                return
            self._send(HTTPStatus.OK, source_versions.compare(earlier, later))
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
                row = db.execute("""SELECT v.content, COALESCE(d.filename, s.filename) AS filename
                                    FROM source_versions v JOIN sources s ON s.id = v.source_id
                                    LEFT JOIN source_version_details d ON d.version_id = v.id
                                    WHERE v.id = ? AND v.user_id = ?""", (version_id, user_id)).fetchone()
            if not row:
                self._send(HTTPStatus.NOT_FOUND, {"error": "Source not found"})
                return
            body = row["content"]
            self.send_response(HTTPStatus.OK)
            media = {"docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                     "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                     "csv": "text/csv; charset=utf-8", "pdf": "application/pdf",
                     "png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg"}
            self.send_header("Content-Type", media[row["filename"].rsplit(".", 1)[-1].lower()])
            self.send_header("Content-Disposition", "inline")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(body)
            return
        if path.startswith("/api/source-regions/"):
            region_id = path.removeprefix("/api/source-regions/")
            with self._db() as db:
                user_id = self._require_user(db)
                if not user_id:
                    return
                row = db.execute("""SELECT r.text, r.page, r.source_version_id, c.sheet, c.cell,
                                           i.width AS image_width, i.height AS image_height,
                                           COALESCE(d.filename, s.filename) AS filename FROM source_regions r
                                    JOIN source_versions v ON v.id = r.source_version_id
                                    JOIN sources s ON s.id = v.source_id
                                    LEFT JOIN source_version_details d ON d.version_id = v.id
                                    LEFT JOIN spreadsheet_cells c ON c.region_id = r.id
                                    LEFT JOIN image_regions i ON i.region_id = r.id
                                    WHERE r.id = ? AND v.user_id = ?""", (region_id, user_id)).fetchone()
            if not row:
                self._send(HTTPStatus.NOT_FOUND, {"error": "Source region not found"})
                return
            body = (visual.region_html(row["source_version_id"], row["image_width"], row["image_height"], row["filename"])
                    if row["image_width"] is not None else
                    spreadsheet.region_html(row["text"], row["filename"], row["sheet"], row["cell"])
                    if row["cell"] else region_html(row["text"], row["filename"], row["page"],
                                                   'paragraph' if row['filename'].lower().endswith('.docx') else 'page'))
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(body)
            return
        if path.startswith("/api/sessions/") and path.endswith("/decisions"):
            parts = path.split("/")
            if len(parts) != 5:
                self._send(HTTPStatus.NOT_FOUND, {"error": "Not found"})
                return
            with self._db() as db:
                user_id = self._require_user(db)
                if not user_id:
                    return
                session = db.execute("SELECT id FROM decision_sessions WHERE id = ? AND user_id = ?",
                                     (parts[3], user_id)).fetchone()
                if not session:
                    self._send(HTTPStatus.NOT_FOUND, {"error": "Session not found"})
                    return
                rows = db.execute("""SELECT record_json FROM decision_records
                                     WHERE session_id = ? AND user_id = ? ORDER BY rowid""",
                                  (parts[3], user_id)).fetchall()
            self._send(HTTPStatus.OK, {"decisions": [json.loads(row["record_json"]) for row in rows]})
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

    def do_DELETE(self):
        parts = urlsplit(self.path).path.split('/')
        if len(parts) != 4 or parts[1] != 'api' or parts[2] not in ('sources', 'sessions', 'decisions'):
            self._send(HTTPStatus.NOT_FOUND, {'error': 'Not found'})
            return
        kind, item_id = parts[2:]
        with self._db() as db:
            user_id = self._require_user(db)
            if not user_id:
                return
            if kind == 'sources':
                result = data_control.delete_source(db, user_id, item_id)
            elif kind == 'sessions':
                result = data_control.delete_session(db, user_id, item_id)
            else:
                result = data_control.delete_decision(db, user_id, item_id)
        self._send(HTTPStatus.OK if result else HTTPStatus.NOT_FOUND,
                   {'deleted': True, 'impact': result} if result else {'error': kind[:-1].title() + ' not found'})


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
