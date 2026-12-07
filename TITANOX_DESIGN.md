# Titanox — Objective-Level Design Decisions

**Purpose:** Record the user's objective-by-objective methodology selections for Titanox (SNH-AI-05). This is a working design specification, not a replacement for `OBJECTIVES.md`, `IDEA.md`, the carried-forward ADRs, or the independently reviewed architecture/decision ledger.

**Numbering:** The discussion's Objective 01 (Decision Generation) is identified here as **DG-01 / TITANOX-OBJ-001 (discussion ID)**. The existing repository register has 18 stable OBJ IDs and defines OBJ-01 as workspace and source lifecycle. Do not renumber or replace those IDs. The conversational plan of approximately 19 items is a separate design discussion sequence; future items must be cross-mapped before integration.

| Discussion item | Design | Status |
|---|---|---|
| DG-01 — Decision generation | Local-first Structured Candidate Decision Pipeline (SCDP) | User-selected direction; independent review, feasibility and implementation pending |
| DG-02 — Source provenance | VFPT | User-selected direction; independent review, feasibility and implementation pending |
| DG-03 — Evidence relationships | PTEG | User-selected direction; independent review, feasibility and implementation pending |
| DG-04 — Reasoning traceability | INSRT | User-selected direction; independent review, feasibility and implementation pending |
| DG-05 — Exact evidence identification | VEDT | User-selected direction; independent review, feasibility and implementation pending |
| DG-06 — Conflict detection | CHCD | User-selected direction; independent review, feasibility and implementation pending |
| DG-07 — Missing information detection | POIGA | User-selected direction; independent review, feasibility and implementation pending |
| DG-08 — Evidence verification | MCGV | User-selected direction; independent review, feasibility and implementation pending |
| DG-09 — Logical verification | SGLV | User-selected direction; independent review, feasibility and implementation pending |
| DG-10 — Policy compliance | SGPV | User-selected direction; independent review, feasibility and implementation pending |
| DG-11 — Uncertainty estimation | FCTP | User-selected direction; independent review, feasibility and implementation pending |
| DG-12 — Confidence estimation | CDRE | User-selected direction; independent review, feasibility and implementation pending |
| DG-13 — Self-auditing | IEGSA | User-selected direction; independent review, feasibility and implementation pending |
| DG-14 — Decision abstention | RCSDM | User-selected direction; independent review, feasibility and implementation pending |
| DG-15 — Outcome prediction | EGCOM | User-selected direction; independent review, feasibility and implementation pending |
| DG-16 — Technical audit generation | UDAR | User-selected direction; independent review, feasibility and implementation pending |
| DG-17 — Outcome verification | VOC | User-selected direction; independent review, feasibility and implementation pending |
| DG-18 — Error attribution | EGFA | User-selected direction; independent review, feasibility and implementation pending |
| DG-19 — Outcome-based learning | VFRL | User-selected direction; independent review, feasibility and implementation pending |


## Current design status

