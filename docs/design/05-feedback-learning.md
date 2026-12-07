# Phase 5 — Feedback and continuous improvement

> **Fresh-start note (8 December 2026):** Descriptions of “existing” packages, adapters, pipelines or tests inside the retained 2026 methodology discussion refer to the archived legacy proposal/prototype, **not to current implementation on `main`**. The active project intentionally has no app code; these methods are candidates pending independent review, feasibility tests, and approval. See [fresh-start manifest](../fresh-start.md).

> **Working design, not independently approved architecture.** DG-17–19.

## Phase 5 — Feedback and continuous improvement

**Purpose:** Learn from verified outcomes without conflating forecast accuracy with original decision justification. A good outcome does not prove the original decision was sound, and an unfavorable outcome does not establish that the original decision was unsound.

## DG-17 — Outcome verification

**Objective:** Compare frozen predictions with verified actual outcomes and independently assess ex-ante decision quality.

**Selected methodology:** Verified Outcome Comparison (VOC), with a Verified-Outcome Gate.

### Research and adaptation

| Reference | Adopt |
|---|---|
| ForecastBench (ICLR 2025), https://arxiv.org/abs/2409.19839 | Freeze forecasts before future events, score after resolution |
| Metaculus, https://www.metaculus.com/question-writing/ | Predefined resolution criteria, unresolvable and ambiguous cases |
| Gneiting and Raftery, Strictly Proper Scoring Rules (JASA 2007), https://doi.org/10.1198/016214506000001437 | Proper evaluation of probabilistic forecasts |
| Baron and Hershey, Outcome Bias in Decision Evaluation (1988), https://pubmed.ncbi.nlm.nih.gov/3367280/ | Avoid hindsight/outcome bias in original decision assessment |

### Architecture

```mermaid
flowchart TD
  P[DG-15 frozen prediction and DG-16 audit] --> M[Action and condition matching]
  U[Reported outcome and supplied artifacts] --> I[DG-02/03 outcome provenance]
  I --> G[Verified-Outcome Gate DG-06/07/08/09]
  G --> M
  M --> C[Comparable resolved outcome scoring]
  P --> E[Ex-ante decision quality review]
  C --> R[OutcomeVerificationReport]
  E --> R
  R --> A[DG-18 attribution and DG-19 eligibility]
```

1. Accept reported outcome as REPORTED, not automatically true. Ingest authorized user feedback and outcome artifacts via existing six-format parser/provenance pipeline; link to correct decision/prediction revision and observation time. Record availability and actual action evidence. Do not treat satisfaction ratings as verified fact labels.
2. Verify source integrity, scope, grounding, contradictory reports, missing data, relevant calculations and original resolution criteria using DG-02–09. Verification means established relative to provided records, not independent external authenticity. New observations are linked to original audit, not inserted retroactively in its snapshot.
3. Compare action identity, actual parameters/quantity/scope, conditions, outcome metric and units, observation horizon, resolution trigger, measurement definition and original resolution evidence requirements. A verified outcome can be noncomparable.
4. Score only resolved comparable outcomes according to original prediction specification, including predefined handling of changed conditions. Track excluded/unknown outcomes and reasons, no assumption that unresolved events are negative labels.
5. Assess original decision quality separately using frozen ex-ante evidence, policy and decision rubric, ideally with reviewer blinded to eventual outcome before retrospective analysis. Later information may reveal an earlier overlooked available source or a source error, but must be identified as such, never presented as originally available without proof.
6. Link verification and evaluation records to DG-18 diagnosis and DG-19 eligibility. An outcome mismatch may be a forecast error, changed conditions, different action or external event, not automatically a decision failure.

### Separate status dimensions

