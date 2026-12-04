# Titanox objective register

Status: prepared product-scope decomposition, not independently approved architecture. IDs remain stable; do not renumber on additions. Official IDs refer to PROBLEM_STATEMENT.md. Product obligations come from the current repository IDEA.md and ADRs; no fixed objective count is prescribed by the challenge.

| ID | Objective | Initial hard design dependencies | Source | Official requirements |
|---|---|---|---|---|
| OBJ-01 | Workspace and source lifecycle | — | IDEA §4, §9; ADR-0006/0007 | — |
| OBJ-02 | Multimodal ingestion and provenance | OBJ-01 | IDEA §3.3, §9; ADR-0001 | REQ-02 |
| OBJ-03 | Request interpretation and continuation | OBJ-01 | IDEA §3.1, §4 | REQ-05 |
| OBJ-04 | Grounded claims and rule formalization | OBJ-02, OBJ-03 | IDEA §3.7, §9; ADR-0009 | REQ-01, REQ-02, REQ-09 |
| OBJ-05 | Operational evidence graph | OBJ-04 | IDEA §3.4, §9; ADR-0002 | REQ-09 |
| OBJ-06 | Evidence retrieval and actual use accounting | OBJ-05 | IDEA §3.2, §9 | REQ-01, REQ-02 |
| OBJ-07 | Conflict and missing-information analysis | OBJ-06 | IDEA §3.5–3.6, §9 | REQ-03, REQ-05 |
| OBJ-08 | Symbolic inference and policy verification | OBJ-07 | IDEA §3.7, §9 | REQ-09 |
| OBJ-09 | Self-audit and bounded correction | OBJ-08 | IDEA §3.7, §9; ADR-0008 | REQ-01, REQ-03, REQ-05, REQ-09 |
| OBJ-10 | Uncertainty and confidence calibration | OBJ-09 | IDEA §3.8, §9; ADR-0010 | REQ-04 |
| OBJ-11 | Advisory decision and release | OBJ-09, OBJ-10 | IDEA §3.9, §9 | REQ-09 |
| OBJ-12 | Durable audit and exports | OBJ-11 | IDEA §3.10, §4; ADR-0006 | REQ-06, REQ-09 |
| OBJ-13 | Verified outcome comparison | OBJ-12 | IDEA §3.11, §9; ADR-0004 | REQ-07 |
| OBJ-14 | Supported error attribution | OBJ-13 | IDEA §3.12 | REQ-10 |
| OBJ-15 | Versioned feedback learning | OBJ-14 | IDEA §3.12, §9; ADR-0003/0005 | REQ-08 |
| OBJ-16 | Conversational inspection workspace | OBJ-12, OBJ-15 | IDEA §4 | — |
| OBJ-17 | Security and privacy controls | OBJ-01, OBJ-02, OBJ-12, OBJ-15 | IDEA §7, §9; ADR-0003/0007 | — |
| OBJ-18 | Reproducible evaluation and delivery design | OBJ-16, OBJ-17 | IDEA §6, §9; official rules and submission | REQ-01, REQ-02, REQ-03, REQ-04, REQ-05, REQ-06, REQ-07, REQ-08, REQ-09, REQ-10 |

Dependencies are proposed design prerequisites, not runtime ordering. Preflight establishes shared source, identity, privacy, audit and budget contracts before any approval. Security and evaluation requirements constrain every objective from the start; their later synthesis IDs do not postpone them. Revise dependency edges with evidence; never approve a cycle. Independent research may proceed without approval while prerequisites are unresolved.

## OBJ-01: Workspace and source lifecycle

- Achieve and expected functionality: Create private sessions; select, replace, export and delete sources with immutable versions.
- Source: IDEA §4, §9; ADR-0006/0007.
- Official requirements: — (— means product-only obligation).
- Hard design dependencies: —.
- Acceptance conditions: Two workspace isolation cases; replacement preserves historical references; deletion warns and marks audit gaps.
- Planning acceptance: specify contracts, mechanism, alternatives, failure paths, evaluation oracle and feasibility obligations, with independent review. These behavioral checks are future implementation checks, not executed results.

