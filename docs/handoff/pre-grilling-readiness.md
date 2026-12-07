# Titanox — pre-grilling engineering handoff

Date: 2026-12-08  
Base reviewed: `main` at `48cef6efcee3b0f31a58bef9ecf6911c6b97cd5c`  
Purpose: **prepare the repository for focused Matt Pocock `/grill-with-docs`**, not authorize implementation.

## Confirmed at source

- The current working design records **19/19 discussion methodologies (DG-01–19)** across five phases; the independent canonical objective ledger remains **0/18 APPROVED**, which is a different metric.
- `trustchain/`, its existing test suite, and 17 legacy implementation tickets remain. Recorded checklist completion is not re-executed testing; general visual interpretation, broad natural-language policy coverage, and broader learning are incomplete/unverified.
- Matt's setup convention is already represented by `AGENTS.md`, `docs/agents/`, root `GLOSSARY.md`, `docs/adr/`, and local Markdown tracker `.scratch/`. Do not fabricate a second `CLAUDE.md`, another glossary map, or a duplicate tracker.
- Existing ten carried-forward product ADRs (`docs/adr/`) and formal objective decisions (`decisions/`) are distinct. The current design is not an independently accepted ADR series.

## Navigation for the next agent

| What to read | Where |
| --- | --- |
| Operating instructions, authority and stop conditions | `AGENTS.md` |
| Product scope and hard requirements | `IDEA.md`, `OBJECTIVES.md`, `PROBLEM_STATEMENT.md`, `CONSTRAINTS.md` |
| Methodology overview and DG/OBJ navigation | `TITANOX_DESIGN.md` |
| Exact methodological reasoning/details | `docs/design/01-*` through `06-*` |
| Current code capability and known limits | `README.md`, `docs/prototype-status.md`, `trustchain/`, `tests/` |
| Vocabulary and existing decisions | `GLOSSARY.md`, `docs/adr/`, `docs/agents/domain.md` |
| Approval checks and research evidence | `PLANNING_PROFILE.md`, `PROGRESS.md`, `PLAN.md`, `ARCHITECTURE.md`, `research/`, `decisions/` |
| Legacy ticket interpretation | `docs/agents/issue-tracker.md`, `docs/agents/legacy-ticket-inventory.md` |
| Matt Pocock skill version and flow | `docs/agents/upstream-workflow.md` |

## Remaining material gates

- Independent research/architecture review of every canonical objective, actual source/version/license verification, full DG-to-OBJ requirement coverage and shared contract reconciliation.
- Baseline tests on a compatible runtime, existing-code coverage inventory, exact cross-module schema/ID semantics, source/version deletion and audit integrity.
- Resource feasibility and numeric budgets (local model hardware/RAM, provider quotas, cost, runtime, latency, storage, cancellation, retries); network/privacy and consent policy.
- Evaluation packs for two unrelated unseen domains and all six formats; held-out label provenance; prespecified calibration applicability, risk/coverage and critical-failure thresholds.
- User decisions on material risk tolerance, human-review categories, external-provider authorization, retention, activation permission, deployment goals, and implementation-scope approval.

## Definition of handoff-ready for grilling

An agent can find the latest design without mistaking it for reviewed architecture; understand the current prototype; locate all source-of-truth and approval constraints; and understand the legacy ticket status independently of triage labels. This does **not** mean fully implementation-ready.

## First focused task

In the working repository, verify Matt's skills are actually installed; then begin `/grill-with-docs`:

> Reconcile the **first end-to-end decision** with current code and the working design: frozen source/version snapshot → candidate claim → validated evidence and opposing evidence → symbolic check → self-audit → release disposition → persisted decision and inspection. Ask only for material trade-offs; research factual uncertainties. Record new agreed vocabulary/ADRs only when justified. Do not start new app implementation or create implementation tickets until Titanox's independent gates and explicit user approval pass.

If that scope reveals multiple large unresolved dependency branches, use `/wayfinder` as a scoped decision map before `/to-spec`.

## Verification status

Source-level organization and link checks are separate from runtime tests. No independent subagent dispatch, fresh product-test execution, actual model fitting, full architecture approval, or cloud-provider live call is claimed by this handoff. The final GitHub PR should record any actual structural validation or unexecuted checks without invention.