| Dimension | Example states |
|---|---|
| Report/grounding status | REPORTED, VERIFIED, PARTIALLY_VERIFIED, CONFLICTED, UNVERIFIED |
| Observation status | NOT_YET_OBSERVED, RESOLVED, UNRESOLVED |
| Comparability | MATCHED, ACTION_MISMATCH, CONDITION_MISMATCH, NOT_APPLICABLE, UNKNOWN |
| Forecast evaluation | SCORED, NOT_SCORABLE, PENDING |
| Ex-ante decision assessment | JUSTIFIED, UNJUSTIFIED, UNDETERMINED |

Store explicit diagnostics instead of one conflated status. Score independently resolvable outcome variables when allowed by the original criteria; no unsupported extrapolation from partial evidence. Missing or invalid resolution cannot become a training label.

### Mathematical comparison

For numeric point prediction y_hat, signed residual e=y_actual-y_hat, absolute error AE=|e|; MAE=mean AE and RMSE over comparable resolved cases with common metric/units. For binary forecast p and resolved y, Brier=(p-y)^2, log loss under valid probability conventions. For intervals, empirical coverage and width; assess conditional scenarios by applicability and consequence correctness, categorical outcomes by predefined criteria. Keep prediction errors distinct from DG-12 decision-confidence calibration. Report denominator, resolution coverage and excluded cases, selection effects and uncertainty.

Example: frozen conditional procurement cost INR 2.1M for 35 laptops at quoted unit price/no extras. Actual invoice INR 2.2M is verified under supplied records. If action matches but price/charges changed, record INR 100k observed difference and CONDITION_MISMATCH; original conditional forecast score remains null under the stated comparison rule. If action and conditions match, investigate the numerical discrepancy and evidence consistency. If 50 laptops purchased, ACTION_MISMATCH. Do not assign original decision error from cost deviation alone.

| Ex-ante quality | Outcome | Interpretation |
|---|---|---|
| Justified | Favorable | Both acceptable under assessed criteria |
| Justified | Unfavorable | Investigate forecast uncertainty, changed conditions or external events |
| Unjustified | Favorable | Favorable result does not remove original defect |
| Unjustified | Unfavorable | Investigate internal and external causes |

### Contract

```json
{
  "outcome_verification_id": "OV-001",
  "decision_id": "DEC-001",
  "prediction_id": "PRED-001",
  "original_revision": 2,
  "expected_value": 2100000,
  "observed_value": 2200000,
  "unit": "INR",
  "verification_status": "VERIFIED",
  "comparability": {"action_matches": true, "conditions_match": false, "resolution_criteria_met": true},
  "observed_difference": 100000,
  "forecast_score": null,
  "outcome_evidence_ids": ["E-NEW-001"],
  "original_decision_quality": "JUSTIFIED",
  "attribution_status": "PENDING",
  "learning_eligible": false
}
```

OutcomeVerificationReport adds workspace/run/schema IDs, observation/receipt/verification times, exact original prediction/decision snapshot, supplied outcome evidence/version refs, actual-action and condition checks, metric definitions, resolution criteria status, review rubric and assessor/version, scoring diagnostics, exclusions and learning-target-specific eligibility input. Ex-ante label shown is illustrative, not inferred from outcome. All corrections/version changes append events.

### Acceptance

Reuse Docling/format parsers, SQLite graph/ledger, typed calculations and existing verification. Measure outcome grounding and comparability precision/recall/F1, exact scoring correctness, resolution coverage, original decision assessment quality, temporal integrity and false eligible labels. Tests: unsupported feedback, conflicting invoice, partial observation, horizon not reached, different action, condition mismatch, good outcome from unsound decision, bad outcome from justified decision, outcome leakage, unauthorized source. No actual forecast scores claimed.

## DG-18 — Error attribution

**Objective:** Identify supported underlying defects, responsible components/steps, propagation and alternative explanations without forcing a single root cause.

**Selected methodology:** Evidence-Grounded Failure Attribution (EGFA).

### Research and adaptation