## OBJ-02: Multimodal ingestion and provenance

- Achieve and expected functionality: Extract PDF, DOCX, CSV, XLSX, PNG and JPEG into inspectable source regions; surface quality and failures.
- Source: IDEA §3.3, §9; ADR-0001.
- Official requirements: REQ-02 (— means product-only obligation).
- Hard design dependencies: OBJ-01.
- Acceptance conditions: One valid and one failed case per format; citations resolve to page, cell or image region; unsupported extraction cannot establish facts.
- Planning acceptance: specify contracts, mechanism, alternatives, failure paths, evaluation oracle and feasibility obligations, with independent review. These behavioral checks are future implementation checks, not executed results.

## OBJ-03: Request interpretation and continuation

- Achieve and expected functionality: Capture question, selected sources, decision criteria and ambiguities; resume on supplied missing information.
- Source: IDEA §3.1, §4.
- Official requirements: REQ-05 (— means product-only obligation).
- Hard design dependencies: OBJ-01.
- Acceptance conditions: Ambiguous criterion triggers a targeted question; continuation preserves earlier context and records added evidence.
- Planning acceptance: specify contracts, mechanism, alternatives, failure paths, evaluation oracle and feasibility obligations, with independent review. These behavioral checks are future implementation checks, not executed results.

## OBJ-04: Grounded claims and rule formalization

- Achieve and expected functionality: Propose typed candidate facts and policies; separately check source grounding, qualifiers, exceptions and scope.
- Source: IDEA §3.7, §9; ADR-0009.
- Official requirements: REQ-01, REQ-02, REQ-09 (— means product-only obligation).
- Hard design dependencies: OBJ-02, OBJ-03.
- Acceptance conditions: Unsupported candidate stays unvalidated; ambiguous policy cannot become executable truth; accepted candidates retain exact source paths.
- Planning acceptance: specify contracts, mechanism, alternatives, failure paths, evaluation oracle and feasibility obligations, with independent review. These behavioral checks are future implementation checks, not executed results.

## OBJ-05: Operational evidence graph

- Achieve and expected functionality: Use a versioned graph linking sources, claims, rules, conflicts, decisions and outcomes for retrieval and reasoning.
- Source: IDEA §3.4, §9; ADR-0002.
- Official requirements: REQ-09 (— means product-only obligation).
- Hard design dependencies: OBJ-04.
- Acceptance conditions: A recorded retrieval and rule application traverses real graph relationships; graph display resolves to the same record.
- Planning acceptance: specify contracts, mechanism, alternatives, failure paths, evaluation oracle and feasibility obligations, with independent review. These behavioral checks are future implementation checks, not executed results.

## OBJ-06: Evidence retrieval and actual use accounting

- Achieve and expected functionality: Find support, opposition and exceptions; distinguish available, retrieved, used and excluded evidence with roles.
- Source: IDEA §3.2, §9.
- Official requirements: REQ-01, REQ-02 (— means product-only obligation).
- Hard design dependencies: OBJ-05.
- Acceptance conditions: A relevant unused item is visibly distinct from used evidence; every material claim has a recorded support/oppose/check path; duplicates do not inflate independent support.
- Planning acceptance: specify contracts, mechanism, alternatives, failure paths, evaluation oracle and feasibility obligations, with independent review. These behavioral checks are future implementation checks, not executed results.

## OBJ-07: Conflict and missing-information analysis

- Achieve and expected functionality: Detect temporal, scope, fact and policy contradictions and material unknowns; apply evidenced priority only.
- Source: IDEA §3.5–3.6, §9.
- Official requirements: REQ-03, REQ-05 (— means product-only obligation).
- Hard design dependencies: OBJ-06.
- Acceptance conditions: Contradiction remains disputed without priority evidence; missing value remains unknown; output names missing prerequisites and consequences.
- Planning acceptance: specify contracts, mechanism, alternatives, failure paths, evaluation oracle and feasibility obligations, with independent review. These behavioral checks are future implementation checks, not executed results.

