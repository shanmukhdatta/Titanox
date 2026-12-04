"""Frozen predictions and later source-backed outcome comparisons."""

import json
import re
import secrets
from datetime import datetime, timezone


def initialize(db):
    columns = {row[1] for row in db.execute('PRAGMA table_info(decision_sessions)')}
    if 'prediction_json' not in columns:
        db.execute('ALTER TABLE decision_sessions ADD COLUMN prediction_json TEXT')
    db.execute('''CREATE TABLE IF NOT EXISTS outcome_reports (
        id TEXT PRIMARY KEY, decision_id TEXT NOT NULL, user_id TEXT NOT NULL,
        source_version_id TEXT NOT NULL, created_at TEXT NOT NULL)''')


def validate_prediction(value):
    if value is None:
        return None
    if not isinstance(value, dict):
        raise ValueError('Prediction must give a metric, expected value, and conditions')
    result = {}
    for key in ('metric', 'expected_value', 'conditions'):
        item = value.get(key)
        if not isinstance(item, str) or not item.strip() or len(item) > 200:
            raise ValueError('Prediction must give a metric, expected value, and conditions')
        result[key] = item.strip()
    if not re.fullmatch(r'[A-Za-z][A-Za-z0-9 ]{2,79}', result['metric']):
        raise ValueError('Use a plain-text measurable metric')
    return result


def frozen_prediction(session):
    return json.loads(session['prediction_json']) if session['prediction_json'] else None


def report(db, user_id, decision_id, source_version_id):
    decision = db.execute('SELECT record_json, created_at FROM decision_records WHERE id = ? AND user_id = ?',
                          (decision_id, user_id)).fetchone()
    if not decision:
        return None, 'Decision not found'
    record = json.loads(decision['record_json'])
    if not record.get('prediction'):
        return False, 'Decision has no frozen prediction'
    if not isinstance(source_version_id, str):
        raise ValueError('Choose a result Source version')
    source = db.execute('SELECT created_at FROM source_versions WHERE id = ? AND user_id = ?',
                        (source_version_id, user_id)).fetchone()
    if not source:
        raise ValueError('Result Source version not found in this workspace')
    if source['created_at'] <= decision['created_at']:
        return False, 'Result Source must be uploaded after the Decision'
    existing = db.execute('SELECT id FROM outcome_reports WHERE decision_id = ? AND source_version_id = ?',
                          (decision_id, source_version_id)).fetchone()
    if existing:
        return False, 'Result Source was already reported for this Decision'
    report_id = secrets.token_hex(16)
    db.execute('INSERT INTO outcome_reports VALUES (?, ?, ?, ?, ?)',
               (report_id, decision_id, user_id, source_version_id, datetime.now(timezone.utc).isoformat()))
    return view(db, user_id, decision_id, report_id), None


def list_reports(db, user_id, decision_id):
    decision = db.execute('SELECT record_json FROM decision_records WHERE id = ? AND user_id = ?',
                          (decision_id, user_id)).fetchone()
    if not decision:
        return None
    record = json.loads(decision['record_json'])
    rows = db.execute('SELECT * FROM outcome_reports WHERE decision_id = ? AND user_id = ? ORDER BY created_at, rowid',
                      (decision_id, user_id)).fetchall()
    prediction = record.get('prediction')
    metric = prediction['metric'] if prediction else ''
    observations = {}
    for row in rows:
        regions = db.execute('SELECT id, page, text FROM source_regions WHERE source_version_id = ? ORDER BY page, start_offset',
                             (row['source_version_id'],)).fetchall()
        matches = [(region, match.group(1).strip()) for region in regions
                   for match in [re.fullmatch(re.escape(metric) + r':\s*([^.;\n]+)\.', region['text'].strip(), re.I)]
                   if match and prediction]
        values = {value.casefold() for _, value in matches}
        observations[row['id']] = matches[0] if len(values) == 1 and matches else None
    values = {observation[1].casefold() for observation in observations.values() if observation}
    conflict = len(values) > 1
    results = []
    for row in rows:
        observation = observations[row['id']]
        status = 'unverified' if not observation else 'conflicted' if conflict else 'verified'
        comparison = ('unknown' if status != 'verified' else
                      'match' if observation[1].casefold() == prediction['expected_value'].casefold() else 'mismatch')
        justification = ('supported_at_decision_time' if record.get('status') == 'answered' and
                         record.get('proof_obligations') and
                         all(item['status'] == 'satisfied' for item in record['proof_obligations'])
                         else 'unresolved_at_decision_time')
        graph = {'nodes': [{'id': decision_id, 'type': 'decision'},
                           {'id': row['source_version_id'], 'type': 'source_version'},
                           {'id': row['id'], 'type': 'outcome', 'status': status}],
                 'edges': [{'from': decision_id, 'to': row['id'], 'type': 'has_outcome'},
                           {'from': row['source_version_id'], 'to': row['id'], 'type': 'reports'}]}
        evidence = None
        if observation:
            region, value = observation
            graph['nodes'].append({'id': region['id'], 'type': 'source_region', 'text': region['text'],
                                   'paragraph': region['page']})
            graph['edges'].extend([{'from': row['source_version_id'], 'to': region['id'], 'type': 'contains'},
                                   {'from': region['id'], 'to': row['id'], 'type': 'supports'}])
            evidence = {'source_region_id': region['id'], 'source_version_id': row['source_version_id'],
                        'paragraph': region['page'], 'text': region['text'],
                        'viewer_url': '/api/source-regions/' + region['id']}
        results.append({'id': row['id'], 'decision_id': decision_id, 'source_version_id': row['source_version_id'],
                        'status': status, 'observed_value': observation[1] if observation else None,
                        'result_evidence': evidence, 'prediction': prediction,
                        'prediction_comparison': comparison, 'decision_justification': justification,
                        'error_category': 'unknown', 'verification_scope': 'supplied_workspace_records_only',
                        'graph': graph})
    return results


def view(db, user_id, decision_id, report_id):
    return next(item for item in list_reports(db, user_id, decision_id) if item['id'] == report_id)
