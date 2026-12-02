"""Persisted decision run status and execution around the existing answer operation."""

import json
import secrets
import sqlite3
import threading
from datetime import datetime, timezone


def _now():
    return datetime.now(timezone.utc).isoformat()


def initialize(db):
    db.executescript("""
        CREATE TABLE IF NOT EXISTS decision_runs (
            id TEXT PRIMARY KEY, session_id TEXT NOT NULL, user_id TEXT NOT NULL,
            selected_source_version_ids TEXT NOT NULL, status TEXT NOT NULL,
            decision_id TEXT, error TEXT, retry_of TEXT, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS run_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT, run_id TEXT NOT NULL,
            status TEXT NOT NULL, occurred_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS run_continuations (
            run_id TEXT PRIMARY KEY, continued_from_decision_id TEXT NOT NULL
        );
    """)


def recover_interrupted(db):
    """Close runs whose process-local workers cannot survive a server restart."""
    db.execute('BEGIN IMMEDIATE')
    rows = db.execute("SELECT id FROM decision_runs WHERE status IN ('queued', 'answering')").fetchall()
    for row in rows:
        run_id = row[0]
        db.execute('UPDATE decision_runs SET error = ? WHERE id = ?',
                   ('Interrupted by server restart; retry this run.', run_id))
        _event(db, run_id, 'failed')
    db.commit()


def _event(db, run_id, status):
    db.execute('UPDATE decision_runs SET status = ? WHERE id = ?', (status, run_id))
    db.execute('INSERT INTO run_events (run_id, status, occurred_at) VALUES (?, ?, ?)',
               (run_id, status, _now()))


def view(db, run_id, user_id):
    row = db.execute('SELECT * FROM decision_runs WHERE id = ? AND user_id = ?', (run_id, user_id)).fetchone()
    if row is None:
        return None
    decision = None
    if row['decision_id']:
        record = db.execute('SELECT record_json FROM decision_records WHERE id = ? AND user_id = ?',
                            (row['decision_id'], user_id)).fetchone()
        if record:
            decision = json.loads(record['record_json'])
    continuation = db.execute('SELECT continued_from_decision_id FROM run_continuations WHERE run_id = ?',
                              (run_id,)).fetchone()
    return {
        'id': row['id'], 'session_id': row['session_id'], 'status': row['status'],
        'selected_source_version_ids': json.loads(row['selected_source_version_ids']),
        'decision': decision, 'error': row['error'], 'retry_of': row['retry_of'],
        'continued_from_decision_id': continuation['continued_from_decision_id'] if continuation else None,
        'created_at': row['created_at'],
        'events': [dict(event) for event in db.execute(
            'SELECT status, occurred_at FROM run_events WHERE run_id = ? ORDER BY id', (run_id,))],
    }


def start(db_path, session_id, user_id, source_ids, answer_fn, retry_of=None, continued_from=None):
    run_id = secrets.token_hex(16)
    with sqlite3.connect(db_path) as db:
        db.execute('INSERT INTO decision_runs VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)',
                   (run_id, session_id, user_id, json.dumps(source_ids), 'queued', None, None, retry_of, _now()))
        if continued_from:
            db.execute('INSERT INTO run_continuations VALUES (?, ?)', (run_id, continued_from))
        _event(db, run_id, 'queued')
    worker = threading.Thread(target=_execute, args=(db_path, run_id, user_id, answer_fn), daemon=True)
    worker.start()
    with sqlite3.connect(db_path) as db:
        db.row_factory = sqlite3.Row
        return view(db, run_id, user_id)


def _execute(db_path, run_id, user_id, answer_fn):
    try:
        with sqlite3.connect(db_path) as db:
            db.row_factory = sqlite3.Row
            row = db.execute('SELECT * FROM decision_runs WHERE id = ?', (run_id,)).fetchone()
            if row['status'] != 'queued':
                return
            _event(db, run_id, 'answering')
            db.commit()
            session = db.execute('SELECT * FROM decision_sessions WHERE id = ? AND user_id = ?',
                                 (row['session_id'], user_id)).fetchone()
            # This existing answer operation performs graph construction, passage selection,
            # answer formation and decision persistence as one synchronous step.
            continuation = db.execute('SELECT continued_from_decision_id FROM run_continuations WHERE run_id = ?',
                                      (run_id,)).fetchone()
            if continuation:
                decision = answer_fn(db, user_id, session, json.loads(row['selected_source_version_ids']),
                                     continued_from=continuation['continued_from_decision_id'])
            else:
                decision = answer_fn(db, user_id, session, json.loads(row['selected_source_version_ids']))
            with sqlite3.connect(db_path) as check:
                status = check.execute('SELECT status FROM decision_runs WHERE id = ?', (run_id,)).fetchone()[0]
            if status != 'answering':
                db.rollback()
                return
            db.execute('UPDATE decision_runs SET decision_id = ? WHERE id = ?', (decision['id'], run_id))
            _event(db, run_id, 'completed')
    except Exception as exc:
        # A failed run remains visible; retry creates a new attempt with the same frozen context.
        with sqlite3.connect(db_path) as db:
            row = db.execute('SELECT status FROM decision_runs WHERE id = ?', (run_id,)).fetchone()
            if row and row[0] in ('queued', 'answering'):
                db.execute('UPDATE decision_runs SET error = ? WHERE id = ?',
                           (f'{type(exc).__name__}: {exc}', run_id))
                _event(db, run_id, 'failed')


def cancel(db, run_id, user_id):
    run = view(db, run_id, user_id)
    if run is None:
        return None
    if run['status'] in ('queued', 'answering'):
        _event(db, run_id, 'cancelled')
        return view(db, run_id, user_id)
    return run
