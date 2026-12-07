# Phase 3 — Trust and decision reliability

> **Fresh-start note (8 December 2026):** Descriptions of “existing” packages, adapters, pipelines or tests inside the retained 2026 methodology discussion refer to the archived legacy proposal/prototype, **not to current implementation on `main`**. The active project intentionally has no app code; these methods are candidates pending independent review, feasibility tests, and approval. See [fresh-start manifest](../fresh-start.md).

> **Working design, not independently approved architecture.** DG-11–14. Earlier progress checkpoints in this file are historical, not current completion status.

## Phase 3 — Trust and decision reliability

**Recorded:** 2026-12-05. The user approved the Phase 3 design direction after discussion. This is a design checkpoint, not an independent architecture review, implementation acceptance, or empirical guarantee. The Phase 1–2 checkpoint above is historical and remains intact.

**Purpose:** Identify sources of uncertainty, estimate decision correctness when statistically supported, independently audit the final candidate, and control advisory release. Neural models propose; evidence supports; symbolic engines verify; statistical models calibrate; the release controller decides whether to answer.

| Discussion ID | Selected methodology | Stable repository objective coverage |
|---|---|---|
| DG-11 | FCTP — Four-Channel Trust Profile | OBJ-03, 06, 07, 08, 10 |
| DG-12 | CDRE — Calibrated Decision Reliability Estimation | OBJ-10, 11, 18; interface to OBJ-15 feedback learning |
| DG-13 | IEGSA — Independent Evidence-Grounded Self-Audit | OBJ-04, 06, 07, 08, 09, 12 |
| DG-14 | RCSDM — Risk-Controlled Selective Decision Making | OBJ-09, 10, 11, 12, 18 |

DG identifiers are discussion order only. Preserve the original 18 stable OBJ IDs. All four methods reuse the existing gateway, evidence graph, typed symbolic engine, verification mechanisms, FSM and event ledger from DG-01–10. Product constraints and carried-forward ADRs remain authoritative. These descriptive methodology names do not establish algorithmic novelty.

## DG-11 — Uncertainty estimation

**Question:** How should Titanox identify and quantify distinct sources of uncertainty?

**Selected methodology:** Four-Channel Trust Profile (FCTP).

### Research and adaptations

| Research | Contribution adopted |
|---|---|
| Farquhar et al., Detecting hallucinations in large language models using semantic entropy, Nature 2024, https://www.nature.com/articles/s41586-024-07421-0 | Group answers by meaning; measure variation between semantic alternatives |
| Input Clarification Ensembling, ICML 2024, https://proceedings.mlr.press/v235/hou24b.html | Distinguish ambiguity in the input from uncertainty in model knowledge |
| SAFE, Long-form factuality in large language models, https://deepmind.google/research/publications/85420/ | Atomic fact decomposition and evidence-support diagnostics, adapted to supplied case sources |
| The Anatomy of Uncertainty in LLMs, 2026 preprint, https://arxiv.org/abs/2603.24967 | Candidate taxonomy of ambiguity, knowledge gaps and decoding randomness |
| Rethinking Aleatoric Uncertainty, 2026 workshop, https://aclanthology.org/2026.uncertainlp-main.10/ | Distinguish reducible interaction-related uncertainty from irreducible uncertainty |

References are carried forward from the research discussion, not independently re-opened during this documentation edit. Verify exact publication metadata, versions and licenses before canonical architecture approval.

### Architecture

```mermaid
flowchart TD
  D[Candidate revision and fixed evidence/policy snapshot] --> N[Neural uncertainty]
  D --> E[Evidential uncertainty]
  D --> L[Logical status]
  D --> C[Decision and contextual uncertainty]
  N --> F[Four-Channel Trust Profile]
  E --> F
  L --> F
  C --> F
  F --> A[DG-13 self-audit]
  F --> P[DG-12 calibrated reliability]
  A --> P
```

The trust profile is a structured diagnostic vector, not an arbitrary weighted average or a probability of correctness. Each channel reports measured signals, causes, scope, limitations and possible remedies. Record NOT_MEASURED, UNKNOWN or NOT_APPLICABLE explicitly where appropriate; none is equivalent to zero uncertainty.

### Channel 1 — Neural uncertainty

Generate multiple structured candidate decisions under a fixed request, model/version, evidence snapshot and sampling configuration. Initially 5 samples where warranted; up to 10 subject to the shared global budget. Evaluate nonzero sampling temperature (0.7 is a starting experiment, not a fixed production optimum). Do not repeat expensive inference unnecessarily when the result is deterministically established.

