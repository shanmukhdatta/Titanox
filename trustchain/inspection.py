"""Public inspection and exports derived only from a saved Decision Record."""

SCHEMA_VERSION = 1


def _region_ref(node):
    location = ({'sheet': node['sheet'], 'cell': node['cell']}
                if 'sheet' in node and 'cell' in node else
                {'image_width': node['image_width'], 'image_height': node['image_height'],
                 'interpretation_status': node['interpretation_status']} if 'image_width' in node else
                {'paragraph': node['paragraph']} if 'paragraph' in node else
                {'page': node['page']} if 'page' in node else {})
    return {
        'source_region_id': node['id'],
        'source_version_id': node['source_version_id'],
        'text': node['text'],
        **location,
        'region_url': '/api/source-regions/' + node['id'],
    }


def inspect(record):
    graph = record.get('graph') or {'nodes': [], 'edges': []}
    nodes = {node['id']: node for node in graph['nodes']}
    evidence = {
        'available': [_region_ref(node) for node in graph['nodes'] if node['type'] == 'source_region'],
        'retrieved': record.get('considered_evidence', []),
        'used': record.get('used_evidence', []),
        'opposing': record.get('opposing_evidence', []),
        'excluded': record.get('excluded_evidence', []),
    }
    focused = {record['id']}
    focused.update(node['id'] for node in graph['nodes']
                   if node['type'] == 'source_region' and node.get('interpretation_status') == 'failed')
    for claim in record.get('material_claims', []):
        focused.add(claim['id'])
    for check in record.get('rule_checks', []):
        if 'id' in check:
            focused.add(check['id'])
    for obligation in record.get('proof_obligations', []):
        focused.update(obligation.get('path', []))
    for role in ('used', 'opposing'):
        focused.update(ref['source_region_id'] for ref in evidence[role])
    opposing_ids = {ref['source_region_id'] for ref in evidence['opposing']}
    for edge in graph['edges']:
        if edge['type'] == 'opposes' and edge['from'] in opposing_ids:
            focused.add(edge['to'])
    # Follow recorded proof and conflict links, but do not pull every selected
    # region into the focused view through a source-version "contains" edge.
    for _ in range(len(graph['nodes'])):
        earlier = len(focused)
        for edge in graph['edges']:
            if edge['type'] != 'contains' and edge['to'] in focused:
                focused.add(edge['from'])
        if len(focused) == earlier:
            break
    focused_graph = {
        'nodes': [node for node in graph['nodes'] if node['id'] in focused],
        'edges': [edge for edge in graph['edges'] if edge['type'] != 'contains'
                  and edge['from'] in focused and edge['to'] in focused],
    }
    return {
        'decision_id': record['id'], 'session_id': record.get('session_id'),
        'status': record.get('status'), 'answer': record.get('answer'),
        'model_version': record.get('model_version'),
        'model_attempt': record.get('model_attempt'),
        'outcome': record.get('outcome'),
        'selected_source_version_ids': record.get('selected_source_version_ids', []),
        'material_claims': record.get('material_claims', []),
        'rule_checks': record.get('rule_checks', []),
        'prerequisites': record.get('prerequisites', []),
        'proof_obligations': record.get('proof_obligations', []),
        'counterevidence_search': record.get('counterevidence_search'),
        'extraction_failures': record.get('extraction_failures', []),
        'evidence_gaps': record.get('evidence_gaps', []),
        'evidence': evidence, 'focused_graph': focused_graph,
    }


def audit(record):
    return {'schema_version': SCHEMA_VERSION, 'decision_record': record,
            'inspection': inspect(record)}


def report(record):
    view = inspect(record)
    lines = [f"TrustChain AI Decision Report (schema version {SCHEMA_VERSION})",
             f"Decision: {view['decision_id']}", f"Status: {view['status']}",
             f"Answer: {view['answer'] or ''}",
             f"Selected source versions: {', '.join(view['selected_source_version_ids']) or 'none'}"]
    if view['outcome'] is not None:
        lines.append(f"Outcome: {view['outcome']}")
    if view['model_attempt']:
        lines.append(f"Model candidate: {view['model_attempt']['model']} ({view['model_attempt']['status']})")
    for failure in view['extraction_failures']:
        lines.append(f"Extraction failed for source version {failure['source_version_id']}: {failure['reason']}")
    for gap in view['evidence_gaps']:
        lines.append(f"Historical evidence gap: Source version {gap['source_version_id']} was deleted; its evidence can no longer be inspected.")
    lines.append('\nMaterial claims:')
    lines.extend(f"  {claim.get('text', claim['id'])} — {claim.get('status', 'status not recorded')}"
                 for claim in view['material_claims'])
    if not view['material_claims']:
        lines.append('  none recorded')
    lines.append('\nRule checks:')
    lines.extend(f"  {check.get('kind') or check.get('field') or check.get('id', 'rule')}: "
                 f"{check.get('status', 'status not recorded')}. {check.get('reason', '')}".rstrip()
                 for check in view['rule_checks'])
    if not view['rule_checks']:
        lines.append('  none recorded')
    lines.append('\nPrerequisites:')
    lines.extend(f"  {item.get('field', 'prerequisite')}: {item.get('status', 'status not recorded')}"
                 for item in view['prerequisites'])
    if not view['prerequisites']:
        lines.append('  none recorded')
    lines.append('\nProof obligations:')
    lines.extend(f"  Claim {item['claim_id']}: {item['status']}; recorded path: "
                 f"{' → '.join(item.get('path', [])) or 'none'}"
                 for item in view['proof_obligations'])
    if not view['proof_obligations']:
        lines.append('  none recorded')
    lines.append('\nCounterevidence search:')
    search = view['counterevidence_search']
    lines.append(f"  {search.get('query', 'query not recorded')}; retrieved regions: "
                 f"{', '.join(search.get('retrieved_region_ids', [])) or 'none'}" if search else '  none recorded')
    if search:
        for additional in search.get('additional_queries', []):
            lines.append(f"  Additional: {additional.get('query', 'query not recorded')}; retrieved regions: "
                         f"{', '.join(additional.get('retrieved_region_ids', [])) or 'none'}")
    for role, refs in view['evidence'].items():
        lines.append('\n' + role.capitalize() + ' evidence:')
        for ref in refs:
            place = (f"{ref['sheet']}!{ref['cell']}" if 'sheet' in ref and 'cell' in ref else
                     f"paragraph {ref['paragraph']}" if 'paragraph' in ref else
                     f"page {ref['page']}" if 'page' in ref else 'location not recorded')
            lines.append(f"  {ref.get('text', 'text not recorded')} ({place}; "
                         f"source version {ref.get('source_version_id', 'not recorded')}; "
                         f"region {ref.get('source_region_id', 'not recorded')})")
            if ref.get('reason'):
                lines.append(f"    Reason: {ref['reason']}")
        if not refs:
            lines.append('  none recorded')
    lines.append('\nFocused Evidence Graph:')
    lines.extend(f"  {edge['from']} → {edge['type']} → {edge['to']}"
                 for edge in view['focused_graph']['edges'])
    if not view['focused_graph']['edges']:
        lines.append('  no links recorded')
    return '\n'.join(lines) + '\n'
