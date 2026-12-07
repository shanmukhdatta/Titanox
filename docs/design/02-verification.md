# Phase 2 — Verification and validation

> **Fresh-start note (8 December 2026):** Descriptions of “existing” packages, adapters, pipelines or tests inside the retained 2026 methodology discussion refer to the archived legacy proposal/prototype, **not to current implementation on `main`**. The active project intentionally has no app code; these methods are candidates pending independent review, feasibility tests, and approval. See [fresh-start manifest](../fresh-start.md).

> **Working design, not independently approved architecture.** DG-06–10.

## Phase 2 — Verification and validation

**Objective:** Verify grounding, conflicting information, missing prerequisites, logical entailment and applicable policies without confusing plausible neural output with proof.

**Principal reference:** Amazon Bedrock Automated Reasoning Checks (ARc), A Neurosymbolic Approach to Natural Language Formalization and Verification (2025 preprint), https://arxiv.org/abs/2511.09008. Adopt separation of natural-language policy compilation, statement formalization, validation and solver checks; do not depend on AWS runtime. Palantir AIP remains an enterprise architecture reference. Use one integrated verification engine, not five autonomous agents.

## DG-06 — Conflict detection

**Selected methodology:** Context-Aware Hybrid Conflict Detection (CHCD).

### Research and alternatives

| Research | Adaptation |
|---|---|
| ECON (EMNLP 2024), https://aclanthology.org/2024.emnlp-main.447/ | Separate evidence conflict detection from resolution; compare NLI and LLM approaches |
| Detect-Then-Resolve (2024), https://www.mdpi.com/2227-7390/12/15/2318 | Identify conflicting graph claims before truth inference |
| DocChecker (2026), https://doi.org/10.1145/3837105 | Property-graph alignment and typed contradiction predicates |
| ContextConflict (EMNLP 2026), https://aclanthology.org/2026.emnlp-main.918/ | Context, temporal, granularity, perspective and ambiguity distinctions |
| ConflictScore (EMNLP 2026), https://aclanthology.org/2026.emnlp-main.2589/ | Atomic claim comparison and conflict evaluation |

Recent publication metadata and links are provisional until reopened. Reject LLM-only arbitration, similarity-only contradiction detection and majority/recency as automatic truth criteria.

### Architecture and execution

```mermaid
flowchart TD
  G[Evidence graph and grounded/candidate propositions] --> B[Entity predicate time scope and qualifier alignment]
  B --> C[Comparable claim and rule candidates]
  C --> D[Deterministic numeric date Boolean checks]
  C --> N[Local NLI or bounded semantic escalation]
  C --> R[Graph relational invariants]
  C --> Z[SMT consistency of applicable rules]
  D --> M[Conflict classification and materiality]
  N --> M
  R --> M
  Z --> M
  M --> O[ConflictReport and graph nodes]
  O --> P[Explicit resolution or unresolved investigation]
```

Normalize claim C=(subject,predicate,object/value,time,scope,qualifiers), including units, precision/tolerance, cardinality, polarity, applicability and source versions. Group potentially comparable facts by indexed graph properties rather than blindly checking all pairs (naive O(n^2); blocking reduces typical work, not worst-case complexity).

For functional attributes, compare incompatible values only within overlapping context; distinguish unit equivalence, rounding, multi-valued attributes and temporal changes. Use semantic NLI for textual claims (entailment/contradiction/neutral); a model label is a signal, not proof. Initial local model candidate cross-encoder/nli-deberta-v3-base, https://huggingface.co/cross-encoder/nli-deberta-v3-base, via Transformers; verify language/domain coverage, license, thresholds and hardware. Escalate complex semantic cases through shared gateway subject to privacy. Use Z3 with tracked assertions for incompatible grounded rules; check joint applicability and explicit priority/exception semantics before declaring rule conflict. Do not reason from an inconsistent global classical knowledge base.

Example: budgets INR 2.5M and 3M for same department/date may conflict; INR 2M in a different period need not. Two jointly applicable rules requiring A and not-A may be inconsistent; establish actual overlapping applicability first.

Resolution: explicit supersession, scoped exception, established authority hierarchy or corrected extraction can resolve a conflict; preserve both sources and reason. Different contexts are not conflicts. Otherwise retain unresolved contradiction and block unqualified release if material. Recency or reputation alone is not proof.