Cluster responses by decision semantics: actual recommendation/action, relevant quantities and parameters, scope, conditions, prerequisites and polarity. Use deterministic structured equivalence where possible; use local NLI or bounded eligible LLM judgments for semantic paraphrases. Different conditional and unconditional recommendations must not be merged. Track uncertain equivalence, malformed samples and refusal/failure separately; document valid sample count, do not silently drop invalid generations in ways that bias estimates.

For N valid samples and cluster sizes n_k, empirical probability p_k=n_k/N; discrete semantic entropy H=-sum_k p_k log2(p_k). Example: 3/1/1 of 5 valid samples yields approximately 1.371 bits; 4/1 yields 0.722 bits. This empirical frequency estimator is inspired by semantic entropy; it is not identical to likelihood-weighted estimators in the cited research. Small N, stochastic generation, clustering and provider differences limit interpretation. Zero observed entropy is not proof of correctness: all samples can agree on a false answer. Cross-provider or input-clarification disagreement is recorded separately from same-model sampling.

### Channel 2 — Evidential uncertainty

Reuse DG-02/03/05/06/07/08. Assess material claim grounding and proof-obligation coverage, independent corroboration, source authority/applicability/effective date, extraction quality, unresolved contradictions, missing prerequisites and opposition/exception search coverage. Do not count duplicate copies as independent sources. Source-relative support does not authenticate a source or establish completeness.

Evidence coverage C_E = N_grounded / N_required for a documented set of material obligations. If denominator is zero, report NOT_APPLICABLE rather than invent a percentage. Report mandatory gaps separately: 80% coverage can hide one decisive missing prerequisite. Never present coverage or evidence-strength diagnostics as a probability of decision correctness.

### Channel 3 — Logical status

Reuse DG-09 and DG-10. Preserve ESTABLISHED, REFUTED, UNKNOWN, CONFLICTED and execution/formalization INDETERMINATE diagnostics; use the existing four-state fact semantics where appropriate. Formal entailment is conditional on consistent grounded K, supported formalization and examined scope. Do not map logical statuses to arbitrary percentages. A solver failure is not evidence of a false conclusion.

### Channel 4 — Decision and contextual uncertainty

Reuse DG-07 proof obligations, DG-09 countermodels and DG-10 policy applicability. Examine whether feasible assignments x1,x2 to unresolved variables X can lead to different decisions D(K,x1) != D(K,x2). A feasible countermodel is a hypothetical possibility, never observed evidence. Analyze request ambiguity, alternate criteria, unresolved rule applicability, assumptions, missing information and outcome uncertainty. Use bounded solver calls for formal cases and targeted clarification for natural-language ambiguity. Separate current policy/decision reliability from uncertain future outcomes.

### Contract

```json
{
  "decision_id": "DEC-001",
  "candidate_revision": 1,
  "snapshot_id": "SNAP-001",
  "neural_uncertainty": {
    "method": "DISCRETE_SEMANTIC_ENTROPY",
    "sample_count": 5,
    "cluster_sizes": [3, 1, 1],
    "entropy_bits": 1.371
  },
  "evidential_uncertainty": {
    "grounded_obligations": 8,
    "total_obligations": 10,
    "coverage": 0.8,
    "critical_gaps": ["GAP-001"]
  },
  "logical_status": "UNKNOWN",
  "contextual_uncertainty": {
    "decision_sensitive": true,
    "missing_variables": ["management_approval"]
  },
  "calibration_status": "UNCALIBRATED"
}
```

Illustrative values, not measured results. Full UncertaintyReport includes schema and estimator versions, workspace/run IDs, source/policy/graph snapshots, per-channel measurement status, model and sampling parameters, valid/invalid samples, evidence/obligation/trace refs, uncertainty causes, remedies and resource diagnostics. Do not convert this report to numeric confidence without DG-12.

### Acceptance

Test correct paraphrase clustering, materially distinct actions, input ambiguity, fixed-snapshot sampling, consistent but incorrect generations, redundant sources, missing mandatory premises, conflicting support, solver unknown, context sensitivity and unavailable samples. Evaluate failure-detection AUROC/AUPRC, uncertainty cause identification, semantic cluster fidelity, added inference cost and incremental performance vs simpler disagreement/self-rating baselines. Use local gateway and NLI; no new LLM fine-tuning or external service required.

## DG-12 — Confidence estimation

**Question:** How should Titanox measure and calibrate decision reliability?