| Reference | Adopt |
|---|---|
| Who&When (ICML 2025), https://proceedings.mlr.press/v267/zhang25cq.html | Identify responsible agent/component and failure step |
| Microsoft AgentRx, https://github.com/microsoft/AgentRx | Constraint synthesis, trajectory checks and critical-step failure taxonomy; exact 2026 publication metadata to recheck |
| Isolating Cause-Effect Chains (ICSE 2002), https://www.st.cs.uni-saarland.de/papers/icse2002/icse2002.pdf | Controlled intervention/replay to isolate computational differences |
| Halpern, Actual Causality, https://mitpress.mit.edu/9780262537131/actual-causality/ | Distinguish supported causal claims, hypotheses and shared responsibility |
| Rethinking Failure Attribution (2026 preprint), https://arxiv.org/abs/2603.25001 | Ambiguity, multiple contributing causes; recheck metadata |
| Who&When Pro (2026 preprint), https://arxiv.org/abs/2607.09996 | Challenging attribution cases; recheck metadata |

AgentRx is the principal architecture reference: constraints validate actual recorded execution and inform failure localization. Reuse Titanox trace, evidence dependencies and verification rather than reconstructing unobserved internal reasoning. An LLM proposes hypotheses but cannot establish root cause by assertion alone.

### Taxonomy

| Category | Meaning / responsible layer |
|---|---|
| INTENT_ERROR | Misunderstood objective/criteria, DG-01 |
| RETRIEVAL_ERROR | Relevant accessible evidence missed, DG-03 |
| EXTRACTION_ERROR | Source content extracted incorrectly, DG-02 |
| PROVENANCE_ERROR | Wrong source/version/locator, DG-02 |
| RELATIONSHIP_ERROR | Incorrect entity/relationship, DG-03 |
| GROUNDING_ERROR | Unsupported claim accepted, DG-08 |
| CONFLICT_ERROR | Contradiction missed or improperly resolved, DG-06 |
| MISSING_INFORMATION_ERROR | Required premise not identified, DG-07 |
| FORMALIZATION_ERROR | Incorrect symbolic translation, DG-09 |
| LOGICAL_ERROR | Invalid deduction or arithmetic, DG-09 |
| POLICY_ERROR | Wrong applicability, precedence, requirement or exception, DG-10 |
| UNCERTAINTY_ERROR | Important uncertainty overlooked, DG-11 |
| CALIBRATION_ERROR | Demonstrated calibration defect, DG-12 |
| SELF_AUDIT_ERROR | Mandatory defect not detected, DG-13 |
| RELEASE_ERROR | Incorrect substantive release or withholding, DG-14 |
| FORECAST_ERROR | Incorrect comparable forecast, DG-15 |
| EXTERNAL_CHANGE | Post-decision circumstance change |
| ACTION_DEVIATION | Different action implemented |
| OUTCOME_EVIDENCE_ERROR | Outcome records insufficient/incorrect, DG-17 |
| UNDETERMINED | Cause not established |

Differentiate decision, prediction, verification, release and external outcome failures. One unfavorable outcome or probabilistic error cannot establish systematic miscalibration. Multiple defects may coexist or be alternative explanations.

### Architecture and algorithm

```mermaid
flowchart TD
  F[Audit defect or verified discrepancy] --> S[Load original frozen decision snapshot]
  S --> I[Check recorded execution invariants]
  I --> D[Backward traverse actual derivation and event dependencies]
  D --> H[Generate typed candidate causes]
  H --> R[Isolated counterfactual replay]
  R --> V[Validate defect evidence and alternative explanations]
  V --> A[ErrorAttributionReport]
  A --> L[DG-19 target-specific learning eligibility]
```

