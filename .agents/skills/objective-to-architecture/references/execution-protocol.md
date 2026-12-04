# Execution protocol

## Preflight

Record the evidence needed to run this workflow in `research/PREFLIGHT.md` using [preflight template](../templates/preflight.md).

- Read AGENTS.md, IDEA.md, PROBLEM_STATEMENT.md, OBJECTIVES.md, CONSTRAINTS.md, PLANNING_PROFILE.md, references/README.md, ledger, plan, architecture, glossary and existing decisions. Verify original materials when available; record exact versions and missing evidence. Do not import another project's runtime restrictions.
- Establish evaluation protocol, observable inputs, trust boundaries, runtime budgets and threat skeleton before individual design. The unmodified evaluator governs; summaries are pointers, not authority. Record conflicting or missing evidence.
- Confirm actual web and native subagent availability. If web is absent, use verifiable local sources and block claims needing unavailable research. If independent dispatch is unavailable, label sequential research as such; no independent design approval. Do not run downloaded code.
- Reconcile incomplete transactions; validate existing ledger. Refresh changed facts on resume. Source-dependent objectives remain blocked until required evidence exists; genuinely independent work may continue.

## Frontier

A **frontier** is the set of objectives whose hard design prerequisites are satisfied. Registry related-objective links are discovery hints, not hard edges.

1. Read the next objective and derive hard dependencies from verified requirements and interfaces. Record exact accepted revision dependencies, preflight facts, soft links and impacted objectives in its brief.
2. Prefer ascending objective ID among eligible objectives. Establish common boundary/interface facts in preflight even if the corresponding objectives have later IDs. Resolve mutual design dependencies through a shared, reviewed interface or independently verified preflight fact; never approve a circular dependency.
3. A blocked dependency permits draft research, not approval that requires that missing dependency. Recompute the frontier after every checkpoint. Do not re-run unchanged blocked/rejected work. At exhaustion, record actual blocking reasons for remaining ineligible items; if stopping for session budget, leave unprocessed items pending.

## Authority

Discover facts from sources. Decide routine reversible engineering choices within the delegated scope. Reserve for the user changes to explicit prior choices, scope, security invariants, required constraints, material license/cost risk and final implementation permission. For a reserved decision write a brief: evidence, options, recommendation, consequences, dependent objectives. Continue independent work; present unresolved decisions together. Never silently weaken a user-selected design or the official contract.

## Roles and attempt budget

The orchestrator selects, compares, synthesizes, verifies citations and publishes. Researcher, architect and independent reviewer roles receive focused pointer-based briefs and fresh contexts; the reviewer must not be an author. Only assigned attempt reports may be written by subagents. No recursive dispatch or concurrent canonical edits. Record actual dispatch references and wait for each required report. A timed-out/failed dispatch is not evidence; retry once if budget permits, otherwise block the affected gate.

Reserve a unique monotonically increasing attempt before research, using the ledger counter and `attempt-NNN` directory. Resume the same interrupted attempt without incrementing. A substantive revised proposal uses a new attempt. One proposal plus two revisions per cycle; a new cycle requires changed evidence or a user decision and a recorded reason. One global repair pass after final review. End a session at a valid checkpoint if tool/context/time/permission limits are reached; do not imply unattended background execution.

## Checkpoint and recovery

Before publication inspect working-tree state and preserve unrelated edits. Stage only intended files. In local `.planning/`, journal prior hashes/backups of touched files, target hashes, attempt, gate and target ledger row. Validate the candidate, replace files on the same filesystem, update `PROGRESS.md` last, then run `python3 scripts/check_planning.py` if supplied. Mark transaction complete only after validation. On error restore only touched files if unchanged since transaction; otherwise stop and report concurrent edits.

On resume, reconcile unfinished journals before dispatch: finish only if target contents match and validate; otherwise recover the last valid checkpoint or report conflict. Do not use destructive resets or erase unrelated user changes. Git commit/push requires authorization.

Accepted revision evidence is immutable. A changed required dependency, shared interface, contract or source reopens affected approved objectives (including transitive dependents) as NEEDS_REVIEW. Preserve old reports and superseded decisions, remove stale active headings/approval links under documentation schema. Recompute frontier and final gate. The validator establishes structure, not source truth or real independence.

## Overall states

- NOT_STARTED — no objective attempt begun.
- IN_PROGRESS — running or recoverable work.
- DESIGN_INCOMPLETE — pending/review work remains, budget ended or repair is outstanding.
- DESIGN_COMPLETE_WITH_BLOCKERS — all objectives approved or explicitly blocked and at least one blocked.
- DESIGN_READY_FOR_USER_REVIEW — all required objectives APPROVED, no required blocker, validator passes and independent final review matches current revisions.

READY is design-only. Separate user approval of consolidated design and test seams is mandatory before ticket generation or application code.