`ConflictReport`: conflict_id, workspace/run IDs, type, claim/rule/evidence IDs, contextual overlap and comparison details, detectors/results, status (POTENTIAL/CONFIRMED/CONTEXT_DIFFERENCE/UNRESOLVED), materiality, resolution status and evidence/rule/trace references. Preserve conflict node and edges in PTEG.

Acceptance: precision/recall/F1, false-resolution rate, false conflict rate for temporal/scope differences, rule applicability, units, exceptions, unresolved and multi-hop cases. Measure on ECON/ContextConflict-style labelled cases and custom grounded policies. Compare deterministic-only and NLI-only baselines.

## DG-07 — Missing information detection

**Selected methodology:** Proof-Obligation-Driven Information Gap Analysis (POIGA).

### Research and alternatives

- ProofWriter (Findings ACL 2021), https://aclanthology.org/2021.findings-acl.317/ — proof generation and abduction of missing premises.
- Do I Have the Knowledge to Answer? (ACL 2023), https://aclanthology.org/2023.acl-long.576/ — distinguish missing facts, schema and KB coverage.
- Sufficient Context (ICLR 2025), https://research.google/pubs/sufficient-context-a-new-lens-on-retrieval-augmented-generation-systems/ — separate retrieval/context insufficiency from model failure.
- AsK (ACL Industry 2025), https://aclanthology.org/2025.acl-industry.63/ — aspect-aware clarification questions.
- Knowing What's Missing (Findings EACL 2026), https://aclanthology.org/2026.findings-eacl.217/ — reasoning-aware sufficiency assessment (metadata to recheck).

Adopt proof obligations and abductive candidate gaps, not LLM-only sufficiency self-rating. An abducted premise is a question/possible missing fact, not accepted evidence.

### Architecture

```mermaid
flowchart TD
  C[DecisionRequest and candidate] --> O[Material claims and policy proof obligations]
  O --> G[Inspect evidence graph and proof paths]
  G --> M[Backward reasoning and bounded countermodels]
  M --> P[Prioritize mandatory and decision-relevant gaps]
  P --> R{Resolution route}
  R -->|Retrievable| S[Targeted retrieval and grounding]
  S --> G
  R -->|User required| Q[Targeted clarification and continuation]
  R -->|Unavailable or exhausted| A[Conditional answer candidate or defer]
  P --> H[InformationGapReport]
```

Identify request ambiguity, missing case facts, absent policy coverage, missing inference prerequisites, and extraction/retrieval/interpretation failures separately. Generate obligations from material claims, decision criteria, applicable rule prerequisites, exception searches and trusted policy coverage expectations. Represent alternatives/AND-OR proof paths: missing one premise in a redundant alternative need not block a conclusion, but unresolved mandatory constraints do.

For obligations O(D), M(D)={o in O(D) | state(o)=UNKNOWN}; also handle conflicted and refuted obligations separately. Unknown is not false. Test materiality with feasible countermodels: if both candidate acceptance and its negation are consistent with known facts, examine differing unknown variables and alternate proof paths. Differing variables suggest gaps, not necessarily minimal sufficient sets. Use finite bounded backward chaining and countermodel calls. Satisfiability of hypothetical assignments does not establish real case facts.

Example eligibility requires within budget AND business necessity AND management approval. If first two established, approval missing, request the approval record; don't assume denial/grant. Prioritize mandatory/decision-changing gaps, retrievability, resolution coverage and user effort using deterministic ordering; no invented confidence weights. Targeted clarification generated by shared LLM Gateway, preserve request state and previously grounded facts when user responds.

`ProofObligation`: id, claim/rule_id, type, required predicate, dependency/alternative path IDs, status, materiality, source/scope, diagnostic refs.
`InformationGapReport`: gap_id, missing variable/criterion, required_by, affected claims, gap_type, state, materiality, retrievability, recommended action, clarification text and evidence requirement. Preserve unresolved coverage uncertainty even if all known variables are present.

Acceptance: critical-gap recall/precision, unnecessary clarification rate, question relevance and answerability, continuation preservation, valid alternate proof handling, materiality detection and abstention coverage. Compare required-fields baseline and LLM-only sufficiency judge. Evaluate ProofWriter-style examples and labelled policy cases.

## DG-08 — Evidence verification

**Selected methodology:** Multi-Stage Claim Grounding Verification (MCGV).

### Research and alternatives

