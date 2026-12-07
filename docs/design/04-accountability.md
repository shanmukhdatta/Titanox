# Phase 4 — Decision accountability

> **Fresh-start note (8 December 2026):** Descriptions of “existing” packages, adapters, pipelines or tests inside the retained 2026 methodology discussion refer to the archived legacy proposal/prototype, **not to current implementation on `main`**. The active project intentionally has no app code; these methods are candidates pending independent review, feasibility tests, and approval. See [fresh-start manifest](../fresh-start.md).

> **Working design, not independently approved architecture.** DG-15–16.

## Phase 4 — Decision accountability

**Recorded:** 2026-12-05. User-approved design direction for DG-15–19 following the Phase 4 and Phase 5 discussions. Earlier checkpoints are historical. This document completes the 19-item discussion design, not an independent review or approval of canonical architecture, implementation, or measured performance.

| Discussion ID | Methodology | Stable repository objective coverage |
|---|---|---|
| DG-15 | EGCOM — Evidence-Grounded Conditional Outcome Modeling | OBJ-03, 04, 08, 10, 11, 12, 13 |
| DG-16 | UDAR — Unified Decision Accountability Record | OBJ-01, 02, 05, 06, 09, 11, 12, 16, 17 |
| DG-17 | VOC — Verified Outcome Comparison | OBJ-01, 02, 04, 07, 12, 13 |
| DG-18 | EGFA — Evidence-Grounded Failure Attribution | OBJ-04, 06, 08, 09, 12, 13, 14 |
| DG-19 | VFRL — Verified Feedback and Regression-Gated Learning | OBJ-10, 12, 13, 14, 15, 17, 18 |

DG identifiers remain separate from the existing 18 stable OBJ IDs. Shared privacy, resource, evaluation and audit constraints apply to every design. Acronyms are descriptive integration labels, not algorithmic novelty claims. References below are from our prior research discussions; publication metadata, exact links, primary claims, versions and licenses have not been independently revalidated in this recording task.

## DG-15 — Outcome prediction

**Objective:** Represent measurable expected consequences of a decision, including assumptions, uncertainty, comparison criteria and observation horizon, before actual outcomes become known.

**Selected methodology:** Evidence-Grounded Conditional Outcome Modeling (EGCOM).

### Research and adaptation

| Reference | Adopt |
|---|---|
| Pearl, An Introduction to Causal Inference (2010), https://escholarship.org/uc/item/18j2x5zr | Separate action interventions from observed associations |
| Lempert, Robust Decision Making (2019), https://link.springer.com/chapter/10.1007/978-3-030-05252-2_2 | Stress-test alternative futures without unsupported probability assignments |
| Conformalized Quantile Regression (NeurIPS 2019), https://arxiv.org/abs/1905.03222 | Validated numerical prediction intervals under applicable assumptions |
| Conformal Inference of Counterfactuals and Individual Treatment Effects (JRSS B 2021), https://academic.oup.com/jrsssb/article/83/5/911/7056131 | Potential outcome intervals under causal identification assumptions |
| Approaching Human-Level Forecasting with Language Models (NeurIPS 2024), https://arxiv.org/abs/2402.18563 | Grounded forecast formulation and retrieval |
| ForecastBench (ICLR 2025), https://arxiv.org/abs/2409.19839 | Freeze predictions before resolution; chronological evaluation |
| Consistency Checks for Language Model Forecasters (ICLR 2025) | Coherence of related forecasts; re-resolve exact paper record before approval |
| Metaculus, https://www.metaculus.com/question-writing/ | Explicit resolution criteria and horizon |
| DoWhy, https://www.pywhy.org/dowhy/ | Optional model-identify-estimate-refute causal workflow |
| Palantir AIP | Connect operational decisions and expected consequences |

A justified decision and an accurate forecast are different targets. A policy-compliant decision can have an unfavorable outcome. The LLM formulates a candidate prediction specification; it does not fabricate outcome probabilities or guarantee future events.

### Four supported prediction levels

| Level | Method | Initial scope |
|---|---|---|
| 1 | Deterministic conditional consequence | Core; typed arithmetic/logic on grounded inputs |
| 2 | Conditional scenario modeling | Core; explicit alternative assumptions, bounded countermodels and stress tests |
| 3 | Statistical forecasting | Optional domain-specific adapter with adequate historical data, validation and calibration |
| 4 | Causal outcome prediction | Optional extension only when identification assumptions and data justify it |

