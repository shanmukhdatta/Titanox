# Titanox — fresh implementation reset

Date: 2026-12-08. User direction: merge the documentation preparation into `main`, remove stale/legacy implementation material from active development, and build the next Titanox application from a clean foundation after the planning workflow.

## Safe historical recovery

The complete repository **after** the methodology-preparation merge and **before** cleanup is preserved here:

- [Archive branch: archive/trustchain-prototype-before-rebuild](https://github.com/shanmukhdatta/Titanox/tree/archive/trustchain-prototype-before-rebuild)
- Immutable archive base commit: [`8b742ae27980576b4b6302df2cfac573cfbcb49e`](https://github.com/shanmukhdatta/Titanox/commit/8b742ae27980576b4b6302df2cfac573cfbcb49e)
- Earlier Titanox design merge: [`48cef6efcee3b0f31a58bef9ecf6911c6b97cd5c`](https://github.com/shanmukhdatta/Titanox/commit/48cef6efcee3b0f31a58bef9ecf6911c6b97cd5c)

The reset removes **69 tracked files** from active `main` by a new commit; Git history and the archive branch retain them. This is a deliberate working-tree cleanup, **not** a claim that the removed work was valueless.

| Archived category | Paths removed from active `main` | Why |
| --- | --- | --- |
| Older runnable TrustChain AI prototype | `trustchain/`, `requirements.txt`, `.env.example` | User requested fresh app implementation; the bounded old implementation should not be mistaken for the new codebase |
| Old prototype-only tests/calibration | `tests/`, the calibration asset within `trustchain/` | No active app implementation for these tests; retrieve as reference from archive if useful |
| Old prototype specs and 17 tickets | `.scratch/trustchain-ai/`, `.scratch/reasoning-engine/` | Do not automatically treat legacy feature tickets as the next implementation backlog |
| Prototype-specific demos and plan | `docs/multidomain-acceptance.md`, `docs/prototype-status.md`, `docs/superpowers/plans/` | Historical evidence and implementation plans belong to the archive |
| Superseded preparation reports/prompts | `READINESS.md`, `SKILL_AUDIT.md`, `START_PLANNING.md` | Reports concern prior snapshots and would mislead new agents if left as active instructions |

## What stays authoritative in active `main`

- Product: `IDEA.md`, `OBJECTIVES.md`, `PROBLEM_STATEMENT.md`, `CONSTRAINTS.md`.
- Complete user-selected methodology: `TITANOX_DESIGN.md`, `docs/design/01-*` through `06-*`.
- Vocabulary and instructions: `AGENTS.md`, `GLOSSARY.md`, `docs/agents/`.
- Ten original product ADRs: `docs/adr/`.
- Independent review/approval workflow: `PLANNING_PROFILE.md`, `.agents/skills/objective-to-architecture/`, `scripts/check_planning.py`, `scripts/test_check_planning.py`, `PROGRESS.md`, `PLAN.md`, `ARCHITECTURE.md`, `research/`, `decisions/`.
- Reference provenance and next handoff: `references/`, `docs/handoff/`, this file.

## Active development state

- **19/19 DG discussions documented**. Not formally approved architecture.
- **0/18 canonical OBJ approvals** in the ledger. No forged passes or independent reviews.
- **No current application implementation or app tests.** The next build will introduce them via a new approved specification.
- `.scratch/` is intentionally absent until `/wayfinder` or `/to-tickets` creates fresh files. The existing `docs/agents/issue-tracker.md` still configures that location.
- No use of paid providers, live model calls, hosting or deployment is authorized by this cleanup.

## First next step

Verify installed Matt Pocock skills and begin [the focused `/grill-with-docs` handoff](handoff/pre-grilling-readiness.md), resolving the initial end-to-end case workflow and formal design gates before creating tickets or implementation code. Historical code may be consulted as a *reference* from the archive; do not restore it automatically.

**Reproducibility:** the 69-file removal is verifiable from the cleanup PR/commit. It does not establish that any implementation has been built or evaluated. The remaining planning script checks are the only active repository tests until a new codebase exists.
