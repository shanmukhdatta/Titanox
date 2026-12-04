"""Evidence support assessments and the whole-decision calibration gate."""

from trustchain.calibration_eval import evaluated_record


ASSESSMENT_VERSION = 'evidence-rubric-v1'

def _matches_evaluated_scope(record):
    """The fixture only covers approved outcomes under one complete DOCX rule."""
    if record.get('status') != 'answered' or record.get('outcome') != 'approved':
        return False
    if record.get('opposing_evidence') or len(record.get('proof_obligations', [])) != 1:
        return False
    if record['proof_obligations'][0]['status'] != 'satisfied':
        return False
    checks = record.get('rule_checks', [])
    if len(checks) != 1 or checks[0].get('kind') != 'base' or checks[0].get('status') != 'satisfied':
        return False
    check = checks[0]
    threshold = check.get('threshold')
    observed = check.get('observed_value')
    if (check.get('field') != 'annual income' or check.get('unit') != 'USD' or
            check.get('operator') not in ('>=', '<=', '>', '<') or
            type(threshold) is not int or type(observed) is not int or
            not 29000 <= threshold <= 97000 or
            not 28000 <= observed <= 98000):
        return False
    regions = [node for node in record['graph']['nodes'] if node['type'] == 'source_region']
    return (len(regions) == 2 and all(node.get('format') == 'docx' for node in regions) and
            len({node['source_version_id'] for node in regions}) == 2 and
            len(record.get('selected_source_version_ids', [])) == 2)


def annotate(record):
    """Freeze score explanations alongside the gated Decision Record."""
    paths = {item['claim_id']: set(item['path']) for item in record.get('proof_obligations', [])
             if item['status'] == 'satisfied'}
    opposing = {item['source_region_id'] for item in record.get('opposing_evidence', [])}
    scores = []
    for claim in record.get('material_claims', []):
        for evidence in record.get('used_evidence', []):
            if evidence['source_region_id'] not in paths.get(claim['id'], set()):
                continue
            region_id = evidence['source_region_id']
            # This is an explicitly bounded ranking rubric, not a correctness probability.
            components = {
                'directness': {'points': 40, 'max_points': 40,
                               'reason': 'The exact cited region participates in this claim’s proof path.'},
                'extraction_quality': {'points': 15, 'max_points': 20,
                                       'reason': 'Readable source text was extracted; extraction accuracy was not independently checked.'},
                'authority': {'points': 0, 'max_points': 10,
                              'reason': 'Source authority has not been independently established.'},
                'temporal_relevance': {'points': 0, 'max_points': 10,
                                       'reason': 'The source date and applicability have not been independently established.'},
                'independent_corroboration': {'points': 0, 'max_points': 10,
                                              'reason': 'No independent corroboration was established for this region.'},
                'contradiction': {'points': 0 if region_id in opposing else 10, 'max_points': 10,
                                  'reason': ('Opposing selected evidence was found.' if region_id in opposing else
                                             'No opposing evidence was found in the selected sources.')},
            }
            scores.append({'claim_id': claim['id'], 'source_region_id': region_id,
                           'source_version_id': evidence['source_version_id'],
                           'version': ASSESSMENT_VERSION,
                           'value': sum(part['points'] for part in components.values()),
                           'scale': '0–100 support ranking points', 'components': components,
                           'meaning': 'Evidence Score is a support assessment for this claim and region, not a probability of decision correctness.'})
    record['evidence_scores'] = scores
    try:
        calibration = evaluated_record()
    except (OSError, ValueError, KeyError, TypeError):
        calibration = {'schema_version': 1, 'version': None, 'status': 'unavailable',
                       'held_out_case_count': 0}
    record['calibration_record'] = calibration
    problems = []
    if record.get('status') != 'answered':
        problems.append('The Decision is unresolved or blocked by missing evidence, a conflict, or an unsupported rule.')
    if any(item['status'] != 'satisfied' for item in record.get('proof_obligations', [])):
        problems.append('A material Proof Obligation failed.')
    if record.get('opposing_evidence'):
        problems.append('Selected Sources contain opposing or conflicting Evidence.')
    eligible = calibration['status'] == 'evaluated' and _matches_evaluated_scope(record)
    if eligible:
        record['confidence_score'] = {
            'status': 'evaluated', 'value': calibration['estimate'],
            'calibration_version': calibration['version'], 'scope': calibration['scope'],
            'basis': {'correct': calibration['eligible_approval_correct'],
                      'evaluated': calibration['eligible_approval_case_count'],
                      'method': calibration['method'],
                      'dataset_sha256': calibration['dataset_sha256']},
            'reason': (f"Narrow empirical reliability estimate from {calibration['eligible_approval_correct']}/"
                       f"{calibration['eligible_approval_case_count']} correct pre-labeled held-out synthetic approval cases. "
                       + calibration['limitation']),
        }
        return record
    problems.append('No relevant held-out evaluated calibration coverage is available for this Decision.')
    record['confidence_score'] = {
        'status': 'blocked' if record.get('status') != 'answered' else 'unevaluated',
        'value': None,
        'calibration_version': None,
        'scope': None,
        'reason': ' '.join(problems),
    }
    return record