## OBJ-08: Symbolic inference and policy verification

- Achieve and expected functionality: Evaluate source-grounded rules with conjunction, disjunction, negation, numerical/date conditions, exceptions and priority.
- Source: IDEA §3.7, §9.
- Official requirements: REQ-09 (— means product-only obligation).
- Hard design dependencies: OBJ-07.
- Acceptance conditions: Independently labelled cases cover satisfied, violated, conflicting and indeterminate results; timeout and unsupported formalization remain limitations; proof path identifies inputs and rules.
- Planning acceptance: specify contracts, mechanism, alternatives, failure paths, evaluation oracle and feasibility obligations, with independent review. These behavioral checks are future implementation checks, not executed results.

## OBJ-09: Self-audit and bounded correction

- Achieve and expected functionality: Check material claims, faithful formalization and opposing evidence before release; repair within a finite budget.
- Source: IDEA §3.7, §9; ADR-0008.
- Official requirements: REQ-01, REQ-03, REQ-05, REQ-09 (— means product-only obligation).
- Hard design dependencies: OBJ-08.
- Acceptance conditions: Failed material obligation blocks unqualified release; one repair and one exhausted-budget abstention preserve every attempt and blocking reason.
- Planning acceptance: specify contracts, mechanism, alternatives, failure paths, evaluation oracle and feasibility obligations, with independent review. These behavioral checks are future implementation checks, not executed results.

## OBJ-10: Uncertainty and confidence calibration

- Achieve and expected functionality: Separate claim evidence strength, logical status and calibrated whole-answer confidence; handle unfamiliar cases honestly.
- Source: IDEA §3.8, §9; ADR-0010.
- Official requirements: REQ-04 (— means product-only obligation).
- Hard design dependencies: OBJ-09.
- Acceptance conditions: No numerical correctness probability without applicable held-out calibration evidence; duplicate sources do not increase corroboration; uncertainty cannot override failed obligations.
- Planning acceptance: specify contracts, mechanism, alternatives, failure paths, evaluation oracle and feasibility obligations, with independent review. These behavioral checks are future implementation checks, not executed results.

## OBJ-11: Advisory decision and release

- Achieve and expected functionality: Return grounded factual answers, approval, rejection, conditional answer, information request or abstention with conditions.
- Source: IDEA §3.9, §9.
- Official requirements: REQ-09 (— means product-only obligation).
- Hard design dependencies: OBJ-09, OBJ-10.
- Acceptance conditions: Supported, violated, conflicted and insufficient cases produce independently expected outcomes; no advisory result executes external actions.
- Planning acceptance: specify contracts, mechanism, alternatives, failure paths, evaluation oracle and feasibility obligations, with independent review. These behavioral checks are future implementation checks, not executed results.

## OBJ-12: Durable audit and exports

- Achieve and expected functionality: Persist actual operation traces, evidence roles, checks, source/graph/model/learner versions and linked revisions; export readable report and JSON.
- Source: IDEA §3.10, §4; ADR-0006.
- Official requirements: REQ-06, REQ-09 (— means product-only obligation).
- Hard design dependencies: OBJ-11.
- Acceptance conditions: Export and UI agree with recorded events; correction cannot rewrite original record; deletion creates explicit evidence gap; integrity guarantees and limits are documented.
- Planning acceptance: specify contracts, mechanism, alternatives, failure paths, evaluation oracle and feasibility obligations, with independent review. These behavioral checks are future implementation checks, not executed results.

## OBJ-13: Verified outcome comparison

- Achieve and expected functionality: Record measurable predictions before outcomes and verify later supplied result evidence within workspace scope.
- Source: IDEA §3.11, §9; ADR-0004.
- Official requirements: REQ-07 (— means product-only obligation).
- Hard design dependencies: OBJ-12.
- Acceptance conditions: Unverified/conflicted feedback cannot count as verified truth; compare predicted and reported results; distinguish outcome accuracy from original justification.
- Planning acceptance: specify contracts, mechanism, alternatives, failure paths, evaluation oracle and feasibility obligations, with independent review. These behavioral checks are future implementation checks, not executed results.

