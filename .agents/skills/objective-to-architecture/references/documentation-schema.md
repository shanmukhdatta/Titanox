# Documentation schema

One evidence trail per objective. Use stable IDs and immutable accepted revisions; store only minimized evidence and source pointers, not secret values or copied sensitive payloads.

## Outputs

For attempt `research/OBJ-XX/attempt-NNN/` (NNN is the reserved ledger attempt):

| Output | Template / authority |
|---|---|
| `requirements.md` | [requirements](../templates/requirements.md) |
| `research-01.md` through `research-03.md` as needed | [research report](../templates/research-report.md) |
| `synthesis.md` | [synthesis](../templates/synthesis.md) |
| `architecture-delta.md` | [architecture delta](../templates/architecture-delta.md) |
| `review.md` | [review](../templates/review.md) |
| `gate.json` | Approval manifest below; approved attempts only |

Global preflight: `research/PREFLIGHT.md`, [preflight template](../templates/preflight.md). Retain rejected attempts and blockers with reason, owner, next action. No placeholder PASS reports.

## Publish an approved revision

- `decisions/ADR-OBJ-XX-rN.md`: use [ADR template](../templates/adr.md). Short decision record for routine choices; elaborate only for costly, surprising tradeoffs. Preserve superseded revisions and original seeds.
- `PLAN.md`: exactly one active `## OBJ-XX — ...` heading for each approved objective. Follow [plan section template](../templates/plan-section.md); link reports rather than duplicate.
- `ARCHITECTURE.md`: exactly one active `## OBJ-XX — ...` heading per approved objective with accepted delta or reference, versioned shared interfaces and lifecycle. Update affected interfaces and consumers coherently.
- `GLOSSARY.md`: update resolved domain terms only, not implementation details.
- `PROGRESS.md`: exactly one ledger row per objective, columns `ID | Status | Attempts | Revision | ADR | Gate | Reason / next action`. Cumulative attempts reserved once per substantive attempt. Revision is current approved positive integer or `—`; ADR/Gate are plain repo-relative paths, not Markdown links. BLOCKED reason format: `reason; owner: ...; next: ...`. On reopening, move active headings to historical references (not exact active heading syntax), clear active approval links and preserve evidence. Mark blocker severity Resolved or Not applicable only with evidence; informational items may remain.

Publish via execution protocol recovery rules; ledger last. Candidate reports remain outside accepted design.

## Approval manifest

`gate.json` indexes actual checked evidence: `objective` (ID), `revision` and `attempt` (positive integers), `verdict: PASS`, `independent_reviewer` (actual role/run reference), `gates` (all eight exact keys in verification protocol, applying PLANNING_PROFILE.md semantics, each PASS), `files` (repo-relative path → lowercase SHA-256 of exact reviewed bytes for requirements, every required research report, synthesis, delta, review and current ADR), `dependencies` (hard objective IDs → accepted integer revisions), `preflight_facts` (nonempty exact anchors). Do not create the manifest before real independent PASS. Hash reviewed bytes, never change evidence after review. Validator checks structure; orchestrator verifies semantic truth and independence.

## Final evidence

Write `research/FINAL_REVIEW.md` using [final review](../templates/final-review.md). On READY only, write `research/final-gate.json`: `verdict: PASS`, `independent_reviewer`, `revisions` (all objective IDs → approved revision), `files` (repo-relative SHA-256 map for PLAN.md, ARCHITECTURE.md, OBJECTIVES.md, PROBLEM_STATEMENT.md, GLOSSARY.md if present, IDEA.md, CONSTRAINTS.md, AGENTS.md, PLANNING_PROFILE.md, references/README.md, research/PREFLIGHT.md and research/FINAL_REVIEW.md). Any change to reviewed bytes or revisions invalidates READY.

Run `python3 scripts/check_planning.py` if supplied. A structural PASS does not prove semantic correctness, subagent independence or application behavior. User approval is separate.