- Preserve original inputs, selected sources, rules, exact artifact versions, recorded operations, forecast and disposition. Label later information and distinguish original accessible evidence from post-decision changes.
- Check application-owned invariants: grounded claims have source paths; applied rules match source and effective scope; all mandatory obligations checked; unresolved blockers prevent unconditional approval; actual forecast predates outcome; numeric confidence requires applicable calibration. Supplemental LLM-proposed constraints must be validated before use.
- Traverse actual proof/operation dependencies backward from failed claim/check/outcome. Identify earliest supported defect(s), downstream propagation and missed detection opportunities. A semantic graph path is not automatically a causal path. A correctly executing solver may consume a faulty translation; attribute translation versus execution separately.
- Generate bounded hypotheses using taxonomy, actual trace and known external conditions. Evaluate evidence for/against each, retain competing explanations.
- For deterministic computation D=f(x_1,...,x_n), substitute source-supported correction x_j* in an isolated replay and re-execute affected downstream dependencies under controlled configuration: D^(j)=f(x_1,...,x_j*,...,x_n). Compare failed obligation and decision. Record precise changes and unchanged controls, replay scope/version, unsupported steps and whether original state reproducible.
- A changed result supports dependency sensitivity within the replayed computation, not necessarily real-world actual causality. Redundant or interacting errors may require bounded joint interventions; failure to change result in one replay does not rule out contribution. Neural stochastic reruns require controlled repeated comparisons where budget permits; no claim of exact internal neural cause. Never modify historical decision artifacts during diagnosis.
- Report supported defect separately from supported contribution to outcome or recommendation failure. A verified external change need not imply internal defect. When trace/evidence insufficient, UNDETERMINED is valid.

Example: source threshold INR 2M incorrectly extracted as INR 3M; formal rule >3M correctly compiled from wrong intermediate; INR 2.1M purchase does not trigger approval; grounding/audit missed source mismatch; unconditional approval released. Replaying with verified 2M threshold triggers required approval; absent approval evidence makes compliance indeterminate. Earliest supported defect is extraction; missed grounding/self-audit and release can be contributing defects where actual records establish them; do not blame solver automatically.

### Attribution status and contract

Use SUPPORTED (recorded evidence establishes defect), CONTRIBUTORY (evidence supports contribution to specified failure), PLAUSIBLE (hypothesis insufficiently confirmed), EXTERNAL_CHANGE (relevant change established), UNDETERMINED. Do not manufacture a numeric probability of root cause. Record counterevidence and uncertainty.

```json
{
  "attribution_id": "ATTR-001",
  "decision_id": "DEC-001",
  "decision_revision": 2,
  "failure_type": "POLICY_RELEASE_FAILURE",
  "primary_cause": {
    "category": "EXTRACTION_ERROR",
    "component": "DG-02",
    "step_id": "I-EXTRACT-004",
    "status": "SUPPORTED",
    "evidence_ids": ["E-002"]
  },
  "contributing_causes": [{"category": "SELF_AUDIT_ERROR", "status": "CONTRIBUTORY", "component": "DG-13"}],
  "counterfactual_replay": {
    "original_threshold": 3000000,
    "corrected_threshold": 2000000,
    "compliance_result_changed": true
  },
  "recommended_learning_target": "POLICY_EXTRACTION",
  "automatic_activation": false
}
```

ErrorAttributionReport also includes original/observed snapshots, failure target, causal-claim scope, actual violated invariants, evidence/step/rule refs, ranked or unordered hypotheses with support/refutation, replay configuration and result, unresolved alternatives, diagnosis limitations, resource usage and eligibility recommendation. Primary cause nullable; never force one. Diagnostic recommendation does not grant authority to update policy/model.

### Acceptance

NetworkX dependency traversal, existing typed interpreter/Z3, local-first gateway for bounded hypotheses, SQLite event ledger and Pydantic. Evaluate AgentRx/Who&When-inspired and injected Titanox defect cases: component/category F1, step localization accuracy, false attribution rate, multiple-cause recall, replay validity, appropriate UNDETERMINED, time/cost. Test correct solver on wrong translation, missing original trace, stochastic replay, redundant defects, external change, action deviation and unsupported root-cause allegations. No universal causal attribution guarantee.

## DG-19 — Outcome-based learning

**Objective:** Safely improve future knowledge, component reliability, calibrated decision confidence and forecasts using verified feedback, while preserving privacy, scope, original audits and reversibility.

