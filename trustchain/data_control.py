"""Owner-scoped export and erasure of private workspace data."""

import base64
import json

from trustchain import source_versions


def source_export(db, user_id, source_id):
    source = db.execute('SELECT * FROM sources WHERE id = ? AND user_id = ?', (source_id, user_id)).fetchone()
    if not source:
        return None
    versions = []
    for row in db.execute('SELECT * FROM source_versions WHERE source_id = ? AND user_id = ? ORDER BY rowid',
                          (source_id, user_id)):
        detail = db.execute('SELECT filename FROM source_version_details WHERE version_id = ?', (row['id'],)).fetchone()
        versions.append({'id': row['id'], 'filename': detail['filename'] if detail else source['filename'],
                         'metadata': source_versions.metadata_for(db, row['id'], source['filename']),
                         'created_at': row['created_at'], 'extraction_method': row['extraction_method'],
                         'content_base64': base64.b64encode(row['content']).decode()})
    return {'id': source_id, 'filename': source['filename'], 'created_at': source['created_at'],
            'versions': versions}


def session_export(db, user_id, session_id):
    session = db.execute('SELECT * FROM decision_sessions WHERE id = ? AND user_id = ?', (session_id, user_id)).fetchone()
    if not session:
        return None
    decisions = db.execute('SELECT record_json FROM decision_records WHERE session_id = ? AND user_id = ? ORDER BY rowid',
                           (session_id, user_id)).fetchall()
    selected = db.execute('SELECT source_version_id FROM session_sources WHERE session_id = ?', (session_id,)).fetchall()
    return {'id': session_id, 'question': session['question'], 'created_at': session['created_at'],
            'selected_source_version_ids': [row['source_version_id'] for row in selected],
            'decisions': [json.loads(row['record_json']) for row in decisions]}


def source_impact(db, user_id, source_id):
    source = db.execute('SELECT id, filename FROM sources WHERE id = ? AND user_id = ?', (source_id, user_id)).fetchone()
    if not source:
        return None
    versions = {row['id'] for row in db.execute('SELECT id FROM source_versions WHERE source_id = ? AND user_id = ?', (source_id, user_id))}
    affected = []
    for row in db.execute('SELECT id, session_id, record_json FROM decision_records WHERE user_id = ?', (user_id,)):
        record = json.loads(row['record_json'])
        matched = versions.intersection(record.get('selected_source_version_ids', []))
        matched.update(ref.get('source_version_id') for ref in record.get('evidence_gaps', [])
                       if ref.get('source_version_id') in versions)
        outcome = db.execute('SELECT source_version_id FROM outcome_reports WHERE decision_id = ? AND user_id = ?',
                             (row['id'], user_id)).fetchall()
        matched.update(item['source_version_id'] for item in outcome if item['source_version_id'] in versions)
        if matched:
            affected.append({'id': row['id'], 'session_id': row['session_id'],
                             'source_version_ids': sorted(matched)})
    return {'source_id': source_id, 'filename': source['filename'], 'affected_decisions': affected,
            'warning': f"Deleting {source['filename']} removes every version and makes evidence in {len(affected)} historical audit(s) uninspectable."}


def _redacted_record(record, removed_versions):
    gaps = list(record.get('evidence_gaps', []))
    gaps.extend({'source_version_id': version_id, 'reason': 'Source deleted; historical evidence is unavailable'}
                for version_id in sorted(removed_versions)
                if version_id not in {gap['source_version_id'] for gap in gaps})
    # Decision prose, graph nodes, checks, and citations can all quote deleted Source
    # content. Keep only the audit identity and an explicit, non-clickable gap.
    return {'id': record['id'], 'session_id': record['session_id'], 'status': record.get('status'),
            'answer': 'Historical answer unavailable because source evidence was deleted.',
            'evidence_gaps': gaps, 'selected_source_version_ids': record.get('selected_source_version_ids', []),
            'selected_sources': [], 'used_evidence': [], 'opposing_evidence': [],
            'considered_evidence': [], 'excluded_evidence': [], 'material_claims': [],
            'rule_checks': [], 'proof_obligations': [], 'graph': {'nodes': [], 'edges': []}}


