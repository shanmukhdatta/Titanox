# Whole-system integration and evaluation

> **Fresh-start note (8 December 2026):** Descriptions of “existing” packages, adapters, pipelines or tests inside the retained 2026 methodology discussion refer to the archived legacy proposal/prototype, **not to current implementation on `main`**. The active project intentionally has no app code; these methods are candidates pending independent review, feasibility tests, and approval. See [fresh-start manifest](../fresh-start.md).

> **Working cross-phase design, not approved implementation.** Consult the canonical `OBJECTIVES.md` and `PLANNING_PROFILE.md` for formal scope and gates.

## Complete Titanox design — All five phases

## Objective and dependency overview

| Phase | Discussion objectives | Design |
|---|---|---|
| 1 — Decision and evidence foundation | DG-01–05 | SCDP, VFPT, PTEG, INSRT, VEDT |
| 2 — Verification and validation | DG-06–10 | CHCD, POIGA, MCGV, SGLV, SGPV |
| 3 — Trust and decision reliability | DG-11–14 | FCTP, CDRE, IEGSA, RCSDM |
| 4 — Decision accountability | DG-15–16 | EGCOM, UDAR |
| 5 — Feedback and continuous improvement | DG-17–19 | VOC, EGFA, VFRL |

```mermaid
flowchart TD
  U[User query and multimodal case sources] --> P1[Phase 1: typed request provenance evidence graph candidate and trace]
  P1 --> P2[Phase 2: grounding conflicts gaps logic and policy]
  P2 --> P15[DG-15: measurable conditional predictions where justified]
  P15 --> T[DG-11: uncertainty diagnostics]
  T --> A[DG-13: independent audit of candidate and predictions]
  A --> R{Repair within shared budget?}
  R -->|Yes| P1
  R -->|No or resolved| C[DG-12: applicable calibrated reliability]
  C --> G[DG-14: deterministic release disposition]
  G --> D[DG-16: transactional UDAR and prediction freeze]
  D --> Y[Advisory response or explicit defer abstain escalate]
  D --> X[Authorized export and Technical Inspector]
  D --> O[Later reported outcome evidence]
  O --> V[DG-17: outcome verification and ex-ante review]
  V --> E[DG-18: supported failure attribution]
  V --> L[DG-19: target-specific feedback eligibility]
  E --> L
  L --> B[Challenger and independent regression gate]
  B -->|Rejected| N[Retain champion]
  B -->|Accepted and authorized| M[Activate version and monitor rollback]
  M --> P1
```

Runtime is dependency-driven, not a rigid sequence by discussion ID. In particular DG-08 grounding happens before accepted facts feed symbolic inference, DG-15 material forecasts are verified before release, DG-13 final audit precedes DG-12 final confidence and DG-14 disposition, and DG-16 persists before substantive delivery. Audit event capture is cross-cutting. Phase 5 operates after original decision using linked new observations and does not rewrite history.

## Shared stack and boundaries

| Capability | Selected candidate |
|---|---|
| LLM | Ollama local-first; explicitly authorized Groq/Gemini fallback; Titanox gateway |
| Document intelligence | Docling + format-specific parsers |
| Data models | Pydantic and versioned JSON Schema |
| Canonical persistence | SQLite source/version, graph, audit, model-registry records |
| Graph | Scoped NetworkX MultiDiGraph projection |
| Retrieval | FTS5/BM25, local embeddings/vector index, graph expansion, RRF |
| Semantic checks | Local DeBERTa NLI candidate + bounded gateway escalation |
| Logic and policy | Restricted AST, trusted typed interpreter, Z3 |
| Trust | Four-channel diagnostics, sample-based semantic entropy |
| Reliability | Scikit-learn predictor/calibrator, valid held-out risk selection |
| Orchestration | Typed bounded FSM; one shared repair budget |
| Outcomes | Typed conditional computation; optional validated forecast/causal adapters |
| Audit | Canonical event ledger, SHA-256, canonical manifests, JSON/HTML/PDF/authorized ZIP |
| UX | Existing conversational workspace and Technical Inspector; React Flow/ELK candidates |
| Learning | Verified scoped memory and controlled batch champion–challenger registry |
| Regression | pytest and CheckList-inspired behavioral tests |