**Selected methodology:** Verified Feedback and Regression-Gated Learning (VFRL).

### Research and adaptation

| Reference | Adopt |
|---|---|
| Reflexion (NeurIPS 2023), https://arxiv.org/abs/2303.11366 | Textual experience without foundation-model weight changes |
| ExpeL (AAAI 2024), https://doi.org/10.1609/aaai.v38i17.29936 | Reusable validated lessons |
| Guo et al., On Calibration of Modern Neural Networks (ICML 2017), https://proceedings.mlr.press/v70/guo17a.html | Post-hoc reliability calibration |
| Adaptive Conformal Inference (NeurIPS 2021), https://arxiv.org/abs/2106.00170 | Optional adaptive interval monitoring under justified conditions |
| Selective Labels Problem (KDD 2017), https://doi.org/10.1145/3097983.3098066 | Outcomes observed selectively; avoid biased general claims |
| Hidden Technical Debt in ML Systems (NeurIPS 2015) | Hidden feedback loops and dependencies |
| CheckList (ACL 2020), https://aclanthology.org/2020.acl-main.442/ | Behavioral regression testing |
| ML Test Score (IEEE Big Data 2017), https://research.google/pubs/the-ml-test-score-a-rubric-for-ml-production-readiness-and-technical-debt-reduction/ | Evaluation and monitoring gates |
| MLflow Model Registry, https://mlflow.org/docs/latest/ml/model-registry/ | Versioned artifacts, active pointer, rollback |
| scikit-learn calibration, https://scikit-learn.org/stable/modules/calibration.html | Lightweight statistical predictor/calibrator |
| NIST AI RMF Manage, https://airc.nist.gov/airmf-resources/playbook/manage/ | Monitoring and controlled change management |
| NIST Adversarial ML Taxonomy, https://doi.org/10.6028/NIST.AI.100-2e2025 | Feedback/training poisoning risk |

Adopt MLflow-inspired lifecycle in SQLite and protected versioned model artifacts first; no MLflow server, unrestricted reinforcement learning or continuous foundation-model fine-tuning required.

### Architecture

```mermaid
flowchart TD
  V[DG-17 verified outcome and ex-ante labels] --> G[Feedback Eligibility Gate]
  A[DG-18 supported attribution] --> G
  G -->|Ineligible| Q[Quarantine and record reason]
  G -->|Eligible per target| T[Select learning target and authorized scope]
  T --> K[Candidate scoped corrective memory]
  T --> C[Candidate reliability/calibration model]
  T --> F[Candidate forecast/component improvement]
  K --> R[Independent regression and safety evaluation]
  C --> R
  F --> R
  R -->|Fail or insufficient evidence| N[Retain champion and record rejected update]
  R -->|Pass plus required approval| P[Versioned controlled activation]
  P --> M[Monitor and rollback if warranted]
  M --> U[Future decisions use applicable validated versions]
```

### Target-specific eligibility gate

Verification and comparability are necessary for a forecast label; an ex-ante decision-quality label requires independent rubric assessment, not favorable outcome; component correction requires supported defect diagnosis and source-backed correction. A case can qualify for one target and not another.

| Gate | Requirement |
|---|---|
| Evidence | Source-relative verified report and applicable resolution |
| Label/target | Correct distinct target and provenance; unsupported labels quarantined |
| Time | Pre-release features from frozen information cutoff; no future leakage |
| Workspace | Authorized scope and explicit data-use permission |
| Applicability | Relevant source/policy/domain/model versions |
| Deduplication | Unique feedback identity, repeated reports not amplified |
| Conflicts | Material contradictory feedback unresolved => no activation |
| Privacy | Retention, authorization, export/deletion and no unauthorized cross-workspace reuse |
| Attribution | Sufficiently supported diagnosis for targeted correction |
| Dataset | Sample adequacy and population suitability for statistical training/validation |