**Selected methodology:** Calibrated Decision Reliability Estimation (CDRE).

### Research and adaptations

| Research | Contribution adopted |
|---|---|
| Guo et al., On Calibration of Modern Neural Networks, ICML 2017, https://proceedings.mlr.press/v70/guo17a.html | Post-hoc calibration and reliability measurement |
| Kadavath et al., Language Models (Mostly) Know What They Know, 2022, https://arxiv.org/abs/2207.05221 | Model self-assessment as an optional evaluated baseline signal, not an oracle |
| Can LLMs Express Their Uncertainty?, ICLR 2024 | Black-box uncertainty/confidence and error prediction comparisons; re-resolve exact paper record before acceptance |
| Conformal Risk Control, ICLR 2024, https://research.google/pubs/conformal-risk-control/ | Expected bounded monotone loss control under applicable assumptions |
| Learn Then Test, https://arxiv.org/abs/2110.01052 | Statistical validation of configurations and release thresholds |

### Define the prediction target first

For a substantive recommendation evaluated against a source-backed rubric, y_i=1 iff recommendation, material claims, conditions and applicable constraints are acceptable; otherwise y_i=0. Correctly supported rejection can be a correct substantive recommendation. Appropriate abstention/defer is evaluated separately as routing quality, not counted as an easy correct substantive decision to inflate confidence. Distinguish claim correctness, policy correctness, advisory decision correctness and future outcome accuracy. Unfavorable outcomes do not necessarily invalidate a justified ex-ante decision. Later DG items will govern verified outcome labels and safe updates.

### Architecture and features

```mermaid
flowchart TD
  T[DG-11 trust profile] --> F[Versioned pre-release feature vector]
  A[DG-13 audit findings] --> F
  V[DG-02 to DG-10 reports] --> F
  F --> S[Scope and artifact validity check]
  S -->|Applicable| M[Regularized logistic regression]
  M --> C[Held-out probability calibration]
  C --> R[ConfidenceReport]
  S -->|Unavailable or outside scope| U[UNCALIBRATED]
  U --> R
  R --> G[DG-14 release controller]
```

Features are derived from actual recorded pre-release signals:
- Semantic entropy and sample count; missing measurement indicator.
- Grounded material-claim and obligation coverage.
- Counts/materiality of unresolved conflicts and mandatory gaps.
- Logical status and policy results, including unknowns and inapplicability.
- Source extraction quality, provenance validity and opposition search coverage.
- Decision sensitivity to unknowns and request ambiguity.
- Audit defect indicators and final revision history.
- Model/provider/version, pipeline configuration and applicable domain metadata.

Use categorical encodings and explicit missing indicators; do not impute NOT_MEASURED as zero uncertainty. No future outcomes or evaluation labels leak into features. Feature extraction is versioned and uses the same final candidate revision as the audit and release gate.

### Predictor and calibration

Start with regularized logistic regression using scikit-learn:
p_raw = sigmoid(beta_0 + beta^T x); sigmoid(z)=1/(1+exp(-z)).
Fit parameters only on designated training cases. This small interpretable offline model avoids training a new LLM; compare against constant base-rate, LLM self-confidence, individual uncertainty signals and (with sufficient labels) gradient-boosted models. Select based on held-out performance, not preference alone.

Evaluate sigmoid post-hoc calibration on a separate calibration split. Isotonic regression is an alternative when independent sample size supports it. Do not assume extra calibration always improves logistic regression; compare raw and calibrated models. No numerical confidence output without adequate evaluation and scope applicability.

Partition by underlying source groups/case families to avoid near-duplicate leakage: training, calibration, threshold/risk selection, untouched final test. Grouped cross-fitting may reduce data demands, but independent final evaluation and valid risk-selection procedures remain necessary. Check chronological leakage for future feedback learning. Report sample sizes, class balance, case coverage, labeling rubric/inter-rater agreement and uncertainty intervals. Do not claim statistical guarantees from repeatedly tuned test data.

Metrics:
- Brier score = mean_i (p_i - y_i)^2.
- ECE = sum_b (|S_b|/N) |acc(S_b) - conf(S_b)|; report bins and sample sizes.
- Negative log-likelihood, reliability diagrams, AUROC/AUPRC for failure detection, uncertainty intervals and subgroup calibration.
- Evaluate source-grouped generalization and relevant domains, providers/model versions, input formats and risk strata. Evaluate coverage and abstention separately.

### Calibration applicability and contract