Do not require a universal predictor, mandatory causal graph, new foundation model or paid provider. The semantic evidence graph is not a causal graph. A SUPPORTS edge is not an intervention effect.

### Architecture

```mermaid
flowchart TD
  C[Candidate action and fixed evidence snapshot] --> T[Define measurable outcome and resolution criteria]
  T --> R{Prediction method router}
  R --> D[Typed deterministic calculation]
  R --> S[Grounded conditional scenarios]
  R --> F[Optional validated statistical forecast]
  R --> A[Optional identified causal estimate]
  D --> V[Grounding logic assumptions and consistency checks]
  S --> V
  F --> V
  A --> V
  V --> G[DG-13 audit and DG-14 release gates]
  G --> P[Freeze prediction with exact decision revision]
  P --> O[DG-16 durable audit and DG-17 later comparison]
```

1. Formulate action, outcome variable/metric, units, scope, time horizon or resolution trigger, evidence needed to resolve, measurement method, baseline/reference action if applicable, assumptions, evaluation metric and comparability tolerances. Require meaningful measurable targets rather than vague benefit claims.
2. Select the simplest justified method. For deterministic consequences evaluate typed f(a,X) using accepted case inputs X. Record actual formula, units, rounding and dependencies; distinguish conditional calculation from guaranteed future invoice.
3. Generate up to 3–5 meaningful scenarios initially (bounded by shared resource budget). Preserve hypothetical inputs separately from case facts. Do not invent scenario probabilities. Check feasibility and applicable constraints using DG-09/10. Evaluate sensitivities and decision vulnerabilities; include material unfavorable alternatives.
4. If adequate authorized data exist, optional forecast adapter estimates m_theta(X,a), initially compare simple baselines, regularized regression and tree models; for temporal targets use chronological validation. Quantile/conformal intervals may provide marginal predictive coverage under justified assumptions. Do not claim conditional per-case guarantees or use decision-confidence probability as outcome probability.
5. For causal effects, define target population, intervention and comparator, confounding assumptions, identification, estimation and sensitivity/refutation. A target such as E[Y(a1)-Y(a0)|X] cannot be estimated reliably from associations alone. Report NOT_IDENTIFIED if prerequisites fail. DoWhy optional only.
6. Validate every material predicted claim, assumptions, consistency and data cutoff with DG-08/09/11/13. DG-14 evaluates any prediction that supports recommendation before release. Record unavailable predictions explicitly when evidence is insufficient; never silently insert invented values.
7. Freeze the prediction and information cutoff before actual outcome observation. Material revisions create distinct prediction IDs and preserve earlier versions. Future outcome evidence is not part of the original snapshot.

### Mathematical example

For 35 laptops at INR 60,000 per unit, cost = 35 * 60,000 = INR 2,100,000; remaining allocated budget = INR 2,500,000 - INR 2,100,000 = INR 400,000, assuming no additional charges and unchanged unit price/quantity. Management approval is required above INR 2,000,000; whether granted is unknown.

| Scenario | Explicit conditions | Conditional consequence |
|---|---|---|
| Quotation maintained | INR 60,000 per unit | INR 2.10M cost |
| 10% price increase | INR 66,000 per unit | INR 2.31M cost |
| Required approval unavailable | Approval not obtained | Cannot proceed compliantly under the shown requirement |
| 20% price increase | INR 72,000 per unit | INR 2.52M, exceeds budget |

The scenario percentages are hypothetical stress assumptions, not likelihoods. Maximum unit price within the shown budget is INR 2,500,000 / 35, approximately INR 71,428.57, subject to rounding and unchanged other costs. This identifies a conditional vulnerability, not a market price forecast.

### Contract and lifecycle

```json
{
  "prediction_id": "PRED-001",
  "decision_id": "DEC-001",
  "candidate_revision": 2,
  "snapshot_id": "SNAP-002",
  "action": {"type": "PURCHASE", "quantity": 35},
  "outcomes": [{
    "outcome_id": "OUT-001",
    "metric": "procurement_cost",
    "prediction_type": "CONDITIONAL_POINT",
    "expected_value": 2100000,
    "unit": "INR",
    "probability": null,
    "assumptions": ["Quoted unit price remains 60000 INR", "No additional charges"],
    "evidence_ids": ["E-003", "E-004"],
    "inference_step_ids": ["I-001"],
    "resolution_trigger": "PROCUREMENT_COMPLETED",
    "resolution_sources": ["FINAL_INVOICE", "PURCHASE_ORDER"],
    "evaluation_metric": "ABSOLUTE_ERROR"
  }],
  "status": "AWAITING_ACTION_OR_OUTCOME",
  "execution_authorized": false
}
```

