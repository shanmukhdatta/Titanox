"""Recorded answer gate and evidence roles for the bounded decision engines."""

import re


def evidence_ref(region):
    ref = {'source_region_id': region['id'], 'source_version_id': region['source_version_id'],
           'text': region['text']}
    if 'cell' in region:
        ref.update(sheet=region['sheet'], cell=region['cell'])
        ref['viewer_url'] = '/api/source-regions/' + region['id']
    elif 'paragraph' in region:
        ref['paragraph'] = region['paragraph']
        ref['viewer_url'] = '/api/source-regions/' + region['id']
    else:
        ref['page'] = region['page']
        ref['viewer_url'] = '/api/source-versions/' + region['source_version_id'] + '/file#page=' + str(region['page'])
    return ref


def record_policy_search(record, field, facts, *, additional=False):
    """Facts are the exact grounded values found by the policy parser."""
    refs = [evidence_ref(region) for region, _ in facts]
    search = {
        'query': f'All selected application values for {field}',
        'retrieved_region_ids': [ref['source_region_id'] for ref in refs],
    }
    if additional:
        record['counterevidence_search'].setdefault('additional_queries', []).append(search)
        record['considered_evidence'].extend(refs)
    else:
        record['counterevidence_search'] = search
        record['considered_evidence'] = refs
    values = {value for _, value in facts}
    status = 'unknown' if not facts else 'disputed' if len(values) > 1 else 'supported'
    prerequisite = {'field': field, 'status': status,
                    'source_region_ids': [ref['source_region_id'] for ref in refs]}
    if additional:
        record['prerequisites'].append(prerequisite)
        if status == 'disputed':
            record['opposing_evidence'].extend(refs)
    else:
        record['prerequisites'] = [prerequisite]
        record['opposing_evidence'] = refs if status == 'disputed' else []
    if status == 'disputed':
        graph = record['graph']
        conflict_id = 'conflict:' + record['id'] + ':' + field.replace(' ', '_')
        graph['nodes'].append({'id': conflict_id, 'type': 'conflict', 'field': field, 'status': 'disputed'})
        graph['edges'].extend({'from': ref['source_region_id'], 'to': conflict_id, 'type': 'opposes'}
                              for ref in refs)


def record_factual_search(record, question, matches):
    """Conservatively detect differing numbers in otherwise identical passages."""
    refs = [evidence_ref(region) for region in matches]
    record['counterevidence_search'] = {'query': question,
                                        'retrieved_region_ids': [ref['source_region_id'] for ref in refs]}
    record['considered_evidence'] = refs
    record['opposing_evidence'] = []
    if not matches:
        record['prerequisites'] = [{'field': question, 'status': 'unknown', 'source_region_ids': []}]
        return False
    def stem(region):
        return re.sub(r'\b\d+(?:\.\d+)?\b', '#', region['text'].lower())
    def numbers(region):
        return tuple(re.findall(r'\b\d+(?:\.\d+)?\b', region['text']))
    leader = matches[0]
    conflicts = [region for region in matches if stem(region) == stem(leader)
                 and numbers(region) != numbers(leader) and numbers(region) and numbers(leader)]
    if conflicts:
        involved = [leader, *conflicts]
        record['opposing_evidence'] = [evidence_ref(region) for region in involved]
        record['prerequisites'] = [{'field': question, 'status': 'disputed',
                                    'source_region_ids': [region['id'] for region in involved]}]
        conflict_id = 'conflict:' + record['id']
        record['graph']['nodes'].append({'id': conflict_id, 'type': 'conflict', 'status': 'disputed'})
        record['graph']['edges'].extend({'from': region['id'], 'to': conflict_id, 'type': 'opposes'}
                                        for region in involved)
        return True
    record['prerequisites'] = [{'field': question, 'status': 'supported',
                                'source_region_ids': [leader['id']]}]
    return False


def gate(record):
    """Only release answered records whose every material claim has an actual proof path."""
    claims = record.get('material_claims', [])
    nodes = {node['id'] for node in record['graph']['nodes']}
    edges = record['graph']['edges']
    used = {item['source_region_id'] for item in record.get('used_evidence', [])}
    checks = {item['id']: item for item in record.get('rule_checks', []) if 'id' in item}
    obligations = []
    for claim in claims:
        proof_check = claim.get('proof_check_id')
        region = claim.get('source_region_id')
        if proof_check and checks.get(proof_check, {}).get('kind') == 'priority':
            priority = checks[proof_check]
            base = next((item for item in checks.values() if item.get('kind') == 'base'), None)
            exception = next((item for item in checks.values() if item.get('kind') == 'exception'), None)
            required = [base, exception, priority]
            passed = bool(all(required) and base.get('status') == 'satisfied'
                          and exception.get('status') == 'satisfied'
                          and priority.get('status') == 'satisfied'
                          and priority.get('winner_rule_id') == exception.get('rule_id')
                          and priority.get('loser_rule_id') == base.get('rule_id')
                          and all(item.get('rule_region_id') in used and
                                  item.get('application_region_id') in used for item in (base, exception))
                          and priority.get('priority_region_id') in used
                          and {'from': base['id'], 'to': priority['id'], 'type': 'compared_with'} in edges
                          and {'from': exception['id'], 'to': priority['id'], 'type': 'applies'} in edges
                          and {'from': proof_check, 'to': claim['id'], 'type': 'proves'} in edges)
            path = ([base['rule_region_id'], base['application_region_id'], base['id'],
                     exception['rule_region_id'], exception['application_region_id'],
                     exception['id'], priority['id'], claim['id']] if passed else [])
        elif proof_check:
            check = checks.get(proof_check)
            rule = check.get('rule_region_id') if check else None
            fact = check.get('application_region_id') if check else None
            passed = bool(check and check.get('status') in ('satisfied', 'violated')
                          and rule in used and fact in used and
                          {'from': proof_check, 'to': claim['id'], 'type': 'proves'} in edges)
            path = [rule, fact, proof_check, claim['id']] if passed else []
        else:
            passed = bool(region in used and region in nodes and
                          {'from': region, 'to': claim['id'], 'type': 'supports'} in edges)
            path = [region, claim['id']] if passed else []
        obligations.append({'claim_id': claim['id'], 'status': 'satisfied' if passed else 'unresolved',
                            'path': path})
    record['proof_obligations'] = obligations
    if record.get('status') == 'answered' and (not claims or not all(o['status'] == 'satisfied' for o in obligations)):
        record.update(status='indeterminate', outcome=None,
                      answer='The proposed answer lacks a complete source-backed proof path. Review the selected evidence.')
    return record