Version predictor, calibrator, features, datasets, target rubric, applicable population, model/provider, policy/pipeline configuration, thresholds and evaluation report. Reassess applicability after material model, provider, policy/domain or pipeline change. Distribution shift or unknown applicability disables the confidence probability and statistical risk claim until validated. Do not promise guaranteed individual correctness; calibrated probabilities describe performance under evaluated population assumptions.

`ConfidenceReport`: decision_id, candidate_revision, snapshot_id, workspace/run IDs, target_definition_id, feature_schema_version, predictor/calibrator version, calibration_dataset/evaluation refs, applicable population/scope, applicability diagnostics, probability (nullable), calibration_status (CALIBRATED/UNCALIBRATED/OUT_OF_SCOPE), model configuration, uncertainty limitations and trace IDs. Example fallback: probability=null, calibration_status=UNCALIBRATED, report evidence/logic/policy diagnostics separately.

If suitable labelled data are unavailable, continue using verified categorical findings and clearly marked uncalibrated diagnostics. Implement the evaluation pipeline but do not invent confidence percentages. High estimated probability cannot override mandatory verification or policy failures.

### Acceptance

Verify grouped splits, leakage prevention, feature reproducibility, target clarity, missingness, calibration artifacts and version applicability. Compare Brier/ECE/NLL and reliability curves on untouched cases, with documented uncertainty and baseline comparisons. Check numerical confidence suppressed when data/validation/scope inadequate. Minimum sample size and acceptable calibration/error thresholds must be established before evaluation. No trained estimator or achieved performance is claimed here.

## DG-13 — Self-auditing

**Question:** How should Titanox independently audit its own decisions using previous verification mechanisms?

**Selected methodology:** Independent Evidence-Grounded Self-Audit (IEGSA).

### Research and adaptations

| Research or product | Adopt |
|---|---|
| SelfCheckGPT, EMNLP 2023, https://aclanthology.org/2023.emnlp-main.557/ | Sampling inconsistency as a suspicious-claim signal |
| Chain-of-Verification, Findings ACL 2024, https://aclanthology.org/2024.findings-acl.212/ | Explicit verification questions and independent verification passes |
| CRITIC, ICLR 2024 | Tool-grounded feedback and targeted correction; https://arxiv.org/abs/2305.11738 |
| Large Language Models Cannot Self-Correct Reasoning Yet, ICLR 2024, https://arxiv.org/abs/2310.01798 | Avoid unaided LLM self-correction as proof |
| When Can LLMs Actually Correct Their Own Mistakes?, TACL 2024, https://aclanthology.org/2024.tacl-1.78/ | Reliable external/deterministic feedback for corrections |
| Amazon ARc, Arize Phoenix, Palantir AIP | Formal findings, execution traces, review and operational decision governance |

Reuse the Phase 2 verification services rather than building duplicate checkers or five autonomous agents. Independence is procedural and data-flow separation from the generator, not a guarantee that neural model errors are statistically independent. Different prompts or eligible models can reduce some shared failure modes but do not replace deterministic checks or grounding.

### Architecture

```mermaid
flowchart TD
  C[DG-01 candidate UNVERIFIED] --> S[Freeze candidate revision and input snapshot]
  S --> O[Mandatory templates and supplemental audit obligations]
  O --> V[Independent audit controller]
  V --> P[DG-02 and DG-05 provenance and evidence-use checks]
  V --> E[DG-08 grounding and opposition search]
  V --> F[DG-06 conflict and DG-07 missing information]
  V --> L[DG-09 logic and DG-10 policy]
  P --> A[Structured audit findings]
  E --> A
  F --> A
  L --> A
  A --> B{Blocking defects?}
  B -->|Repairable and within budget| R[Targeted repair and new immutable revision]
  R --> S
  B -->|Resolved| K[Audit completion for exact revision]
  B -->|Unresolved or exhausted| D[Defer escalate or abstain]
  K --> G[DG-12 and DG-14]
```

### Audit protocol

