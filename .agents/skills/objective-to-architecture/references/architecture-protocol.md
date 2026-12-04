# Architecture integration

Dispatch a fresh architect with the requirements brief, synthesis, current plan and architecture, glossary, official contract and relevant decisions. The architect proposes an incremental [architecture delta](../templates/architecture-delta.md); the orchestrator alone publishes approved changes.

## Design the interface

- Reuse existing capabilities. Justify each new module, model, dependency or service by a meaningful tradeoff.
- Define owner, consumers, version, input/output schema, trusted source and unknown state, errors, ordering, side effects and lifecycle. Keep shared evidence records with provenance and reason IDs; avoid redundant trust scores.
- Specify actual observable pre-call and post-call behavior, policy precedence and release restrictions. AI provides evidence, never authority. Hard denies cannot be overturned by a model, trust score or approval.
- Preserve verified project contracts from PLANNING_PROFILE.md and source anchors. Separate runtime, evaluation, optional integrations and planning workflow. Do not assume hidden model reasoning.
- Allocate compute, memory, startup, latency, cost, ingestion and correction budgets for verified deployment. Unknown mandatory limits block resource-fit approval. Define cancellation, retries, idempotency and durable snapshots.
- Address race/replay, run and tenant isolation, stale policy/atomic reload, new agent onboarding, bounded state, secret minimization, audit causality and per-tool failure behavior.

## Test the seam

Define behavior at the highest observable boundary: project request/result, evidence path, rule check, release and audit record. Include positive, negative and fault scenarios with independently derived expected outcomes; specify internal tests only where the public seam cannot establish the required invariant. Check all applicable outcome and failure classes.

## Return the delta

Record component/interface changes, accepted dependency revisions, compatibility constraints, resource budget, proposed public test seams, acceptance scenarios and prior decisions that must be reopened. Preserve previous reviewed designs unless the reviewer identifies an evidence-backed conflict; use the authority rule for user-selected decisions.

**Done:** a single coherent delta exists with explicit contracts, failure paths, tests and invalidation impact. No change to canonical files by the architect.