def delete_source(db, user_id, source_id):
    impact = source_impact(db, user_id, source_id)
    if impact is None:
        return None
    versions = [row['id'] for row in db.execute('SELECT id FROM source_versions WHERE source_id = ? AND user_id = ?', (source_id, user_id))]
    version_set = set(versions)
    removed_regions = {row['id'] for row in db.execute(
        'SELECT r.id FROM source_regions r JOIN source_versions v ON v.id = r.source_version_id '
        'WHERE v.source_id = ? AND v.user_id = ?', (source_id, user_id))}
    for row in db.execute('SELECT id, result_json FROM corrections WHERE user_id = ?', (user_id,)).fetchall():
        correction = json.loads(row['result_json'])
        if (correction['source_region_id'] in removed_regions or
                correction['superseded_region_id'] in removed_regions):
            db.execute('DELETE FROM corrections WHERE id = ? AND user_id = ?', (row['id'], user_id))
    for row in db.execute('SELECT id, record_json FROM decision_records WHERE user_id = ?', (user_id,)).fetchall():
        record = json.loads(row['record_json'])
        removed = version_set.intersection(record.get('selected_source_version_ids', []))
        removed.update(item['source_version_id'] for item in db.execute(
            'SELECT source_version_id FROM outcome_reports WHERE decision_id = ? AND user_id = ?', (row['id'], user_id))
            if item['source_version_id'] in version_set)
        if removed:
            db.execute('UPDATE decision_records SET record_json = ? WHERE id = ? AND user_id = ?',
                       (json.dumps(_redacted_record(record, removed)), row['id'], user_id))
    for version_id in versions:
        db.execute('DELETE FROM spreadsheet_cells WHERE region_id IN (SELECT id FROM source_regions WHERE source_version_id = ?)', (version_id,))
        db.execute('DELETE FROM image_regions WHERE region_id IN (SELECT id FROM source_regions WHERE source_version_id = ?)', (version_id,))
        db.execute('DELETE FROM source_regions WHERE source_version_id = ?', (version_id,))
        db.execute('DELETE FROM source_version_details WHERE version_id = ?', (version_id,))
        db.execute('DELETE FROM session_sources WHERE source_version_id = ?', (version_id,))
        db.execute('DELETE FROM outcome_reports WHERE source_version_id = ? AND user_id = ?', (version_id, user_id))
        for run in db.execute('SELECT id, selected_source_version_ids FROM decision_runs WHERE user_id = ?', (user_id,)).fetchall():
            selected = json.loads(run['selected_source_version_ids'])
            if version_id in selected:
                db.execute('UPDATE decision_runs SET selected_source_version_ids = ?, status = ? WHERE id = ?',
                           (json.dumps([item for item in selected if item != version_id]), 'cancelled', run['id']))
    db.execute('DELETE FROM source_versions WHERE source_id = ? AND user_id = ?', (source_id, user_id))
    db.execute('DELETE FROM sources WHERE id = ? AND user_id = ?', (source_id, user_id))
    return impact


def delete_decision(db, user_id, decision_id):
    row = db.execute('SELECT id FROM decision_records WHERE id = ? AND user_id = ?', (decision_id, user_id)).fetchone()
    if not row:
        return False
    db.execute('DELETE FROM corrections WHERE decision_id = ? AND user_id = ?', (decision_id, user_id))
    db.execute('DELETE FROM outcome_reports WHERE decision_id = ? AND user_id = ?', (decision_id, user_id))
    db.execute('UPDATE decision_runs SET decision_id = NULL WHERE decision_id = ? AND user_id = ?', (decision_id, user_id))
    db.execute('DELETE FROM decision_records WHERE id = ? AND user_id = ?', (decision_id, user_id))
    return True


def delete_session(db, user_id, session_id):
    row = db.execute('SELECT id FROM decision_sessions WHERE id = ? AND user_id = ?', (session_id, user_id)).fetchone()
    if not row:
        return False
    db.execute('DELETE FROM corrections WHERE decision_id IN '
               '(SELECT id FROM decision_records WHERE session_id = ? AND user_id = ?)', (session_id, user_id))
    db.execute('DELETE FROM outcome_reports WHERE decision_id IN (SELECT id FROM decision_records WHERE session_id = ? AND user_id = ?)', (session_id, user_id))
    db.execute('DELETE FROM decision_records WHERE session_id = ? AND user_id = ?', (session_id, user_id))
    db.execute('DELETE FROM session_sources WHERE session_id = ?', (session_id,))
    db.execute('DELETE FROM run_events WHERE run_id IN (SELECT id FROM decision_runs WHERE session_id = ? AND user_id = ?)', (session_id, user_id))
    db.execute('DELETE FROM run_continuations WHERE run_id IN (SELECT id FROM decision_runs WHERE session_id = ? AND user_id = ?)', (session_id, user_id))
    db.execute('DELETE FROM decision_runs WHERE session_id = ? AND user_id = ?', (session_id, user_id))
    db.execute('DELETE FROM decision_sessions WHERE id = ? AND user_id = ?', (session_id, user_id))
    return True