1. Freeze original request, decision criteria, candidate revision and material claims, source/graph/rule snapshots, assumptions and actual DG-04/05 execution records. A generator cannot modify the audited revision or grant release authority.
2. Enumerate every material claim, required policy/prerequisite, derivation and audit invariant into a versioned proof-obligation set. Use mandatory application-owned templates plus supplemental LLM proposals. The LLM cannot remove, waive or mark mandatory obligations passed. Detect omitted material claims and unsupported scope/coverage assertions.
3. Dispatch checks through existing typed FSM and verified component interfaces. Retrieve original regions and independently search selected sources for refutations/exceptions rather than trust only generator citations. Re-execute deterministic operations when required. Check formalization fidelity separately from solver results; compare actual trace with stated justification. Reuse existing verified artifacts only when identical input snapshot, method/version and applicable scope match and evidence integrity is established; record reuse rather than claim a fresh execution.
4. Record result per obligation (pass, fail, unresolved, not applicable with evidence, or execution failure), severity/materiality, affected claim/rule/source, check and trace IDs, and corrective action. Failed mandatory check blocks the affected substantive recommendation. A completed audit can legitimately conclude that a candidate is not releasable.
5. Repair the responsible component using typed feedback. Re-audit revised artifacts and all affected dependent obligations, including newly introduced claims and rules; final audit and trust/calibration must refer to exactly the candidate revision being released.
6. Terminate on all required obligations resolved, need for user/human input, no safe repair, repeated/no-progress state, cancellation or exhausted resource budget. Retain failed attempts, superseded candidates, actual operations and diagnostics.

### Defects and repair routing

| Finding | Corrective action |
|---|---|
| PROVENANCE_INVALID | Resolve source/version/region; reject fabricated/out-of-scope ID |
| UNSUPPORTED_CLAIM | Targeted retrieval, re-extract, revise or remove only when scope remains honest |
| MATERIAL_CONFLICT | Apply established scope/precedence or investigate; otherwise escalate |
| MISSING_PREREQUISITE | Retrieve evidence or targeted clarification |
| FORMALIZATION_ERROR | Re-formalize and independently ground |
| LOGICAL_INVALIDITY | Re-execute/revise inference or candidate |
| POLICY_VIOLATION | Propose compliant alternative or supported rejection; never rewrite policy to pass |
| TRACE_INCOMPLETE | Recover actual record if available; never fabricate missing events |
| VERIFIER_FAILURE | Bounded retry, defer or escalate |

These are observed defect categories, not automatically proven root causes. Post-outcome error attribution is reserved for later phase design. Repairs cannot silently weaken mandatory policy conditions, scope or evidence requirements to produce an apparent pass.

### Shared correction budget

For D_i and snapshot K_i, F_i=Audit(D_i,K_i); if justified, D_(i+1)=Repair(D_i,F_i,K_i). Every correction creates a new immutable revision and triggers appropriate re-audit. Initial maximum **2 corrective verification rounds total per decision**, shared with DG-06–10. Do not multiply this by adding separate Phase 3 loops. Keep DG-01 bounded per-stage provider attempts, all within a global budget for inference, retrieval, sampling, solver, time and cost. Count actual attempts, detect repeated states and return typed unresolved findings when exhausted. Corrections must not fabricate proof or retroactively change earlier records.

### Contract

```json
{
  "audit_id": "AUD-001",
  "decision_id": "DEC-001",
  "candidate_revision": 2,
  "snapshot_id": "SNAP-002",
  "audit_status": "NEEDS_INFORMATION",
  "obligations_total": 7,
  "obligations_passed": 6,
  "findings": [{
    "type": "MISSING_PREREQUISITE",
    "severity": "BLOCKING",
    "affected_rule": "R-002",
    "evidence_ids": ["E-002"],
    "recommended_action": "ASK_USER"
  }],
  "correction_rounds": 1,
  "release_eligible": false,
  "execution_authorized": false
}
```

SelfAuditReport includes obligation IDs and results, exact candidate/snapshot/version identifiers, workspace/run ownership, actual check and trace references, searched scope, defects, repair history, resource state, status, applicability and release-gate input. Only application-owned logic can compute release eligibility. Persist mandatory audit events durably in the existing SQLite ledger and evidence graph, with deletion/audit-gap behavior from Phase 1. Technical Inspector must display actual findings, not generated fictional reasoning.

### Acceptance

Inject evidence ID, unsupported claim, extraction, arithmetic, formalization, logical, policy, conflict, missing-information, stale-snapshot and trace defects. Measure detection precision/recall/F1, correction success, new-defect rate, false repair/approval, audit completeness, repeated-state and budget termination, latency and cost. Test generator inability to waive checks, preservation of prior revisions, dependent re-audit after repair, and safe failure when a mandatory verifier is unavailable. Compare against LLM self-critique and Phase 1–2 alone.

## DG-14 — Decision abstention and release

**Question:** How should Titanox determine when to answer, defer, reject or escalate?

**Selected methodology:** Risk-Controlled Selective Decision Making (RCSDM).