| Research | Adaptation |
|---|---|
| FEVER (NAACL 2018), https://aclanthology.org/N18-1074/ | Supported/refuted/insufficient evidence verification |
| SciFact (EMNLP 2020), https://aclanthology.org/2020.emnlp-main.609/ | Evidence rationale/span verification |
| FEVEROUS (2021), https://aclanthology.org/2021.fever-1.1/ | Structured evidence and tables |
| ContractNLI (Findings EMNLP 2021), https://aclanthology.org/2021.findings-emnlp.164/ | Document-level entailment including contracts/exceptions |
| FActScore (EMNLP 2023), https://aclanthology.org/2023.emnlp-main.741/ | Atomic claim decomposition |
| RAGChecker (NeurIPS 2024), https://arxiv.org/abs/2408.08067 | Retrieval and generation diagnostic metrics |

Use a shared grounding service for ingestion candidates, rules, derived claims and final decision proof obligations. Reject citation presence, string similarity or a single LLM judge as sufficient proof.

### Five-layer verification

```mermaid
flowchart TD
  C[Candidate atomic claims or policy translations] --> V1[Provenance and region validation]
  V1 --> V2[Entity scope time qualifier alignment]
  V2 --> V3[Deterministic structured or exact checks]
  V3 --> V4[Semantic NLI and bounded multi-evidence LLM checks]
  V4 --> V5[Joint derivation and targeted opposition/exception search]
  V5 --> R[ClaimVerificationReport and graph grounding state]
```

1. Validate source ownership, version, locator and quotation; fabricated or out-of-scope IDs rejected. Integrity does not establish truth.
2. Match entity, scope, time, applicability, units and qualifiers; contextual mismatch prevents grounding.
3. Exact values, normalized dates, table cells, quotations, IDs and deterministic re-execution of arithmetic where possible.
4. Local NLI candidate from DG-06; bounded shared-gateway semantic verifier for complex evidence, constrained to supplied case sources. Retain rationale spans and diagnostics. Independent invocation does not guarantee independent errors. Thresholds must be calibrated/validated; material ambiguity or model disagreement remains unknown/requires review. No invented facts.
5. Multi-hop support through explicit joint premises and DG-09 derivations. Search selected sources for refutations, exceptions and qualifiers; log search coverage and exhaustion. A high similarity score is not entailment.

Four-state representation relative to examined case evidence:
S(c)=1 iff an accepted support path exists; R(c)=1 iff an accepted refutation path exists.
(S,R)=(1,0): SUPPORTED; (0,1): REFUTED; (1,1): CONFLICTED; (0,0): UNKNOWN.
Unknown includes insufficient evidence, unresolved extraction/translation ambiguity, incomplete search or verifier failure, with separate diagnostic reason. Never interpret SUPPORTED as absolute truth or proof no counterevidence exists. Keep candidates distinct from accepted facts/rules; do not feed unresolved contradictory premises into a classical proof as established truths.

Example threshold: a policy requires approval for purchases strictly above INR 2M. INR 3M activates requirement; exactly INR 2M does not activate this clause. The clause does not establish whether approval has occurred. Multi-hop quantity 35 x INR 60k = INR 2.1M, compared against INR 2.5M budget; record actual deterministic dependencies.

`ClaimVerificationReport`: claim_id, workspace/run IDs, support/refutation indicators, status, supporting/refuting evidence IDs, verification methods, exact region links, derivation IDs, opposition search status/coverage, limitations, event IDs. Distinguish source-relative support from independent real-world authentication.

Acceptance: macro-F1, grounding precision, evidence span recall, unsupported-claim acceptance rate, contradiction retention, multi-hop accuracy, policy boundary/exception and six-format provenance checks. FEVER/FEVEROUS/SciFact/ContractNLI-style tests plus own source-grouped benchmark; compare NLI-only, LLM-only and deterministic+semantic hybrid. No unqualified release of material ungrounded claims.

## DG-09 — Logical verification

**Selected methodology:** Solver-Grounded Logical Verification (SGLV).

### Research and alternatives