**Documentation: 19/19 conversational DG items recorded (five phases, 100%).**
**Formal objective approval: 0/18 canonical OBJ designs independently approved as recorded in `PROGRESS.md`.** These are different counts; do not conflate them. The older `trustchain/` prototype and tests are preserved on the [archive branch](https://github.com/shanmukhdatta/Titanox/tree/archive/trustchain-prototype-before-rebuild), but were intentionally removed from active `main` for a fresh implementation.

The DG methodology names, technology selections, data-contract sketches, parameter starting points, and examples describe **user-selected working approaches**, not proven correctness, general calibration, production readiness, or permission to spend/deploy. The authoritative product scope remains `IDEA.md`, `OBJECTIVES.md` and applicable carried-forward ADRs. Independent design approvals and their exact evidence live under `decisions/` and `research/` after the established gates pass.

## Read the design by phase

| Phase | Discussion items | Working methodology | Detailed source |
| --- | --- | --- | --- |
| 1. Decision and evidence foundation | DG-01–05 | SCDP, VFPT, PTEG, INSRT, VEDT | [01-decision-evidence.md](docs/design/01-decision-evidence.md) |
| 2. Verification and validation | DG-06–10 | CHCD, POIGA, MCGV, SGLV, SGPV | [02-verification.md](docs/design/02-verification.md) |
| 3. Trust and decision reliability | DG-11–14 | FCTP, CDRE, IEGSA, RCSDM | [03-trust-reliability.md](docs/design/03-trust-reliability.md) |
| 4. Decision accountability | DG-15–16 | EGCOM, UDAR | [04-accountability.md](docs/design/04-accountability.md) |
| 5. Feedback and improvement | DG-17–19 | VOC, EGFA, VFRL | [05-feedback-learning.md](docs/design/05-feedback-learning.md) |
| Cross-phase lifecycle | DG-01–19 | Dependency sequence, shared stack, security and evaluation | [06-integration-and-evaluation.md](docs/design/06-integration-and-evaluation.md) |

The phase documents preserve the entire original DG-01–19 discussion body, including all numbered methods, diagrams, formulas, contracts, acceptance criteria, research caveats, and earlier dated checkpoints. The whole-system integration chapter is separately preserved. They are **source material for validation** and not automatically canonical interface specifications.

## Preliminary navigation crosswalk (not design approval)

The discussion IDs are **not** the canonical OBJ IDs. The following is a working *navigation aid*, not an accepted dependency revision or verification that all requirements are covered. Before issuing a spec, compare each phase against `OBJECTIVES.md` and record a reviewed, complete crosswalk, including cross-cutting security, UX, and evaluation.

| Discussion design | Primary canonical objective(s) to review |
| --- | --- |
| DG-01 candidate decision generation | OBJ-03, OBJ-04, OBJ-11 |
| DG-02 source provenance | OBJ-02, OBJ-12 |
| DG-03 evidence relationships | OBJ-05, OBJ-06 |
| DG-04 reasoning traceability | OBJ-05, OBJ-09, OBJ-12 |
| DG-05 exact evidence identification | OBJ-02, OBJ-06 |
| DG-06 conflict detection | OBJ-07 |
| DG-07 missing information | OBJ-03, OBJ-07 |
| DG-08 evidence verification | OBJ-04, OBJ-09 |
| DG-09 logical verification | OBJ-08 |
| DG-10 policy compliance | OBJ-08 |
| DG-11 uncertainty estimation | OBJ-10 |
| DG-12 confidence estimation | OBJ-10 |
| DG-13 self-auditing | OBJ-09 |
| DG-14 abstention / release | OBJ-11 |
| DG-15 outcome prediction | OBJ-11, OBJ-13 |
| DG-16 technical audit | OBJ-12, OBJ-16 |
| DG-17 outcome verification | OBJ-13 |
| DG-18 error attribution | OBJ-14 |
| DG-19 outcome-based learning | OBJ-15 |

Additional cross-cutting canonical scope: OBJ-01 workspace lifecycle; OBJ-16 conversational inspection; OBJ-17 security/privacy; OBJ-18 evaluation/delivery. Do not omit them because no single DG item bears the same name.

## Operational boundaries and next step

- New clean implementation baseline: [README.md](README.md) and [docs/fresh-start.md](docs/fresh-start.md). Historical prototype behavior is accessible from the archive branch.
- Architectural checkpoint and proposed structure: [ARCHITECTURE.md](ARCHITECTURE.md).
- Source authority and existing decisions: [references/README.md](references/README.md), [docs/adr/](docs/adr/).
- Formal preflight, approval and review obligations: [PLANNING_PROFILE.md](PLANNING_PROFILE.md), [PROGRESS.md](PROGRESS.md), [research/](research/), [decisions/](decisions/).
- Pre-grilling handoff and unresolved choices: [docs/handoff/pre-grilling-readiness.md](docs/handoff/pre-grilling-readiness.md).

Next, use focused `/grill-with-docs` after setup verification, reconciling this design with the code and the canonical register. For unresolved multi-session fog, `/wayfinder` is an optional detour. Implementation, tickets, deployment, spending, and formal approval remain gated.