### Research and adaptations

| Research | Adopt |
|---|---|
| Selective Classification for Deep Neural Networks, NeurIPS 2017, https://arxiv.org/abs/1705.08500 | Risk–coverage trade-off and reject option |
| SelectiveNet, ICML 2019, https://proceedings.mlr.press/v97/geifman19a.html | Explicit acceptance/rejection mechanism |
| Conformal Language Modeling, ICLR 2024, https://research.google/pubs/conformal-language-modeling/ | Calibrated candidate generation/stopping principles |
| Conformal Risk Control, ICLR 2024, https://research.google/pubs/conformal-risk-control/ | Control suitable bounded monotone expected losses under assumptions |
| Learn Then Test, https://arxiv.org/abs/2110.01052 | Held-out statistical validation of release thresholds |
| Know Your Limits, TACL 2025, https://aclanthology.org/2025.tacl-1.26/ | Abstention taxonomy and evaluation |
| AbstentionBench, NeurIPS 2025 | Ambiguous, outdated and unanswerable cases; re-resolve exact benchmark paper/repository before use |

Select a deterministic release controller rather than letting the candidate LLM set the release status or rely on self-reported confidence. A substantive rejection of the proposed action requires proof just as an approval does. Separate recommendation content from release mode in the canonical data model; REJECT is a supported advisory recommendation type rather than evidence of model abstention.

### Release architecture

```mermaid
flowchart TD
  C[Final candidate revision plus verification audit and trust reports] --> I[Gate 1: audit integrity and snapshot match]
  I -->|Pass| E[Gate 2: material grounding and opposition coverage]
  E -->|Pass| L[Gate 3: logic policy and applicable prerequisites]
  L -->|Pass| R[Gate 4: calibrated risk policy and human review rules]
  R -->|Pass| A[Eligible substantive advisory answer or supported rejection]
  I -->|Block| B[Typed blocker routing]
  E -->|Block| B
  L -->|Block| B
  R -->|Block| B
  B --> D[Repair investigate clarify conditional answer or defer]
  B --> H[Escalate or abstain]
  A --> O[DecisionReleaseReport and complete audit]
  D --> O
  H --> O
```

For Gate 1, require actual mandatory audit records, snapshot/version match and explicit completion results; unavailable required record is not a pass. Gate 2 requires accepted grounding paths for every material claim of the proposed answer, active opposition/exception search and materiality checks. Gate 3 requires justified logic and applicable policy constraints. A violation blocks recommendation to perform the prohibited action, but may support an independently audited rejection or alternative. Gate 4 uses applicable calibrated reliability, validated release policy, impact/risk context and any human-authority requirements. Probability never overrides Gates 1–3.

Conditional answers require a separately checked limited set of claims, explicitly stated conditions and no suggestion that unresolved final authorization has been granted. Do not use conditional language to disguise an unsupported recommendation. All releases are advisory; external execution remains disabled.

### Routes

| State/route | Conditions |
|---|---|
| ANSWER | Substantive recommendation justified and applicable release policy permits |
| CONDITIONAL_ANSWER | Limited source-backed conclusion with explicit unresolved conditions |
| DEFER | More information or investigation can resolve a blocker; ask focused question where useful |
| REJECT | Supported advisory recommendation against a demonstrably unsuitable or noncompliant action |
| ESCALATE | Human authority, interpretation, conflict resolution or review required |
| ABSTAIN | Reliable substantive recommendation cannot be established within scope and budget |
| INVESTIGATE / REPAIR | Internal bounded transition, not a final user-facing approval |

If no applicable calibration exists, explicitly mark UNCALIBRATED and use restricted release policy: allow properly audited source-relative factual/deterministic findings where justified, with limitations; withhold high-risk definitive recommendations requiring validated reliability thresholds. Do not infer a general right to release from lack of calibration. Domain-specific risk tolerance, human-review categories and restricted fallback scope are pending design/validation. Missing evidence never defaults to false, and expired budgets do not authorize forced answers.

### Statistical selective release

Let g(x) be 1 if all mandatory release gates for the substantive answer pass, otherwise 0. For applicable calibrated score s(x) and threshold tau, a_tau(x)=g(x)*1[s(x)>=tau].

Coverage(tau)=sum_i a_tau(x_i)/N.
SelectiveRisk(tau)=sum_i a_tau(x_i)*(1-y_i)/sum_i a_tau(x_i).
If zero substantive decisions are released, selective risk is undefined, not zero. Report overall coverage and gate-pass conditional coverage separately where useful.