OutcomePredictionReport additionally includes workspace/run/schema versions, prediction and information-cutoff timestamps, model/feature/training/calibration artifacts where relevant, observation window, action/condition matching criteria, resolution rules, unit definitions, uncertainty type/status, assumptions, scope and dependency references. A scenario range is not a probabilistic interval. For a validated interval report nominal level, calibration population and assumptions.

Lifecycle: DRAFT -> VALIDATED -> FROZEN -> AWAITING_ACTION_OR_OUTCOME -> RESOLVED/UNRESOLVED/NOT_APPLICABLE through linked observation records. Frozen content does not change; status transitions and revised predictions are new events. If action is not taken, corresponding conditional forecast is unobserved/not applicable, not a failed forecast. No external action authority.

### Stack and acceptance

Reuse Python typed operations, Z3, Pydantic, shared LLM gateway, SQLite, evidence graph and event ledger. Optional scikit-learn forecasting and conformal interval adapters; optional DoWhy causal adapter only after data and license/resource tests. Evaluate calculation/scenario correctness, measurable target coverage, timestamp/cutoff integrity, assumption and action matching, MAE/RMSE, Brier/log loss for genuine probability forecasts, empirical interval coverage and width, and causal validity under supported assumptions. Report unresolved/noncomparable counts and denominator. Test changed actions, changed assumptions, future-data leakage, unknown outcomes, missing histories and false causal claims. No forecast accuracy or causal guarantee claimed.

## DG-16 — Technical audit generation

**Objective:** Generate a complete machine-readable and human-readable accountability record based on actual executed operations and the exact decision revision.

**Selected methodology:** Unified Decision Accountability Record (UDAR).

### Research and adaptation

| Reference | Adopt |
|---|---|
| Decision Provenance (IEEE Access 2019), https://doi.org/10.1109/ACCESS.2018.2887201 | End-to-end information-flow accountability |
| Closing the AI Accountability Gap (FAccT 2020), https://arxiv.org/abs/2001.00973 | Structured internal audit framework |
| W3C PROV-DM, https://www.w3.org/TR/prov-dm/ | Provenance entities, activities, agents and derivation |
| OMG DMN, https://www.omg.org/dmn/index.htm | Decision/rule dependency representation |
| NIST AI RMF Playbook, https://www.nist.gov/itl/ai-risk-management-framework/nist-ai-rmf-playbook | Governance and documentation guidance |
| RFC 8785, https://www.rfc-editor.org/rfc/rfc8785.html | Canonical JSON for integrity checks |
| OPA decision logs, https://www.openpolicyagent.org/docs/management-decision-logs | Structured decision IDs and sensitive-data masking |
| Camunda DMN | Historical inputs/outputs and decision execution history |
| OpenTelemetry, https://opentelemetry.io/docs/specs/otel/trace/api/ | Actual execution timeline and relationships |
| Arize Phoenix, https://github.com/Arize-ai/phoenix | Inspectable traces and evaluations |
| in-toto, https://github.com/in-toto/attestation | Optional artifact attestations |
| Event Sourcing, https://learn.microsoft.com/en-us/azure/architecture/patterns/event-sourcing | Append-oriented historical reconstruction and retention trade-offs |

Do not deploy separate full platforms. DG-04 records operations; DG-13 performs independent audit checks; DG-16 assembles their actual results and every material decision artifact into a canonical record. Never reconstruct hidden reasoning or fabricate missing events.

### Architecture

```mermaid
flowchart TD
  E[DG-04 canonical execution events] --> C[Materialize exact decision snapshot]
  P[DG-02/03/05 source and evidence dependencies] --> C
  V[DG-06 to DG-10 verification reports] --> C
  T[DG-11 to DG-14 trust audit and release] --> C
  O[DG-15 frozen expected outcomes] --> C
  C --> G[Validate completeness and cross-reference integrity]
  G --> S[Transactionally seal and persist canonical UDAR]
  S --> J[Authorized machine-readable JSON bundle]
  S --> H[Template-grounded human-readable HTML/PDF]
  S --> I[Technical Inspector graph and timeline]
  S --> L[Later linked DG-17/18/19 records]
```

One authoritative decision record; all exports and views are deterministic projections of the same snapshot. An optional LLM may improve readability only with validated facts/status preserved, not independently regenerate an audit.

