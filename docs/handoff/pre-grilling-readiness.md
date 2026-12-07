# Titanox — pre-grilling handoff for a fresh implementation

Date: 2026-12-08. The main branch is a **documentation and architectural planning baseline**, deliberately without application code. The older TrustChain AI prototype and its tickets/tests are safely retained at [archive/trustchain-prototype-before-rebuild](https://github.com/shanmukhdatta/Titanox/tree/archive/trustchain-prototype-before-rebuild). See [fresh-start manifest](../fresh-start.md).

## Current documented status

- **19/19** user-selected DG methodology designs are recorded in `TITANOX_DESIGN.md` and the six linked phase/integration documents.
- **0/18** canonical OBJ architecture approvals are recorded in `PROGRESS.md`. These are separate ledgers.
- Existing ten product ADRs remain under `docs/adr/`; `decisions/` is reserved for independently reviewed objective approvals.
- The local Markdown tracker is configured in `docs/agents/issue-tracker.md`, but no old implementation tickets remain active in `main`. A new `.scratch/` should be created **only** when the relevant scope is ready.
- The custom architecture approval skill and `scripts/check_planning.py` remain. Product tests do not exist in the new baseline.

## Reading order for the next agent

| Intent | Read |
| --- | --- |
| Authority and scope | `AGENTS.md`, `IDEA.md`, `OBJECTIVES.md`, `CONSTRAINTS.md`, `PROBLEM_STATEMENT.md` |
| Methodology and integration | `TITANOX_DESIGN.md`, relevant `docs/design/` chapters |
| Terminology and carried-forward decisions | `GLOSSARY.md`, `docs/adr/`, `docs/agents/domain.md` |
| Architecture status and review requirements | `ARCHITECTURE.md`, `PLAN.md`, `PROGRESS.md`, `PLANNING_PROFILE.md`, `references/README.md` |
| Workflow convention | `docs/agents/upstream-workflow.md`, `docs/agents/issue-tracker.md` |
| Historical comparison only when needed | `docs/fresh-start.md` → archive branch |

## Gates still unresolved

1. Cross-map 19 DG designs to 18 canonical objectives and record independent, current-version research/reviews for applicable gates (source/license, shared contracts, security/privacy, coherence, resource fit, acceptance tests and audit integrity).
2. Validate target hardware and availability, local/cloud provider policy, model/assets size, global inference budgets, uploads/parsers, latency, storage, and costs.
3. Define labelled two-domain/six-format evaluation, source-grouped splits, calibration and risk bounds, human-review categories and user-authorized activation/deployment limits.
4. Align what a source-relative verification can establish versus real-world truth; prevent fabricated confidence, forgotten exceptions, stale proof reuse and unsafe corrections.

## What to do first

**Confirm Matt Pocock skills are actually available in the coding environment.** The repo points to their conventions but does not install them automatically. Then start a focused `/grill-with-docs` session:

> Design the first end-to-end verified decision flow from a clean codebase: workspace and selected immutable source versions → candidate claim and evidence retrieval → grounding/opposing-evidence search → symbolic rule verification → bounded self-audit → release disposition → persisted technical audit and source navigation. Keep DG and OBJ IDs distinct, identify the smallest credible vertical slice, research technical uncertainties independently, and ask me only about material choices. Update glossary and ADRs only when justified. Do not implement or generate tickets before independent Titanox approvals and my authorization.

If cross-module unknowns cannot fit one session, use `/wayfinder` for a scoped map, then proceed to `/to-spec` after the relevant architecture gates and approval.

## Verification note

The documentation cleanup and archive are repository operations; they do **not** constitute independent engineering review or tests. Verify the retained planning validator and its unit tests locally. No installed skills, new model access or app runtime readiness was verified through this handoff.