Quarantine failed/unverified/poisoning-suspect records; log reasons. No automatic learning from unsupported user text, arbitrary instructions, ratings or malicious source content. Enforce workspace and permissions at retrieval/training time, not merely in prompt. Avoid retaining deleted evidence in derived artifacts; invalidate/rebuild or retire affected models/lessons when required by retention policy.

### Four learning targets

1. **Corrective knowledge and experience:** Store verified structured lessons linked to source versions, case scope, diagnosed error and evidence. Retrieve only applicable lessons and re-ground against current sources. Case-specific by default; workspace-specific reuse where authorized and source applicable; general procedural improvements only after validation and authorization, no private case facts shared across users. A corrected threshold from one organization's policy is not a universal rule.
2. **Component reliability:** Track observed errors by parser/format, retrieval, entity resolution, formalization, grounding, logic, audit and release. Use documented denominators, label quality, relevant populations and uncertainty. May become DG-12 pre-release features when available at that time; single observations do not establish reliable rates. Fix component implementations only through separate authorized validated change workflow.
3. **Decision confidence:** Controlled batch training/recalibration of DG-12 predictor using verified ex-ante decision correctness y_i and actual pre-release feature vector x_i. Do not use future observed outcome success as y_i. Revalidate feature versions, missingness, scope, risk thresholds and independent splits. Compare against existing champion and simple baselines.
4. **Outcome forecast:** Train/update DG-15 optional forecast adapters from comparable verified outcome residuals e_i=Y_i-y_hat_i. Forecast and decision-reliability targets stay separate. Changes in supplier price may affect forecast model but do not imply logical verifier error.

Example corrective memory:
```json
{
  "lesson_id": "LESSON-001",
  "workspace_id": "WS-001",
  "component": "POLICY_EXTRACTION",
  "error_category": "EXTRACTION_ERROR",
  "original_value": 3000000,
  "corrected_value": 2000000,
  "source_version_id": "POLICY-001-V2",
  "evidence_ids": ["E-002"],
  "lesson_scope": "SOURCE_VERSION_SPECIFIC",
  "validation_status": "VERIFIED",
  "activation_status": "PENDING"
}
```

Verified lesson status is not active policy. Use explicit activation permission and revalidation on version changes; no silent source-policy rewrite.

### Statistical update, selection bias and evaluation

For logistic reliability model p_i=sigmoid(beta^T x_i+b), train challenger minimizing regularized binary cross-entropy:
L(beta)=-mean_i[y_i log p_i+(1-y_i)log(1-p_i)] + lambda*||beta||_2^2.
Use stable numerical implementation, version hyperparameters/feature schema/dataset manifest, separate training, calibration, risk-selection and independent test sets or justified grouped alternatives. Group by source/case family and chronological availability; no future features or near-duplicate leakage. Controlled batch updates rather than online update on every report; minimum sample adequacy and update frequency fixed before evaluation. Revalidate calibration and release policy after material change.

Selective feedback: record all original decisions, selection/release route, action taken, feedback availability, verified eligible labels and exclusions. Illustrative 200 requests (100 released, 50 deferred, 50 rejected), 30 outcomes reported, 22 verified eligible; observed 22 are not representative by default. Obtain independently adjudicated ex-ante labels including deferred/rejected cases when feasible. No broad improvement or causal treatment claim from selective labels. Optional propensity/selection corrections require justified assumptions, known selection mechanism/overlap and sensitivity analysis. Report missingness, representativeness and uncertainty; if inadequate, keep calibration UNCALIBRATED or retain applicable previous version.

### Champion–challenger activation

Maintain immutable versioned champion and challenger artifacts, exact dataset lineage, evaluation reports, policy/scope and active-version pointer. Test paired held-out cases, behavioral regressions (CheckList-inspired/pytest), mandatory safety invariants, calibration, risk and coverage. Compare intended target improvement plus noninferiority constraints. For example Delta_BS=BS(challenger)-BS(champion); require appropriate statistical upper bound U(Delta_BS)<=delta and U_risk(challenger)<=alpha, together with target improvement, minimum coverage and all mandatory invariants. Delta, alpha, confidence level, loss and statistical method pre-specified; group dependence/multiplicity addressed as in DG-12/14. A favorable point estimate is insufficient. No threshold relaxation after seeing test results. For repeated updates keep fresh evaluation data or valid sequential procedure; don't continually tune against one untouched test set.