### Required accountability sections

| Section | Source |
|---|---|
| Decision identity, revision, timestamps and workspace | DG-01 |
| Original request, objective and criteria | DG-01 |
| Candidate alternatives and assumptions | DG-01 |
| Source versions, exact regions, extraction provenance | DG-02 |
| Evidence graph snapshot, facts/claims/rules and links | DG-03 |
| Actual execution and symbolic derivation trace | DG-04 |
| Retrieved/presented/supporting/opposing/used evidence roles | DG-05 |
| Conflict findings and resolutions | DG-06 |
| Missing information and proof obligations | DG-07 |
| Claim-level grounding and opposition search | DG-08 |
| Solver checks, premises and counterexamples | DG-09 |
| Applicable policies, exceptions and violations | DG-10 |
| Trust channels and calibrated confidence applicability | DG-11/12 |
| Self-audit, repairs, release gates and disposition | DG-13/14 |
| Frozen predictions, conditions and resolution criteria | DG-15 |

DG-17–19 append later outcome, attribution and learning records, never overwrite historical facts or predictions. Keep original source-relative audit conclusions distinct from later corrections.

### Capture, assembly and persistence

Capture typed events as execution happens, including REQUEST_PARSED, SOURCE_REGION_EXTRACTED, EVIDENCE_RETRIEVED, MODEL_INVOKED, CLAIM_VERIFIED, RULE_APPLIED, CONFLICT_DETECTED, SOLVER_CHECK_COMPLETED, CANDIDATE_REVISED, PREDICTION_FROZEN, RELEASE_DISPOSITION_COMMITTED, DELIVERY_ATTEMPTED and DELIVERY_RESULT. Use DG-04 ledger, not a second independently editable timeline. Record failures, skipped checks and reasons, actual invocation payload references, timestamps, version/configuration, dependency IDs and evidence roles. Distinguish release decision commitment from actual delivery; do not claim a user saw a response merely because the commit succeeded.

Assemble same-revision request, graph/rules, source versions, provider/model/prompts/schemas, verification reports, calibrator/risk policy, predictions, candidate and final disposition. Audit completeness C_audit = number of applicable mandatory obligations with required records / number applicable; if denominator zero, mark NOT_APPLICABLE and explain. Target 100% structural completeness of applicable mandatory records; completion does not mean checks passed. Missing mandatory evidence or required event blocks unqualified audited release. Explicitly record execution failure, not a manufactured successful check.

Validate typed Pydantic models, JSON Schema Draft 2020-12 and application-level reference/ownership/snapshot/version/proof invariants. Schema alone cannot establish semantic correctness. Persist final decision, audit, prediction refs and release disposition transactionally before user-facing substantive delivery; use idempotency keys, unique event IDs and crash/retry recovery. Where persistence fails, fail closed for substantive recommendation and communicate inability to complete audit. Do not require PDF generation to succeed for a valid persisted JSON audit; rendering failure remains visible.

### Canonical contract

```json
{
  "schema_version": "1.0.0",
  "audit_id": "AUD-001",
  "decision_id": "DEC-001",
  "decision_revision": 2,
  "workspace_id": "WS-001",
  "snapshot_id": "SNAP-002",
  "request": {"query": "Should we purchase 35 laptops?", "objective": "Replace required equipment"},
  "decision": {"recommended_action": "PURCHASE_35_LAPTOPS", "release_status": "DEFER", "execution_authorized": false},
  "source_versions": ["DOC-001-v2", "DOC-002-v1"],
  "evidence_graph_ref": "GRAPH-002",
  "evidence_use_report_ref": "EUR-001",
  "reasoning_trace_ref": "TRACE-001",
  "verification": {
    "conflict_report_ref": "CF-REPORT-001",
    "information_gap_report_ref": "GAP-REPORT-001",
    "claim_verification_ref": "CV-REPORT-001",
    "logical_verification_ref": "LV-REPORT-001",
    "policy_compliance_ref": "PC-REPORT-001"
  },
  "trust": {"uncertainty_report_ref": "UNC-001", "confidence_probability": null, "calibration_status": "UNCALIBRATED"},
  "self_audit": {"status": "NEEDS_INFORMATION", "blocking_findings": ["MANAGEMENT_APPROVAL_NOT_ESTABLISHED"], "correction_rounds": 1},
  "outcome_predictions": ["PRED-001"],
  "versions": {"pipeline": "configured-version", "policy_snapshot": "PS-001", "prompt_version": "1.0", "calibrator": null},
  "integrity": {"algorithm": "SHA-256", "canonicalization": "RFC8785", "event_chain_head": "<computed>"},
  "actual_outcome": {"status": "NOT_OBSERVED"},
  "limitations": ["Management approval has not been verified", "Numerical decision confidence unavailable"]
}
```

