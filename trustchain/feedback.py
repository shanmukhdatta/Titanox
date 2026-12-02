"""Workspace-local, evaluated correction of obsolete factual source regions."""
import json
import re
import secrets
from datetime import datetime, timezone

from trustchain.evidence import search_regions


def initialize(db):
    db.execute('''CREATE TABLE IF NOT EXISTS learner_versions (
        user_id TEXT NOT NULL, version INTEGER NOT NULL, suppressed_regions_json TEXT NOT NULL,
        evaluation_json TEXT NOT NULL, created_at TEXT NOT NULL,
        PRIMARY KEY (user_id, version))''')
    db.execute('''CREATE TABLE IF NOT EXISTS corrections (
        id TEXT PRIMARY KEY, decision_id TEXT NOT NULL, user_id TEXT NOT NULL,
        result_json TEXT NOT NULL, created_at TEXT NOT NULL)''')


def active(db, user_id):
    row = db.execute('SELECT version, suppressed_regions_json FROM learner_versions WHERE user_id = ? ORDER BY version DESC LIMIT 1',
                     (user_id,)).fetchone()
    return (row['version'], set(json.loads(row['suppressed_regions_json']))) if row else (0, set())


def _signature(text):
    return re.sub(r'\b\d+(?:\.\d+)?\b', '#', text.casefold().strip())


def _numbers(text):
    return tuple(re.findall(r'\b\d+(?:\.\d+)?\b', text))


def _evaluate(old, new, question, suppressed):
    """Execute the candidate retrieval policy on a private regression and two prepared domains."""
    def node(id, text):
        return {'id': id, 'type': 'source_region', 'text': text}
    old_node, new_node = node(old['id'], old['text']), node(new['id'], new['text'])
    old_only = search_regions(question, {'nodes': [old_node]}, excluded_region_ids=suppressed)
    mixed = search_regions(question, {'nodes': [old_node, new_node]}, excluded_region_ids=suppressed)
    corrected = search_regions(question, {'nodes': [new_node]}, excluded_region_ids=suppressed)
    regression_passed = (not old_only and bool(mixed) and mixed[0]['id'] == new['id']
                         and bool(corrected) and corrected[0]['id'] == new['id'])
    prepared = [
        ('What is the maximum cost?', [node('prepared-parking', 'The maximum cost is 250 USD.')], 'prepared-parking'),
        ('When does the library close?', [node('prepared-library', 'The library closes at 8 PM.')], 'prepared-library'),
    ]
    broader = all(search_regions(q, {'nodes': nodes}, excluded_region_ids=suppressed)[0]['id'] == expected
                  for q, nodes, expected in prepared)
    return {'regression_passed': regression_passed, 'broader_cases': len(prepared),
            'broader_passed': broader, 'prepared_domains': ['parking', 'library_hours']}


def submit(db, user_id, decision_id, claim_id, source_region_id, outcome_id=None):
    row = db.execute('SELECT record_json FROM decision_records WHERE id = ? AND user_id = ?',
                     (decision_id, user_id)).fetchone()
    if not row:
        return None
    record = json.loads(row['record_json'])
    observed_value = None
    if outcome_id is not None:
        reports = __import__('trustchain.outcomes', fromlist=['list_reports']).list_reports(db, user_id, decision_id)
        matching = next((item for item in reports if item['id'] == outcome_id and
                         item['status'] == 'verified' and item['prediction_comparison'] == 'mismatch'), None)
        if matching is None:
            raise ValueError('Verified wrong outcome required')
        observed_value = matching['observed_value']
    claim = next((item for item in record.get('material_claims', []) if item['id'] == claim_id), None)
    if not claim or claim.get('source_region_id') is None:
        raise ValueError('Choose a recorded source-backed claim')
    old_id = claim['source_region_id']
    old = db.execute('''SELECT r.*, v.source_id, v.rowid AS version_order, d.filename FROM source_regions r
                        JOIN source_versions v ON v.id = r.source_version_id
                        JOIN source_version_details d ON d.version_id = v.id
                        WHERE r.id = ? AND v.user_id = ?''', (old_id, user_id)).fetchone()
    new = db.execute('''SELECT r.*, v.source_id, v.rowid AS version_order, d.filename FROM source_regions r
                        JOIN source_versions v ON v.id = r.source_version_id
                        JOIN source_version_details d ON d.version_id = v.id
                        WHERE r.id = ? AND v.user_id = ?''', (source_region_id, user_id)).fetchone()
    if not old or not new:
        raise ValueError('Source Region not found in this workspace')
    version, suppressed = active(db, user_id)
    latest = db.execute('SELECT MAX(rowid) AS version_order FROM source_versions WHERE source_id = ? AND user_id = ?',
                        (old['source_id'], user_id)).fetchone()['version_order']
    question = db.execute('SELECT question FROM decision_sessions WHERE id = ? AND user_id = ?',
                          (record['session_id'], user_id)).fetchone()['question']
    grounded = (old['filename'].lower().endswith('.pdf') and new['filename'].lower().endswith('.pdf')
                and old['source_id'] == new['source_id'] and new['version_order'] > old['version_order']
                and new['version_order'] == latest
                and new['id'] != old['id'] and _signature(old['text']) == _signature(new['text'])
                and _numbers(old['text']) and _numbers(old['text']) != _numbers(new['text'])
                and (observed_value is None or _numbers(observed_value) == _numbers(new['text']))
                and bool(search_regions(question, {'nodes': [{'id': new['id'], 'type': 'source_region',
                                                                'text': new['text']}] })))
    evaluation = None
    status = 'disputed'
    if grounded:
        candidate = suppressed | {old_id}
        evaluation = _evaluate(old, new, question, candidate)
        if evaluation['regression_passed'] and evaluation['broader_passed']:
            version += 1
            db.execute('INSERT INTO learner_versions VALUES (?, ?, ?, ?, ?)',
                       (user_id, version, json.dumps(sorted(candidate)), json.dumps(evaluation),
                        datetime.now(timezone.utc).isoformat()))
            status = 'activated'
        else:
            status = 'rejected_evaluation'
    correction_id = secrets.token_hex(16)
    # Persist identifiers only: Source deletion must leave no recoverable case text here.
    graph = {'nodes': [{'id': old_id, 'type': 'source_region'},
                       {'id': new['id'], 'type': 'source_region'},
                       {'id': correction_id, 'type': 'correction', 'status': status}],
             'edges': [{'from': old_id, 'to': new['id'], 'type': 'superseded_by'},
                       {'from': new['id'], 'to': correction_id, 'type': 'supports'}]}
    result = {'id': correction_id, 'decision_id': decision_id, 'status': status,
              'component': 'workspace_evidence_guard', 'learner_version': version,
              'source_region_id': new['id'], 'superseded_region_id': old_id,
              'evaluation': evaluation, 'graph': graph,
              'reason': None if status == 'activated' else 'Correction is unsupported or conflicts with the cited source lineage' if not grounded else 'Candidate failed evaluation'}
    db.execute('INSERT INTO corrections VALUES (?, ?, ?, ?, ?)',
               (correction_id, decision_id, user_id, json.dumps(result), datetime.now(timezone.utc).isoformat()))
    return result


def list_corrections(db, user_id, decision_id):
    if not db.execute('SELECT 1 FROM decision_records WHERE id = ? AND user_id = ?',
                      (decision_id, user_id)).fetchone():
        return None
    return [json.loads(row['result_json']) for row in db.execute(
        'SELECT result_json FROM corrections WHERE decision_id = ? AND user_id = ? ORDER BY created_at, rowid',
        (decision_id, user_id))]
