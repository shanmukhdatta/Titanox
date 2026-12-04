# Titanox preparation report

Date: 4 December 2026. Target: https://github.com/shanmukhdatta/Titanox ; reference workflow: Ziridium, not its application scope.

## Understanding

Titanox is a conversational, neuro-symbolic advisory workspace for users supplying their own documents, policies, tables and visuals. It must ground material claims, reason with explicit rules, expose uncertainty/conflicts/missing information, retain inspectable audits, compare verified outcomes and make evaluated versioned improvements. Original challenge identity is SNH-AI-05 TrustChain AI. Current product scope includes private workspaces, six formats, a connected three-panel interface and unseen two-domain evaluation. Concrete stack, algorithms and measured feasibility remain open.

## Complete objective register

| ID | Objective | Initial hard design dependencies |
|---|---|---|
| OBJ-01 | Workspace and source lifecycle | — |
| OBJ-02 | Multimodal ingestion and provenance | OBJ-01 |
| OBJ-03 | Request interpretation and continuation | OBJ-01 |
| OBJ-04 | Grounded claims and rule formalization | OBJ-02, OBJ-03 |
| OBJ-05 | Operational evidence graph | OBJ-04 |
| OBJ-06 | Evidence retrieval and actual use accounting | OBJ-05 |
| OBJ-07 | Conflict and missing-information analysis | OBJ-06 |
| OBJ-08 | Symbolic inference and policy verification | OBJ-07 |
| OBJ-09 | Self-audit and bounded correction | OBJ-08 |
| OBJ-10 | Uncertainty and confidence calibration | OBJ-09 |
| OBJ-11 | Advisory decision and release | OBJ-09, OBJ-10 |
| OBJ-12 | Durable audit and exports | OBJ-11 |
| OBJ-13 | Verified outcome comparison | OBJ-12 |
| OBJ-14 | Supported error attribution | OBJ-13 |
| OBJ-15 | Versioned feedback learning | OBJ-14 |
| OBJ-16 | Conversational inspection workspace | OBJ-12, OBJ-15 |
| OBJ-17 | Security and privacy controls | OBJ-01, OBJ-02, OBJ-12, OBJ-15 |
| OBJ-18 | Reproducible evaluation and delivery design | OBJ-16, OBJ-17 |

OBJECTIVES.md contains source anchors, official requirement mappings, expected functionality and acceptance conditions for every objective. IDs distinguish outcomes, not technology choices. Existing preflight cross-cutting security/evaluation contracts prevent late objectives from postponing those constraints. No duplicate capability objective or dependency cycle was found in preparation review.

## Required inputs and contents

| File | Contents and current status |
|---|---|
| IDEA.md | ✅ Existing full product behavior preserved; Titanox identity, users, outcomes and source-authority clarification added |
| PROBLEM_STATEMENT.md | ✅ Verified official challenge paraphrase, ten requirement IDs, official rules, scoring, delivery and presentation checklist; product requirements distinguished |
| OBJECTIVES.md | ✅ 18 unique measurable objectives, source mappings and dependency DAG |
| CONSTRAINTS.md | ✅ Known limits and explicit unknown hardware/budget/deployment/evaluation conditions |
| AGENTS.md | ✅ Existing tracker instructions preserved; source authority, delegated roles and design-only boundaries added |
| references/README.md | ✅ Official sources S1–S5; pinned repo/workflow versions; historical source conflicts and authority |
| PLANNING_PROFILE.md | ✅ Necessary adapter binding reusable gates to this product's verification obligations |
| GLOSSARY.md | ✅ Existing domain vocabulary preserved; no speculative algorithm vocabulary added |

Additional sources are not fabricated. Official challenge/rules are recovered from live organizer pages, so an absent original PDF is not a missing mandatory requirements source. Older uploaded IDEA and pending technical specification were read and reconciled; current repository wins where newer behavior differs. No unrelated project files were adopted.

## Workspace structure

~~~text
Titanox/
  AGENTS.md
  IDEA.md
  PROBLEM_STATEMENT.md
  OBJECTIVES.md
  CONSTRAINTS.md
  PLANNING_PROFILE.md
  PLAN.md
  ARCHITECTURE.md
  PROGRESS.md
  GLOSSARY.md
  SKILL_AUDIT.md
  READINESS.md
  START_PLANNING.md
  references/README.md
  research/README.md
  decisions/README.md
  issues/README.md
  scripts/check_planning.py
  scripts/test_check_planning.py
  .agents/skills/objective-to-architecture/
    SKILL.md
    references/ (five protocols)
    templates/ (nine templates)
  docs/adr/ (existing ten decisions preserved)
  docs/agents/ (existing instructions preserved)
