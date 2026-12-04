"""Prepare an immutable user answer and select context for a pending Decision."""

import json
import secrets
from io import BytesIO
from xml.sax.saxutils import escape
from zipfile import ZipFile

from trustchain import source_versions


def pending(db, user_id, decision_id):
    row = db.execute('SELECT record_json FROM decision_records WHERE id = ? AND user_id = ?',
                     (decision_id, user_id)).fetchone()
    if row is None:
        return None
    record = json.loads(row['record_json'])
    return record if record.get('status') == 'needs_evidence' else False


def _answer_document(answer):
    xml = ('<?xml version="1.0" encoding="UTF-8"?>'
           '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
           '<w:body><w:p><w:r><w:t>' + escape(answer) +
           '</w:t></w:r></w:p></w:body></w:document>')
    output = BytesIO()
    with ZipFile(output, 'w') as archive:
        archive.writestr('word/document.xml', xml)
    return output.getvalue()


def context(db, user_id, record, answer):
    session_id = record['session_id']
    source_ids = [row['source_version_id'] for row in db.execute(
        'SELECT source_version_id FROM session_sources WHERE session_id = ? ORDER BY source_version_id',
        (session_id,))]
    if answer is None and not set(source_ids).difference(record['selected_source_version_ids']):
        raise ValueError('Provide the missing answer or add a new Source to this Session')
    if answer is not None:
        if not isinstance(answer, str) or not answer.strip() or len(answer) > 2000:
            raise ValueError('Provide an answer of at most 2000 characters')
        answer = answer.strip()
        source_id, version_id, region_id = (secrets.token_hex(16) for _ in range(3))
        filename = 'User answer.docx'
        now = source_versions.now()
        db.execute('INSERT INTO sources VALUES (?, ?, ?, ?)', (source_id, user_id, filename, now))
        db.execute('INSERT INTO source_versions VALUES (?, ?, ?, ?, ?, ?, ?)',
                   (version_id, source_id, user_id, _answer_document(answer), 1, 'User-supplied answer', now))
        db.execute('INSERT INTO source_regions VALUES (?, ?, ?, ?, ?, ?)',
                   (region_id, version_id, 1, 0, len(answer), answer))
        source_versions.details(db, version_id, filename,
                                {'title': 'User answer', 'issuer': 'Session user', 'date': '',
                                 'role': 'application', 'applicability': 'Current Session'})
        db.execute('INSERT INTO session_sources VALUES (?, ?)', (session_id, version_id))
        source_ids.append(version_id)
    return source_ids