All technology choices are design candidates subject to license, compatibility, hardware, privacy and measured feasibility. Do not treat the evidence graph as causal truth, infer private neural chain of thought, fabricate data or probabilities, let confidence override failed mandatory gates, equate outcome success with decision correctness, or allow autonomous external actions. Core offline mode requires local assets, parsers, embedding/NLI/inference and zero external network including telemetry. Cloud requires explicit policy/authorization. No spending authorized. Bounded global resource and inference budgets still require numeric limits and target-hardware verification; 2 corrective rounds shared across Phases 2–3, 5–10 neural samples and 3–5 scenarios are provisional starting parameters, not independent multiplying budgets.

## End-to-end acceptance and evaluation

Maintain shared versioned contracts, source ownership and exact revision/snapshot matches for all artifacts. Apply original repository requirements and independent gates. Evaluate public benchmark-inspired component cases (access/license checks first), at least two unrelated domains and all six required formats, source-grouped/chronological splits, comparable baseline conditions and explicit uncertainty intervals. Separate synthetic injected defects from public/real source-grounded cases. Record actual usage, cost, latency, memory and limitations; no fabricated benchmark scores.

| Phase | Key end-to-end metrics |
|---|---|
| 1 | Request/candidate accuracy, provenance coverage/locator fidelity, graph and retrieval F1/recall, actual evidence dependency precision/recall, trace completeness |
| 2 | Conflict detection, critical gap recall, grounding F1, translation and deduction correctness, false compliance |
| 3 | Uncertainty/error discrimination, calibration Brier/ECE/NLL, self-audit defect detection/repair, false acceptance and risk–coverage |
| 4 | Outcome spec resolvability, calculation/forecast accuracy, temporal integrity, audit completeness/reference/export consistency |
| 5 | Verified comparable scoring, ex-ante quality, supported failure attribution, target-specific learning improvement and regression/rollback correctness |

Mandatory integrated cases beyond earlier phase lists:
- Deterministic consequence derived under explicit assumptions; future outcome not guaranteed; statistical probability absent without validation.
- Material prediction audited before release; frozen cutoff before outcome; new later evidence never retroactively enters original snapshot.
- Different action/changed condition/unresolved horizon => appropriate noncomparability; verified unfavorable outcome from justified decision and favorable outcome from unjustified decision.
- Extraction defect propagates through valid solver computation; missed audit defect; alternative contributing causes; insufficient trace yields UNDETERMINED.
- Wrong feedback correction, duplicate feedback, selected labels, unauthorized cross-workspace reuse, poisoned feedback and deletion of learning inputs.
- Improved average metric with critical safety regression or insufficient risk/coverage validation => challenger rejected; historical active version unchanged; authorized activation and rollback tested.
- Complete actual audit includes failed checks; source references resolve or explicit gaps; PDF/HTML/JSON views agree, modified bundle detected relative to trusted manifest, redaction/deletion and export isolation.
- Persistence failure blocks audited substantive release; no automatic external action, policy rewrite, fabricated confidence or hidden retry loop.

## Final discussion checkpoint — Phases 1–5

**19/19 user-selected discussion designs recorded (100% documentation progress).** All five phases have selected methodologies, integration, algorithmic descriptions, data-contract examples, candidate stack and acceptance criteria. This does not mean 19 canonical OBJ deltas approved, architecture accepted, software implemented or benchmark results achieved. The existing 18-item OBJECTIVES.md register and carried-forward ADRs remain authoritative; cross-mapping is explicitly preserved.

**Consolidation decisions:** separate prediction accuracy and ex-ante decision quality; separate verification, comparability and outcome scoring states; distinguish evidence of a defect from proof of causal contribution; choose target-specific learning eligibility; keep registry workspace-scoped by default; use detached integrity manifests to avoid self-hash; transactionally persist release disposition before delivery; preserve earlier checkpoint history. These clarify prior discussions, not independently approved new canonical ADRs.

**Remaining gates before implementation approval:** reopen primary research sources and verify licenses/versions, review objective coverage and cross-contract semantics against IDEA/OBJECTIVES/CONSTRAINTS and existing ADRs, independent research/architecture review, verify hardware/quota/time/token/storage feasibility, security/privacy and deletion plan, statistical sample adequacy, pre-specified risk/coverage/acceptance thresholds and reproducible benchmark plan. Material risk tolerances, human-review policy, activation permissions, exact global budgets and retention details require validation/approval. No tests, model fitting or empirical evaluation performed in this documentation task. No deployment, spending, submission, code changes or implementation tickets authorized.

**PR scope:** working design documentation only. Review the full lifecycle design and outstanding gates before merging; merge alone does not certify technical correctness or authorize implementation.