If challenger fails, data insufficient, permission unavailable or critical regression detected, retain champion and record rejected candidate. If passes, activation only under explicitly authorized policy; atomically switch version pointer, ensure all affected artifacts/calibration compatible, preserve rollback version and prior decisions. Monitor drift, feedback quality, coverage and safety; rollback to previous still-applicable validated version (or disable confidence/restrict release if no valid version). Rollback must respect deletion obligations, not restore disallowed artifacts. No claim that a challenger is safe merely because it is new.

Never automatically rewrite user policy, weaken mandatory gates, fabricate confidence, cross-share private facts, retrain foundation-model weights, overwrite frozen predictions/audits, or apply unverified feedback. No automatic paid inference, external action, deployment or self-modifying code authority.

### Contract

```json
{
  "learning_update_id": "LU-001",
  "workspace_id": "WS-001",
  "source_outcome_ids": ["OV-001", "OV-002"],
  "attribution_ids": ["ATTR-001"],
  "learning_target": "CONFIDENCE_CALIBRATION",
  "champion_version": "confidence-v1",
  "challenger_version": "confidence-v2",
  "feedback_verification": "PASSED",
  "evaluation": {
    "calibration_status": "PENDING",
    "regression_status": "PENDING",
    "risk_validation_status": "PENDING"
  },
  "activation_status": "NOT_ACTIVATED",
  "rollback_version": "confidence-v1"
}
```

LearningUpdateReport includes target-specific eligible label IDs, scope/data-use authorization, source/policy/dataset and artifact hashes, feature/model/calibration/risk versions, split manifest, metrics and uncertainty, prespecified criteria, regression results, acceptance and activation authority, activation/rollback events, failure reasons and retention status. Preserve rejected updates as authorized metadata, not as active corrections. Registry stores artifacts in protected workspace storage with versioned SQLite pointers.

### Acceptance

Evaluate actual target improvements chronologically on held-out source groups: Brier/ECE/NLL, risk–coverage, forecast MAE/interval coverage, lesson grounding and transfer scope, component error rates, critical regression count, duplicate/conflicting/poisoned feedback rejection, activation and rollback correctness. Compare frozen no-learning baseline, naive outcome-as-label or uncontrolled memory baseline in sandbox only, and VFRL. Require no critical safety regressions in tested cases, sufficient independent data and predeclared thresholds. No learned improvement claimed until measured.

## Phase 5 integration

```mermaid
flowchart TD
  H[Historical UDAR and frozen prediction] --> O[Reported outcome and artifacts]
  O --> V[DG-17 verified-outcome gate]
  V --> C[Comparable forecast score and separate ex-ante review]
  C --> E[DG-18 supported failure attribution]
  C --> G[DG-19 eligibility per learning target]
  E --> G
  G --> R[Versioned candidate learning update]
  R --> T[Independent calibration regression and risk tests]
  T -->|Fail| Q[Retain current applicable version]
  T -->|Pass and authorized| A[Controlled activation]
  A --> M[Monitor and rollback]
  M --> F[Future decision runs]
  V --> L[Linked outcome/attribution/learning audit events]
  E --> L
  T --> L
  A --> L
```

Use existing Docling, parsers, verification engine, NumPy/SciPy, NetworkX, typed interpreter/Z3, shared gateway, SQLite scoped memory, scikit-learn, Pydantic, pytest and event ledger. Bounded isolated replay; no separate graph database, reinforcement-learning environment or autonomous self-modification framework. Learning workspace-specific by default, batch updates, minimum sample fixed before evaluation, source-grouped/chronological split, critical regression blocks activation, risk recalibration on material update, immutable versioned artifacts with controlled rollback.

---

