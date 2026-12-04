/* Inspection renders only relationships and evidence recorded for this decision. */
async function showInspection(decisionId) {
  const response = await fetch(`/api/decisions/${decisionId}/inspection`);
  const view = await response.json();
  if (!response.ok) throw new Error(view.error || 'Inspection failed');
  const byId = id => document.getElementById(id);
  const section = byId('decision-inspection');
  section.hidden = false;
  byId('inspection-answer').textContent = `${view.status}: ${view.answer || ''}`;
  byId('inspection-gaps').replaceChildren();
  for (const gap of view.evidence_gaps || []) {
    const item = document.createElement('p');
    item.textContent = `Historical evidence gap: Source version ${gap.source_version_id} was deleted. Its evidence can no longer be inspected.`;
    byId('inspection-gaps').append(item);
  }
  byId('inspection-checks').textContent = view.rule_checks.length
    ? `Recorded checks: ${view.rule_checks.map(check => `${check.kind || check.field || 'rule'}: ${check.status}`).join('; ')}`
    : view.extraction_failures?.length
      ? view.extraction_failures.map(item => `Extraction failed for ${item.source_version_id}: ${item.reason}`).join(' ')
      : 'No rule checks recorded.';
  byId('download-report').href = `/api/decisions/${decisionId}/report.txt`;
  byId('download-report').download = `decision-${decisionId}.txt`;
  byId('download-audit').href = `/api/decisions/${decisionId}/audit.json`;
  byId('download-audit').download = `decision-${decisionId}.json`;
  byId('source-region-viewer').removeAttribute('src');

  const graph = byId('inspection-graph');
  graph.replaceChildren();
  const pathByClaim = new Map(view.proof_obligations.map(item => [item.claim_id, new Set(item.path)]));
  const nodeButtons = new Map();
  const select = ids => {
    for (const [id, button] of nodeButtons) button.classList.toggle('active', ids.has(id));
  };
  for (const node of view.focused_graph.nodes) {
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'graph-node';
    const location = node.image_width ? `whole image ${node.image_width} × ${node.image_height}` : node.cell ? `${node.sheet}!${node.cell}` : node.paragraph ? `paragraph ${node.paragraph}` : node.page ? `page ${node.page}` : '';
    button.textContent = `${node.type.replaceAll('_', ' ')}${location ? ` ${location}` : ''}: ${node.interpretation_status === 'failed' ? 'visual interpretation failed' : node.text || node.field || node.status || node.id}`;
    if (node.type === 'source_region') {
      button.addEventListener('click', () => {
        select(new Set([node.id]));
        byId('source-region-viewer').src = `/api/source-regions/${node.id}`;
      });
    } else if (node.type === 'material_claim') {
      button.addEventListener('click', () => select(pathByClaim.get(node.id) || new Set([node.id])));
    }
    nodeButtons.set(node.id, button);
    graph.append(button);
  }
  for (const edge of view.focused_graph.edges) {
    const line = document.createElement('div');
    line.className = 'graph-edge';
    line.textContent = `${edge.from} → ${edge.type} → ${edge.to}`;
    graph.append(line);
  }
  if (view.proof_obligations.length) select(pathByClaim.get(view.proof_obligations[0].claim_id));

  const roles = byId('inspection-roles');
  roles.replaceChildren();
  for (const [role, refs] of Object.entries(view.evidence)) {
    const details = document.createElement('details');
    details.open = role === 'used' || role === 'opposing';
    const summary = document.createElement('summary');
    summary.textContent = `${role[0].toUpperCase() + role.slice(1)} evidence (${refs.length})`;
    details.append(summary);
    if (!refs.length) {
      const empty = document.createElement('p');
      empty.textContent = 'None recorded.';
      details.append(empty);
    }
    for (const ref of refs) {
      const item = document.createElement('p');
      if (!ref.source_region_id) {
        item.textContent = ref.reason || 'No source region recorded.';
        details.append(item);
        continue;
      }
      const link = document.createElement('a');
      link.href = `/api/source-regions/${ref.source_region_id}`;
      const location = ref.image_width ? `whole image ${ref.image_width} × ${ref.image_height}` : ref.cell ? `${ref.sheet}!${ref.cell}` : ref.paragraph ? `paragraph ${ref.paragraph}` : ref.page ? `page ${ref.page}` : 'location not recorded';
      link.textContent = `${location}: ${ref.text || ref.reason || ref.source_region_id}`;
      link.addEventListener('click', event => {
        event.preventDefault();
        select(new Set([ref.source_region_id]));
        byId('source-region-viewer').src = link.href;
      });
      item.append(link);
      if (ref.reason) item.append(document.createTextNode(` — ${ref.reason}`));
      details.append(item);
    }
    roles.append(details);
  }
  section.scrollIntoView({ behavior: 'smooth', block: 'start' });
}