Illustrative reference-based instance, not executed output. Full portable audit must resolve referenced authorized objects or record explicit omitted/deleted/unavailable references and resulting completeness limitations. Integrity manifest/digest must be detached or defined over a payload excluding self-referential digest/signature fields, not an impossible self-hash. Include actual report and release event IDs, timestamp and chain boundary, schema version, source cutoff, calibration scope and permissions.

### Human-readable inspector and export

Use the existing three-panel workspace: conversation, selected source/artifact context and Technical Inspector. Show decision summary/status, material assumptions, cost/expected outcomes, trust channels, exact evidence dependencies, audit findings, timeline, blocking requirements and next action. Expand individual proof paths and navigate to exact source region. Display UNCALIBRATED explicitly; do not replace it with a percentage.

| Format | Proposed implementation |
|---|---|
| JSON | Pydantic and JSON Schema |
| HTML | Escaped Jinja2 templates |
| PDF | Evaluate WeasyPrint or Playwright locally |
| ZIP | Authorized artifact bundle using Python ZIP utilities |

Example bundle: manifest.json, decision_audit.json, decision_report.html, decision_report.pdf (if produced), evidence_graph.json, execution_events.jsonl, verification_reports.json, outcome_predictions.json, integrity.json, sources/ (authorized excerpts or originals only). Use safe archive names, size limits, access checks, no external renderer network loads, and no untrusted source HTML execution. Export failures/omissions explicit. Full versus redacted export manifests differ; redacted export is not byte-identical to original. Do not export another workspace's evidence or inaccessible source content.

### Integrity, privacy and replay

Reuse DG-04 hash-chain h_i = SHA256(h_(i-1) || canonical(e_i)) with unambiguous framing. Artifact digest d_j=SHA256(exact exported bytes of F_j). Use RFC8785-compatible canonicalization for suitable JSON; exact monetary decimals, large numbers, timestamps and typed values need explicitly stable representation. Detached manifest hashes/signatures cover specified payloads. Verify against trusted independently retained checkpoint; a privileged adversary who rewrites full ledger and hashes cannot be detected by self-contained hashes alone. Optional Ed25519 signatures require key custody, trust, rotation and verification design. No blockchain needed.

Minimize sensitive data in append-oriented events; protected artifact references and retention policies. On authorized deletion remove content and derived retained copies as required, mark audit gaps and limits to replay, never reconstruct deleted data through logs or learning artifacts. Source revisions and policy changes preserve original decision snapshot where lawful. Replay deterministic steps only when inputs/versions retained; distinguish replay recorded model response from stochastic rerun. No tamper-proof, authenticity or hidden-neural-reasoning claim.

### Acceptance

Measure complete required-record and reference coverage, same-revision consistency across JSON/HTML/PDF/graph, trace replay, privacy and redaction correctness, export size/latency and integrity verification. Test altered artifact against trusted manifest, forged/dangling refs, deleted source gap, cross-workspace exports, malicious source rendering, unavailable calibration, failed checks recorded, failed persistence prevents audited release, and crash/idempotent retry. No audit completeness or benchmark result claimed yet.

## Phase 4 integration

```mermaid
flowchart TD
  C[Phase 1 candidate and evidence] --> V[Phase 2 grounding and verification]
  V --> P[DG-15 outcome prediction specification]
  P --> A[Phase 3 audit of all material claims and predictions]
  A --> R[Release controller disposition]
  R --> U[DG-16 transactional audit and prediction freeze]
  U --> D[Deliver authorized advisory response]
  U --> X[JSON HTML PDF graph and bundle projections]
  U --> F[Phase 5 later verified outcome and learning]
```

Prediction is a logical pre-release dependency when material to the decision, despite its Phase 4 discussion order. Audit events are captured across all phases. Initial core is deterministic and conditional forecasts, 3–5 meaningful scenarios as a candidate budget, explicit observation horizon/criteria, no invented probabilities, 100% applicable mandatory audit record target, versioned JSON, templates, transactional SQLite, SHA-256 and offline core functions. Statistical/causal prediction and signed checkpoints optional and gated. No new autonomous agent or database.

---