- Logic-LM (Findings EMNLP 2023), https://aclanthology.org/2023.findings-emnlp.248/ — LLM formalization with symbolic solver execution.
- LINC (EMNLP 2023), https://aclanthology.org/2023.emnlp-main.313/ — language-to-first-order logic separation.
- SymbCoT (ACL 2024), https://aclanthology.org/2024.acl-long.720/ — symbolic representation and step verification; its LLM components are not deterministic proof.
- ARc (2025 preprint), https://arxiv.org/abs/2511.09008 — SMT-based statement and policy verification.
- SymDiag (2026 preprint), https://arxiv.org/abs/2608.08786 — step-level diagnosis and counterexamples; verify preprint metadata before approval.

Keep Phase 1 typed interpreter plus Z3. Datalog/Prolog are useful references for relational/backward reasoning but adding another full engine is deferred; OWL reasoning is optional for semantic export. LLM-only reasoning cannot prove formal entailment.

### Architecture

```mermaid
flowchart TD
  G[Candidate facts and rules] --> F[Neural proposal of restricted typed AST]
  F --> V[Schema type scope and source grounding validation DG-08]
  V --> I[Trusted deterministic compiler and rule interpreter]
  I --> K[Consistent applicable grounded knowledge snapshot]
  K --> Z[Z3 entailment and consistency checks]
  Z --> O[LogicalVerificationReport and actual trace]
  Z --> X[Countermodels or tracked conflict cores]
  X --> M[DG-06 conflicts DG-07 gaps or bounded repair]
```

Use a declarative AST with allowlisted operators and typed variables. Never execute LLM-generated arbitrary Python or solver code. Initially support Boolean AND/OR/NOT, typed equality/comparisons, bounded arithmetic, dates, enums, implications, applicability, explicit exceptions/priorities. Normalize currency/unit semantics; exact decimal/rational or integer minor units, not unchecked floats. Prefer decidable quantifier-free fragments with explicit size/time limits. Unsupported, ambiguous or unfaithful translation is indeterminate. Validate semantic fidelity against source separately from syntax, type checking and solver correctness.

Example AST:
```json
{
  "rule_id": "R-002",
  "condition": {"operator": "GT", "left": {"variable": "purchase_amount"}, "right": {"value": 2000000, "unit": "INR"}},
  "consequence": {"variable": "management_approval_required", "operator": "EQ", "value": true},
  "source_evidence_id": "E-002"
}
```

### Formal verification semantics

Given consistent applicable grounded K and candidate C:
- If SAT(K)=UNSAT, report conflict; no classical inference from inconsistent premises.
- If SAT(K)=UNKNOWN or required check times out, return indeterminate.
- If SAT(K)=SAT and SAT(K AND NOT C)=UNSAT, C is ESTABLISHED.
- If SAT(K)=SAT and SAT(K AND C)=UNSAT, C is REFUTED.
- If both C and NOT C are satisfiable under K, C is UNKNOWN (not entailed).
- Preserve any unknown diagnostics; never label SAT alone as established. Only issue a definitive result from the required decisive checks and consistent grounded K.

Use tracked assertions, record scope and actual facts/rules included in K. A satisfying model for K AND NOT C is a counterexample to entailment, not an observed fact. Unsat cores can identify implicated assertions, not automatically minimal or a proof of natural-language fidelity. Optional supported proof production or dependency replay; record exact derivation/check trace and evidence dependencies (DG-04/05). Solver models should not invent case evidence.

Example: known purchase INR 3M plus rule > INR 2M implies approval required. It does not imply approval granted. If no grant record, a countermodel with grant=false is possible; request evidence rather than report actual denial.

`LogicalVerificationReport`: verification_id, claim_id, workspace/run/snapshot IDs, formalization version/status, solver/version, K consistency, claim/negation check results, status, premise/rule/step IDs, countermodel or conflict core where available, timeout/failure diagnostics.

Acceptance: logical accuracy, translation fidelity (separately), counterexample validity, unknown/conflict handling, replay, arithmetic/date boundaries, invalid syntax, unsupported theories and solver timeouts. ProofWriter/FOLIO-style tasks and source-grounded custom cases. Compare direct LLM, symbolic oracle with gold formalization, and full pipeline to isolate translation vs deduction errors.

References: https://microsoft.github.io/z3guide/ ; https://github.com/Z3Prover/z3 ; FOLIO https://arxiv.org/abs/2209.00840.

## DG-10 — Policy compliance

**Selected methodology:** Source-Grounded Policy Verification (SGPV).

### Research and product adaptation