Choose threshold to maximize coverage subject to a validated upper bound on the relevant risk, U_risk(tau)<=alpha. Alpha and statistical confidence level are policy choices to specify before testing, not assumed 80% or any other arbitrary confidence threshold. For a fixed threshold under justified independent/exchangeable sampling assumptions, an appropriate one-sided binomial bound (e.g. Clopper–Pearson) can estimate conditional error risk; document assumptions, sample sizes, accepted cases and errors. When selecting among thresholds on the same data, use valid multiplicity control, Learn Then Test or separate selection and validation sets. Grouped/correlated source cases require a suitable group-aware procedure; do not apply naive independent-case guarantees. Report uncertainty and risk–coverage curves on untouched evaluation data.

Standard Conformal Risk Control bounds expected losses under its stated assumptions and does not automatically bound conditional error among released decisions. Use it only for a justified compatible loss and calibration design. If no threshold meets tolerance, no substantive release under that statistical policy; never relax tolerance silently. Revalidate under model/configuration/domain/population changes. Guarantees are conditional on evaluated populations and assumptions, not individual correctness guarantees.

### Contract

```json
{
  "decision_id": "DEC-001",
  "candidate_revision": 2,
  "snapshot_id": "SNAP-002",
  "release_status": "DEFER",
  "decision_status": "INDETERMINATE",
  "mandatory_gates_passed": false,
  "confidence_probability": null,
  "calibration_status": "UNCALIBRATED",
  "blocking_findings": ["MISSING_PREREQUISITE"],
  "required_information": ["management_approval_record"],
  "execution_authorized": false
}
```

DecisionReleaseReport also records separate release mode/recommendation type, gate-specific results and obligation refs, confidence applicability, risk policy and calibration versions, thresholds and scope where applicable, permitted next step, review requirements, user-visible limitations, audit/trace IDs and workspace/run ownership. Rejection example: when known budget is insufficient, independently justified rejection can be released; when budget is unknown, defer or abstain instead of claiming insufficiency.

### Acceptance

Measure selective risk–coverage, false acceptance (unsupported/invalid/noncompliant releases), appropriate abstention/rejection, unnecessary abstention, correct clarification/escalation, conditional-answer fidelity and user-facing limitation accuracy. Test high confidence with failed mandatory gates, unavailable calibrator, out-of-scope provider/domain, insufficient risk-validation sample, zero coverage, unsupported inference, material conflict, authorization required, timeouts and restricted fallback. Compare always-answer, arbitrary confidence threshold, LLM self-assessed abstention, and deterministic-gate/validated-risk controller. No threshold, guarantee or empirical result claimed yet.

---

# Integrated Phase 1–3 architecture

```mermaid
flowchart TD
  Q[User request and supplied case sources] --> P[Phase 1: DG-01 to DG-05 candidate evidence graph provenance trace]
  P --> V[Phase 2: DG-06 to DG-10 verification]
  V --> U[DG-11 four-channel trust profile]
  U --> A[DG-13 independent self-audit of exact candidate]
  A --> B{Repairable blocker and budget?}
  B -->|Yes| P
  B -->|No or resolved| F[Final revision and audit findings]
  F --> C[DG-12 calibrated reliability if applicable]
  C --> R[DG-14 deterministic release gate]
  R --> O[Advisory answer conditional answer supported rejection]
  R --> X[Defer clarify escalate abstain]
  O --> L[Versioned decision and audit record]
  X --> L
  L --> N[Later outcome evaluation and feedback phases]
```

Logical dependencies are not rigid objective-number order. In particular, DG-13 final audit findings feed DG-12, and all release signals must refer to the same candidate revision and snapshot. After any repair, recompute affected verification, uncertainty, audit and confidence artifacts; do not reuse stale pass results. Uncertainty sampling, correction and evidence retrieval operate through the same bounded typed FSM. The later feedback phase may update evaluated model artifacts only through its own validated learning gates.

## Shared engineering configuration