~~~

Existing proposed designs remain intact in their original paths; references/README.md identifies their candidate status. No application directory, generated implementation tickets or product code is introduced. PLAN/ARCHITECTURE are honest empty design checkpoints; PROGRESS is NOT_STARTED with 18 PENDING, zero attempts, zero approvals. Future PREFLIGHT, research reports, ADR-OBJ manifests and final-gate documents must be written from actual work, not initialized as fake successes.

## Skill adaptations

✅ Removed fixed 22-objective expectation and fixed seven-requirement final table. ✅ Replaced Sentinel/MCP broker, identity-probe, STEP_UP, four broker-decision and 30-second assumptions with source/claim/graph/rule/decision/outcome contracts and Titanox gates. ✅ Preserved primary evidence, independent research/architecture/reviewer roles, dependency revisions/invalidation, manifests, recovery, bounded attempts and final review. ✅ Validator reads actual IDs, rejects malformed preparation states, checks initial dependency graph and keeps exact evidence hashes and final-state protections. Full details: SKILL_AUDIT.md.

## Verification evidence

- Executed: python3 scripts/check_planning.py — structural PASS, 0/18 approved.
- Executed: python3 -m unittest discover -s scripts -p 'test_check_planning.py' -v — 18 synthetic tests pass. These validate workflow bookkeeping, not Titanox behavior.
- Actual independent preparation reviewer: /root/preparation_review, fresh context, read-only. Found two medium validator gaps: stale active links after reopening and unregistered active headings. Both corrected with regression tests. Reviewer found no material scope omission, registry cycle or unjustified architectural approval; reported confidence 0.92. Corrections were validated by the orchestrator's tests; no second independent review of final corrected bytes is claimed.
- Original application documents/ADRs preserved. Final design research, primary method verification, runtime benchmarks and whole-system architecture approval have not occurred.

## Gaps and decisions

| Indicator | Gap | Effect / owner / next step |
|---|---|---|
| 🟡 | Compute, budget, hosting/provider access and resource targets unknown | Block affected resource-fit approval; planning agent compares options, user decides material limits |
| 🟡 | No pinned licensed two-domain evaluation/calibration corpus or numeric thresholds | Evaluation objective must research data, annotation, splits and metrics before confidence claims |
| 🟡 | Official submission is 6 December 2026; exact cutoff/timezone or private updates unknown | Check authorized organizer communications; do not invent an end-of-day deadline |
| 🟡 | Full required product scope versus remaining delivery time not feasibility-tested | Research and budget explicitly; no silent reduction of product scope |
| 🟡 | Release license and component/model/data permissions not selected | User-authorized workflow transfer is sufficient here; broader release requires explicit compatible licensing |
| 🔴 | Complete independently verified engineering design does not yet exist | Expected output of the next phase, not a claimed preparation result |

No missing mandatory official challenge source remains after live recovery. No user answer is needed to store this preparation or start source research. Affected approvals must stop when a material unresolved constraint cannot be resolved from available evidence.

## Single execution prompt

Use the entire prompt in START_PLANNING.md from the prepared branch/checkout. It names the actual files, source-authority rules, independent roles, gates, recovery and stop boundary. Run within a tool-enabled session with primary-source access and fresh-context subagents; inability to dispatch independently prevents independent design approval.

## Final readiness verdict

✅ READY to launch preflight and autonomous architecture research with recorded blockers.
🟡 CONDITIONAL for completing every objective: resource/data/decision gaps must be resolved as dependencies become material.
🔴 NOT implementation-ready and NOT independently approved architecture: 0/18 objective designs approved.

Confidence in source/scope recovery: 0.94; workflow compatibility after structural checks: 0.93; ability to finish all design approvals without additional facts: 0.70. Overall preparation assessment confidence: 0.93. This score is a reasoned assessment, not an empirically calibrated probability.

## Main consolidation update — 4 December 2026

The user requested consolidation of all branches into main. Existing integration/trustchain-ai prototype work (commit 596b133317cf4d095c504cddcd8359cf75bf3670; 62 additional files) is preserved alongside preparation commit d945c2811ea745f85be1d99de8d76ea9c5bab8d6. Earlier preparation statements about absent application code describe the original main/preparation snapshot only. Prototype code, tests, implementation tickets and a bounded calibration artifact now exist; they are legacy implementation evidence to inspect, not independently approved objective designs or proof that broad product requirements are met. The 0/18 design ledger remains unchanged. Planning must inventory and evaluate these artifacts before treating any capability, dataset or result as verified. No new application implementation was performed during consolidation. Use main for all subsequent planning.