| Reference | Adopt |
|---|---|
| Amazon ARc (2025 preprint), https://arxiv.org/abs/2511.09008 | Separate policy modeling, statement formalization, solver validation and diagnostic results |
| Cedar (OOPSLA 2024), https://arxiv.org/abs/2403.04651 | Explicit policy semantics and formal analyzability |
| How We Built Cedar (FSE 2024), https://arxiv.org/abs/2407.01688 | Verification-guided development and policy tests |
| Apple Prose2Policy (2026), https://machinelearning.apple.com/research/prose2policy | Validated natural-language-to-policy compilation; lint/test workflow |
| OPA, https://www.openpolicyagent.org/docs/policy-testing | Policy-as-code and automated policy testing |

Cedar and OPA primarily inspire policy engineering rather than replace the general advisory decision rule language. Titanox supports arbitrary supplied case policies within its supported formal fragment, not just access control. Do not assume AWS/Apple proprietary implementations or cloud dependencies.

### Two pipelines

```mermaid
flowchart TD
  subgraph Compile[Policy ingestion and compilation]
    S[Versioned supplied policy] --> E[Extract obligations prohibitions permissions exceptions]
    E --> A[Typed AST]
    A --> V[Grounding lint consistency and source-backed tests]
    V --> P[Versioned policy registry in shared graph/database]
    V --> U[Unresolved clauses remain visible]
  end
  subgraph Runtime[Per decision evaluation]
    C[Candidate decision] --> R[Retrieve scoped policies and exceptions]
    R --> B[Bind grounded case facts]
    B --> Z[Typed interpreter and Z3 checks]
    Z --> O[PolicyComplianceReport]
  end
  P --> R
  U --> R
  O --> G[Downstream release gate]
```

Compile: extract clauses and applicability, normalize typed AST, preserve exact source regions, validate translation and types, detect conflicts, generate boundary and regression tests with source-backed/human-confirmed oracles. A model generating both a rule and its expected tests is not independent validation. Keep unsupported clauses visible; they can block compliance. Store versioned policy records, preserve past snapshots, do not silently activate new policies or revisions. Confirm approval/activation workflow before implementation.

`PolicyRule`: rule_id, policy/version IDs, evidence region IDs, rule_type (obligation/prohibition/permission/constraint), scope, condition AST, requirement AST, exceptions, explicit priority/authority basis, effective period, grounding and activation status, validation tests. Priority and exceptions only when supported by supplied sources; unresolved priority remains conflict/indeterminate.

Runtime: retrieve applicable and potentially applicable policies plus exceptions; verify coverage, bind grounded case facts; determine applicability separately from requirement; evaluate with DG-09. Missing prohibition is not permission. A policy check never authorizes an actual action.

For obligation R_i: phi_i(x) -> psi_i(x), violation V_i = phi_i AND NOT psi_i. Under consistent K, K entails V_i means violated; K entails NOT V_i rules out that violation, but distinguish satisfied applicable requirement from proven inapplicability. Both possibilities feasible means indeterminate. Explicit permissions, prohibitions, exceptions and priorities require dedicated semantics, not indiscriminate implication translation.

Per-rule states: SATISFIED (applicable and required condition established), VIOLATED (applicable and violation established), NOT_APPLICABLE (applicability established false), INDETERMINATE (unknown facts/coverage/translation/solver), CONFLICTED (material inconsistent facts/rules). NOT_APPLICABLE is applicability metadata, not an extra truth value contradicting IDEA's four core check results. Aggregate preserves every result and coverage limit; known violation remains visible even when other checks conflict/are unknown. No global compliant status unless all material applicable requirements and policy coverage obligations established; report compliance relative to explicitly examined policy snapshot only.

Example boundary tests for > INR 2M: INR 1,999,999 and 2,000,000 not triggered by this rule; INR 2,000,001 triggered; amount unknown indeterminate. Purchase INR 2.1M with INR 2.5M budget passes budget condition, but absent manager approval record makes approval compliance indeterminate. Conditional recommendation may seek approval; no actual approval or execution.

```json
{
  "decision_id": "DEC-001",
  "policy_snapshot_id": "PS-001",
  "checks": [
    {"rule_id": "R-001", "status": "SATISFIED", "evidence_ids": ["E-001", "E-003", "E-004"]},
    {"rule_id": "R-002", "status": "INDETERMINATE", "missing_variables": ["management_approval"]}
  ],
  "overall_status": "INDETERMINATE",
  "unresolved_conflicts": [],
  "recommended_next_step": "REQUEST_APPROVAL_RECORD",
  "execution_authorized": false
}
```