## OBJ-14: Supported error attribution

- Achieve and expected functionality: Identify evidence, extraction, rule, reasoning, confidence or external-event causes only where supported.
- Source: IDEA §3.12.
- Official requirements: REQ-10 (— means product-only obligation).
- Hard design dependencies: OBJ-13.
- Acceptance conditions: Labelled component-failure cases return supported causes; ambiguous cause returns unknown; poor outcome alone does not establish a reasoning error.
- Planning acceptance: specify contracts, mechanism, alternatives, failure paths, evaluation oracle and feasibility obligations, with independent review. These behavioral checks are future implementation checks, not executed results.

## OBJ-15: Versioned feedback learning

- Achieve and expected functionality: Update affected graph and at least one real versioned ranking/rule-selection/abstention component from confirmed corrections.
- Source: IDEA §3.12, §9; ADR-0003/0005.
- Official requirements: REQ-08 (— means product-only obligation).
- Hard design dependencies: OBJ-14.
- Acceptance conditions: Corrected case becomes regression test; proposed version fixes it and passes broader evaluation before activation; failed update is rejected; private facts never become shared universal facts.
- Planning acceptance: specify contracts, mechanism, alternatives, failure paths, evaluation oracle and feasibility obligations, with independent review. These behavioral checks are future implementation checks, not executed results.

## OBJ-16: Conversational inspection workspace

- Achieve and expected functionality: Provide left navigation, center conversation and right uploads/source/graph inspector, challenges, outcomes, analytics and settings.
- Source: IDEA §4.
- Official requirements: — (— means product-only obligation).
- Hard design dependencies: OBJ-12, OBJ-15.
- Acceptance conditions: Claim selection synchronizes source region and graph path; both upload areas share selected context; empty, failed, cancelled and resumed states match actual records.
- Planning acceptance: specify contracts, mechanism, alternatives, failure paths, evaluation oracle and feasibility obligations, with independent review. These behavioral checks are future implementation checks, not executed results.

## OBJ-17: Security and privacy controls

- Achieve and expected functionality: Enforce workspace isolation, upload boundaries, data minimization, safe parsing, deletion and untrusted-source authority boundaries.
- Source: IDEA §7, §9; ADR-0003/0007.
- Official requirements: — (— means product-only obligation).
- Hard design dependencies: OBJ-01, OBJ-02, OBJ-12, OBJ-15.
- Acceptance conditions: Cross-workspace reads/jobs/exports denied; injected source cannot invoke tools or override policy; malformed/oversized input fails safely; feedback poisoning cannot activate unsupported updates.
- Planning acceptance: specify contracts, mechanism, alternatives, failure paths, evaluation oracle and feasibility obligations, with independent review. These behavioral checks are future implementation checks, not executed results.

## OBJ-18: Reproducible evaluation and delivery design

- Achieve and expected functionality: Design unseen evaluation across at least two unrelated domains and six formats, confidence/learning evaluation and reproducible delivery.
- Source: IDEA §6, §9; official rules and submission.
- Official requirements: REQ-01, REQ-02, REQ-03, REQ-04, REQ-05, REQ-06, REQ-07, REQ-08, REQ-09, REQ-10 (— means product-only obligation).
- Hard design dependencies: OBJ-16, OBJ-17.
- Acceptance conditions: Coverage includes supported decision, violation, contradiction, missing input, correction/abstention and verified outcome; fixed source-grouped and chronological splits prevent leakage; presentation/repository/≤5-minute demo checklist links actual evidence without claiming unrun results.
- Planning acceptance: specify contracts, mechanism, alternatives, failure paths, evaluation oracle and feasibility obligations, with independent review. These behavioral checks are future implementation checks, not executed results.