| Component | Selection |
|---|---|
| Neural provider | Existing local-first Ollama / authorized Groq / Gemini gateway |
| Neural uncertainty | Structured semantic clustering + existing local NLI candidate; 5 samples initially, max 10 when justified |
| Evidential uncertainty | DG-02–08 proof obligations and source-relative diagnostics |
| Logic and context sensitivity | DG-09/10 typed interpreter and Z3 countermodels |
| Reliability model | Regularized scikit-learn logistic regression; raw baseline and sigmoid/isotonic evaluation |
| Risk estimation | NumPy/SciPy and appropriate held-out statistical tests; no fixed threshold before validation |
| Self-audit | Mandatory proof-obligation templates, targeted independent checks, immutable revisions |
| Release | Deterministic gates and typed routes, no LLM override |
| Persistence | Existing SQLite graph/event ledger, audit hashes and versioned artifacts |
| Visualization | Existing Technical Inspector, actual per-channel and audit findings |
| Workflow | Existing typed FSM; shared maximum 2 corrective rounds initially, global budgets apply |
| Privacy | Existing true offline/no telemetry and explicitly authorized cloud policies |
| Numerical confidence fallback | UNCALIBRATED; no fabricated probability |
| Authorization | Advisory only; execution_authorized=false |

## Integrated example (illustrative, not measured)

Purchase 35 replacement laptops at INR 60,000 per unit = INR 2.1M, available budget INR 2.5M; supplied procurement policy requires management approval strictly above INR 2M. The candidate recommends the revised quantity subject to approval. Example 4:1 sampling split yields 0.722 bits; 6/7 proof obligations grounded; budget established, eligibility unknown because approval not established. DG-13 records the missing approval prerequisite as blocking for unconditional approval. Without applicable calibrated probability, DG-14 returns DEFER with a request for the approval record, while communicating supported cost and budget findings. Neither lack of evidence nor a hypothetical countermodel proves management denied approval.

## Phase 3 evaluation and acceptance

| Objective | Primary evaluation |
|---|---|
| DG-11 | Semantic clustering, cause identification, AUROC/AUPRC for error detection, evidence/gap and countermodel sensitivity |
| DG-12 | Grouped held-out Brier, ECE, NLL, reliability diagrams, applicability and subgroup checks |
| DG-13 | Injected-defect detection F1, correction success/false repair, audit completeness, re-audit and resource termination |
| DG-14 | Risk–coverage, false acceptance, appropriate/unnecessary abstention, escalation, supported rejection, conditional-answer correctness |

Compare B1 direct LLM, B2 standard RAG, B3 LLM self-critique, B4 Titanox Phase 1–2, B5 Titanox Phase 1–3 under documented comparable conditions. Also ablate semantic sampling, learned calibration and audit correction when feasible. Use source-grouped held-out cases from the required two unrelated domains and six formats, plus public benchmark-inspired tasks after access/license verification. Establish target metrics, sample adequacy, confidence intervals and budgets before running the evaluation. No measured performance is implied.

Mandatory tests:
- Consistent but incorrect LLM output; paraphrases grouped correctly; ambiguity changes decision.
- Strong aggregate evidence coverage hides a mandatory gap; correct formal proof built on incorrect extraction.
- Model claims high confidence despite verified violation; failed audit cannot be overridden.
- Injected arithmetic/logical defect; repair introduces new unsupported claim; stale candidate revision cannot inherit pass.
- Shared repair limit reached, no progress, cancellation, verifier or provider failure, offline no external requests.
- Grouped calibration on unseen case families; no future outcome leakage; model/domain out of scope, no applicable calibration.
- Supported rejection versus abstention due to missing facts; conditional answer accurately exposes limitations.
- Risk threshold selection accounts for multiple comparisons/dependence; zero released cases gives undefined selective risk.
- Audit records actual events, snapshots and dependencies; no fabricated percentage or private chain-of-thought claim.

## Design checkpoint — Phases 1–3

**Current discussion scope:** DG-01–14 recorded with user-selected design direction: Phase 1 (5/5), Phase 2 (5/5), Phase 3 (4/4). 14/19 conversational design items (73.68%); remaining DG-15–19 are not designed or recorded at this checkpoint. This is documentation progress only, not formal OBJ approval or implementation progress.

**Consolidation decisions:** preserve stable objective IDs; keep release mode separate from advisory recommendation type; distinguish procedural independence from statistical independence; empirical semantic entropy from likelihood-weighted estimators; confidence calibration from risk-threshold validation; one shared correction budget and final revision/snapshot consistency. These clarify the approved direction without silently changing the repository's canonical requirements.

**Pending:** independent research/architecture review; source/metadata/license verification (especially recent papers); hardware/resource/cost checks; labels, calibration scope and sample adequacy; pre-specified statistical loss/risk tolerances and human-review policy; canonical contract integration and actual benchmarks. Existing earlier phase documents, code, ADRs and planning ledger remain unchanged. No deployment, spending, new implementation tickets or external actions authorized by this documentation checkpoint.

---