Full PolicyComplianceReport adds workspace/run, policy scope/coverage, rule applicability, evidence/derivation references, rule versions, diagnostics and event IDs. Acceptance: per-rule correctness, boundary accuracy, false compliance rate, policy coverage, priority/exception cases, missing facts, inconsistent policies, revisions and translation errors. Gold expected results from source-backed tests, not generated solely by compiler. Compare LLM-only policy judge against typed/solver checks.

---

# Integrated Phase 1–2 architecture and engineering parameters

## Single system, shared services

```mermaid
flowchart TD
  U[Chat request] --> Q[DG-01 typed request]
  S[Supplied case sources] --> P[DG-02 versioned provenance]
  P --> X[Candidate facts rules relations]
  X --> G[DG-03 operational evidence graph]
  Q --> R[Hybrid graph retrieval]
  G --> R
  R --> C[DG-01 candidate UNVERIFIED]
  subgraph Verification[Phase 2 shared verification engine]
    E[DG-08 grounding and opposition search] --> F[DG-06 context conflict detection]
    F --> M[DG-07 proof obligations and missing information]
    M --> L[DG-09 logical verification]
    L --> K[DG-10 policy compliance]
    K --> A[Aggregate verification findings]
    L --> M
    K --> F
  end
  X --> E
  C --> E
  E --> G
  A --> B{Bounded verification controller}
  B -->|Retrieve or repair| R
  B -->|Clarify or defer| U
  B -->|Proceed with findings| Z[Later self-audit confidence and advisory release]
  R -.-> T[DG-04 event ledger and DG-05 dependencies]
  C -.-> T
  E -.-> T
  L -.-> T
  K -.-> T
  T --> Z
```

This depicts logical dependencies, not unbounded runtime loops. The typed FSM enforces finite budgets, cancellation, versioned transitions and recovery. DG-08 grounding precedes using facts/rules as established; DG-06/07/09/10 can call it and one another through typed bounded transitions, not recursively without a budget. The candidate remains UNVERIFIED until the downstream release gate establishes required checks. Verification report is not permission to execute. No GNN training, second graph store, separate multi-agent orchestrator or unrestricted code execution in initial design.

| Layer | Initial selection |
|---|---|
| Neural | Ollama local Qwen candidate; Groq/Gemini authorized fallback; shared gateway |
| Specialized local NLI | DeBERTa-v3-base NLI candidate, Transformers; ONNX optimization only if useful |
| Documents/provenance | Docling + format-specific parsing, W3C PROV/Web Annotation concepts |
| Persistent state | SQLite, versioned records, FTS5, canonical event ledger |
| Graph | NetworkX MultiDiGraph rebuildable scoped snapshot |
| Retrieval | Local embeddings + BM25 + graph traversal + RRF, explicit opposition/policy search |
| Formal representation | Restricted typed AST, Pydantic validation |
| Symbolic | Deterministic Python + typed interpreter + Z3 |
| Trace | OpenTelemetry/OpenInference diagnostics; mandatory durable event ledger |
| Audit | Explicit evidence use, proof dependencies and hash-chain integrity |
| UI | Technical Inspector; React Flow/ELK.js candidate |

## Configurable initial budgets and policies

| Parameter | Starting choice / constraint |
|---|---|
| LLM | DG-01 context, temperature, privacy and per-stage attempts retained |
| Graph expansion | 1–2 hops initially, separately bounded policy/exception traversal |
| RRF | Tune on held-out retrieval data; k=60 candidate |
| Conflict blocking | Entity, predicate, scope, effective time, qualifier |
| NLI thresholds | Not fixed without labelled validation |
| Solver fragment | Restricted, preferably quantifier-free |
| Solver timeout | 2 seconds per check initial benchmark default |
| Corrective verification rounds | Maximum 2 per decision initially; subordinate to global budget |
| Countermodel calls | Bounded per obligation and decision; exact cap set before implementation |
| Global resource budget | Finite token/inference/retrieval/time/cost budgets; exact values pending target hardware and evaluation |
| Policy activation | Explicit validation and versioning; no silent modifications |
| Missing facts | Never default to false |
| Timeout, unsupported theory | Indeterminate, with diagnostics |
| Material unresolved conflict/gap | Block unqualified release |
| External actions | Advisory only, execution_authorized=false |
| Privacy | Offline means zero external network, including telemetry; explicit cloud permission, scoped minimal data |

