"""Summaries calculated from a signed-in Workspace's durable records."""

from collections import Counter
import json

from trustchain import outcomes


def workspace(db, user_id):
    rows = db.execute('SELECT id, record_json FROM decision_records WHERE user_id = ?',
                      (user_id,)).fetchall()
    records = [(row['id'], json.loads(row['record_json'])) for row in rows]
    decisions = {'total': len(records), 'answered': 0, 'abstentions': 0,
                 'conflicts': 0, 'missing_information': 0}
    outcome_counts = {'reports': 0, 'verified': 0, 'unverified': 0,
                      'conflicted': 0, 'matches': 0, 'mismatches': 0}
    errors = Counter()
    for decision_id, record in records:
        status = record.get('status')
        decisions['answered'] += status == 'answered'
        # An indeterminate Decision withholds an answer, including when a
        # policy cannot be checked. A request for information is counted below.
        decisions['abstentions'] += status in ('indeterminate', 'abstained')
        checks = record.get('rule_checks') or []
        prerequisites = record.get('prerequisites') or []
        graph = record.get('graph') or {}
        decisions['conflicts'] += (any(item.get('status') in ('disputed', 'conflicting') for item in prerequisites)
                                   or any(item.get('status') == 'conflicting' for item in checks)
                                   or any(node.get('type') == 'conflict' for node in graph.get('nodes', [])))
        decisions['missing_information'] += (status == 'needs_evidence'
                                             or any(item.get('status') == 'unknown' for item in prerequisites))
        for report in outcomes.list_reports(db, user_id, decision_id):
            outcome_counts['reports'] += 1
            outcome_counts[report['status']] += 1
            comparison = report['prediction_comparison']
            if report['status'] == 'verified' and comparison == 'match':
                outcome_counts['matches'] += 1
            if report['status'] == 'verified' and comparison == 'mismatch':
                outcome_counts['mismatches'] += 1
            if report['status'] == 'verified' and comparison == 'mismatch':
                errors[report['error_category']] += 1
    return {'decisions': decisions, 'outcomes': outcome_counts,
            'error_categories': dict(sorted(errors.items()))}