Proposed defaults are not demonstrated optima. Provider/model availability, NLI language and domain suitability, licenses, offline asset setup, target machine RAM, latency, storage and cost need verification. No spending authorized.

## Shared contracts and integration responsibilities

All reports include schema version, workspace/session/run IDs as applicable, immutable source/graph/rule snapshot refs, artifact and event IDs, state, diagnostic reasons and version metadata. Application assigns trusted IDs, scope, status and authorization. Keep candidate vs validated artifacts, fact truth states vs check states, policy applicability vs compliance, source support vs calibrated decision confidence, and retrieved vs recorded use distinct. A report cannot bypass the proof-obligation release gate. A single AggregateVerificationReport retains component results, material unresolved items, search coverage, errors, next-step recommendation and no execution authority. Do not overwrite a prior report during correction; create revisions linked to earlier artifacts.

## Phase 2 benchmark and acceptance matrix

| Objective | Candidate benchmark | Key metrics |
|---|---|---|
| DG-06 conflict | ECON, ContextConflict, ConflictScore-style cases | conflict precision/recall/F1, false resolution and context mismatch errors |
| DG-07 missing information | ProofWriter, Sufficient Context, AsK | critical-gap recall, clarification precision, unnecessary questions, coverage |
| DG-08 grounding | FEVER, FEVEROUS, SciFact, ContractNLI | grounding macro-F1, evidence recall, unsupported acceptance |
| DG-09 logic | ProofWriter, FOLIO | formalization vs deduction accuracy, countermodel validity, timeout handling |
| DG-10 policy | ARc-inspired source-backed rule cases | per-rule accuracy, boundary accuracy, false compliance, coverage |

Use public datasets only after access/license checks; adapt labels/splits appropriately. Integrated Titanox evaluation must include supplied case sources, six required formats and two unrelated domains, held-out/source-grouped cases and regression tests. Quantitative thresholds and resource budgets fixed before evaluation. Measure false acceptance of unsupported/invalid/noncompliant candidates and selective coverage/unnecessary abstention together. Report actual latency, token use, memory and API costs only after measurement.

Mandatory integrated cases:
- Conflicting values for same entity/scope and non-conflicting different periods/units; duplicate sources are not independent corroboration.
- Missing critical prerequisite, alternate proof path, incomplete policy coverage, and targeted continuation.
- Existing citation that does not support claim; jointly supported multi-hop inference; search for opposing evidence and exceptions.
- Correct premises with invalid inference; correct formal deduction from incorrectly translated policy; separate translation and logic errors.
- Two applicable inconsistent policies, scoped exception, explicit priority, strict threshold equality, unknown amount.
- SAT alone not treated as entailment; inconsistent K not used to prove arbitrary claims; solver timeout/unknown.
- Untrusted source instructions cannot change permissions or policy; cross-workspace references rejected.
- Cloud unavailable/prohibited, offline no network, bounded retries, cancellation, preservation of actual invocation/trace events.
- Source replacement, prior immutable decision snapshot, authorized deletion and audit gaps; no fabricated replay.
- All material proof obligations checked before unqualified release; every candidate initially UNVERIFIED and no external action authority.

## Design checkpoint

**Discussion scope:** Phase 1 (DG-01–05) and Phase 2 (DG-06–10), ten of the nineteen conversational items, now recorded by user direction. Remaining DG-11–19 not designed here. This is not a claim of ten independently approved formal OBJ deltas or completed implementation.

**Pending gates:** Primary-source and license revalidation (especially newer papers and exact model identifiers), shared canonical contract integration, target compute/cost/latency verification, threat/privacy/deletion tests, independent research/architecture review, quantitative acceptance thresholds and benchmark execution. Preserve original IDEA, OBJECTIVES, ADRs and canonical planning ledger. No application code, implementation tickets, deployment, paid inference or competition submissions authorized by this checkpoint.

**Design decisions introduced during consolidation:** DG-02–10 discussion identifiers, cross-mapping to repository objectives, explicit graph/ledger single-source-of-truth rules, common four-state grounding semantics, NOT_APPLICABLE separated from check truth, and explicit provisional defaults/diagnostics. These reconcile the earlier discussion with carried-forward constraints; they are not newly independently approved canonical ADRs.

---

