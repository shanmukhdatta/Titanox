# Phase 1 — Decision and evidence foundation

> **Fresh-start note (8 December 2026):** Descriptions of “existing” packages, adapters, pipelines or tests inside the retained 2026 methodology discussion refer to the archived legacy proposal/prototype, **not to current implementation on `main`**. The active project intentionally has no app code; these methods are candidates pending independent review, feasibility tests, and approval. See [fresh-start manifest](../fresh-start.md).

> **Working design, not independently approved architecture.** DG-01–05. This document preserves the user-selected methodology and records future validation obligations.

## DG-01 — Decision generation

**Decision date:** 2026-12-05  
**Decision:** Adopt a local-first, evidence-grounded, structured LLM workflow with interchangeable inference providers and independent downstream verification.  
**Scope:** Candidate generation only. No autonomous external action, final answer release, proof of correctness, or calibrated confidence is authorized by this component.

### 1. Requirement and integration map

Titanox understands the user's request and selected case context, formulates a typed decision problem, obtains evidence, proposes alternatives and generates an explicitly unverified candidate for the neuro-symbolic auditor.

| Repository objective | DG-01 relationship |
|---|---|
| OBJ-01, OBJ-02 | Private workspace, source versions, extracted source regions; prerequisites |
| OBJ-03 | Request interpretation, criteria, ambiguity and continuation |
| OBJ-04, OBJ-05, OBJ-06 | Candidate claim/rule grounding, operational evidence graph, retrieval and evidence-use roles |
| OBJ-07 | Missing and conflicting information, opposing evidence |
| OBJ-08, OBJ-09 | Symbolic checks, proof obligations and bounded corrections; downstream |
| OBJ-10, OBJ-11 | Calibrated uncertainty and advisory release; downstream |
| OBJ-12, OBJ-17, OBJ-18 | Durable audit, privacy and evaluation constraints |

Product anchors: IDEA §§3.1–3.10, 4, 7, 9; PROBLEM_STATEMENT REQ-01/02/03/05/09 (DG-01 contributes to but does not independently satisfy these). Preserve ADR-0001, 0002, 0006, 0007, 0008, 0009 and 0010. General model knowledge may assist interpretation, but cannot establish missing case facts; use selected supplied case sources only. All material answers, including informational answers about the case, remain subject to the release gate.

### 2. What to adapt and why

| Reference | Adaptation |
|---|---|
| Palantir AIP Logic | Context-grounded, typed operational decision functions; separate proposals from actions |
| IBM decision intelligence / watsonx | Neural interpretation separated from deterministic rules and controlled workflows |
| Dify | Intent classification, parameter extraction, conditional routing |
| Anthropic Building Effective Agents | Prompt chaining, routing, bounded intermediate validation |
| LangGraph | Stateful workflow concepts; reuse existing typed FSM rather than add a second orchestrator initially |
| Classical decision theory | Problem formulation, alternatives, choice |
| RAG and structured outputs | Evidence-bounded generation and machine-readable contracts |
| LiteLLM | Candidate multi-provider transport beneath Titanox-owned gateway; validate before adoption |

Reject direct single-prompt generation as the production design (retain as baseline); defer unconstrained ReAct/multi-agent debate and custom fine-tuning. SCDP is a descriptive integration name, not a research novelty claim. Proprietary product internals are not known; adapt documented concepts rather than assume implementation equivalence.

### 3. Architecture and execution

```mermaid
flowchart TD
  U[Chat request and selected workspace context] --> S1[Intent and query understanding]
  S1 --> S2[Typed decision problem]
  S2 --> S3[Information sufficiency check]
  S3 --> R[Evidence retrieval via operational graph]
  R --> S3
  S3 -->|Sufficient to propose| S5[Alternative generation]
  S3 -->|Critical unknown or exhausted budget| Q[Clarify or defer]
  S5 --> S6[Provisional candidate selection]
  S6 --> S7[Deterministic schema and invariant validation]
  S7 --> C[UNVERIFIED candidate]
  C --> A[Independent grounding, symbolic verification and release gate]
  S1 -.-> G[Shared LLM gateway]
  S5 -.-> G
  S6 -.-> G
  G --> P[Capability and privacy router]
  P --> O[Ollama local]
  P --> X[Groq authorized cloud]
  P --> Y[Gemini authorized cloud]
```

| Stage | Operation | Output |
|---|---|---|
| S01 | Classify query and resolve conversation context | QueryIntent |
| S02 | Extract objective, entities, constraints, criteria, parameters and unknowns; validate types | DecisionRequest |
| S03 | Identify required and missing information, determine whether retrievable; recheck after retrieval | InformationRequirements |
| S04 | Retrieve selected case evidence, applicable policies, opposing evidence and exceptions using graph-backed retrieval interface | EvidenceBundle |
| S05 | Generate relevant alternatives, stated support/opposition, assumptions, trade-offs and unresolved constraints | DecisionAlternatives |
| S06 | Compare alternatives; deterministic calculations where needed; propose candidate | CandidateDecision draft |
| S07 | Validate schema, IDs, scope, references, enums, invariants and required fields; bounded repair | UNVERIFIED candidate or controlled failure |

S01/S02 may share a model call; S05/S06 may share a call for simple tasks if evaluation supports it. Six message categories: general conversation, information request, new decision request, decision revision, clarification response, outcome feedback. Route genuine chit-chat separately, but do not bypass proof obligations for material case claims. Follow-ups preserve earlier records, version new evidence and resume a pending request rather than silently overwrite decisions. Critical unknowns trigger targeted clarification or defer; partial information permits only explicitly conditional candidates where appropriate. No forced recommendation.

### 4. Local-first model architecture

| Setting | Initial configurable selection |
|---|---|
| Default mode | Hybrid local-first; cloud access requires explicit permission and data policy |
| Offline engine | Ollama local API |
| Local model | Qwen3.5 9B (`qwen3.5:9b` proposed); 4B (`qwen3.5:4b` proposed) for constrained hardware |
| Primary cloud | Groq; evaluate `openai/gpt-oss-120b` and `openai/gpt-oss-20b` |
| Secondary cloud | Gemini; select supported structured-output model via current official catalog and capability test |
| Provider transport | Thin Titanox LLMGateway with LiteLLM candidate implementation |
| Workflow | Typed FSM; explicit state, budgets, cancellation and continuation |
| Data contracts | JSON Schema and Pydantic |
| Local context | 8,192 tokens initial target including input and output allocation; adapt to hardware and model |
| Temperature | Extraction 0.0; generation 0.2 where supported |
| Alternatives | Up to 3–5 meaningful options for complex cases; fewer if appropriate |
| Attempts | Maximum 1 schema repair and 1 transient retry per provider per stage, hard cap 5 total inference attempts per stage including initial call |
| Fine-tuning | None initially |
| Candidate state | UNVERIFIED; verification PENDING; execution_authorized=false |

Model IDs above are provisional configuration candidates, not live-verified in this recording task. Earlier discussion mentioned specific Gemini identifiers; do not pin those until official catalog verification. Confirm local model availability, quantization, memory, latency, context, native schema support, licenses and actual account access before approval. No paid calls or spending are authorized by this document. Set finite end-to-end workflow, retrieval, token, time and cost budgets before deployment; no unbounded retrieval loop.

**Operating modes:** OFFLINE uses only local inference, embeddings, storage and retrieval; no external requests including telemetry or fallback. HYBRID prefers eligible Ollama, then authorized Groq, then authorized Gemini. CLOUD prefers eligible Groq, then Gemini; local inference may be selected for private content. In all modes case-fact grounding remains in supplied sources.

### 5. Adapter contracts and routing

All decision modules call one provider-independent gateway. Each adapter normalizes provider-specific request/response behavior; Titanox owns routing and validation. LiteLLM may implement the transport behind the adapters, but hidden retries, automatic cloud fallback, telemetry and unintended network calls must be disabled or demonstrably controlled. Direct provider SDKs are the fallback engineering option if transport integration fails.

```text
LLMGateway.generate(LLMRequest, OutputSchema) -> LLMResponse | TypedFailure
LLMRequest: run_id, stage, messages, schema_version, prompt_version,
            eligible_model_capabilities, context_budget, output_budget,
            deadline, data_classification, permission_context
LLMResponse: parsed_candidate, invocation_id, provider, model, usage,
             finish_reason, latency, validation_result
```

- Registry: model/provider identifiers, schema capability, context limits, supported modalities, connectivity, configuration and measured resource profile.
- Router: filter by mode, workspace permissions, data classification, consent, provider capability, availability and remaining budget before selecting model.
- Privacy gate: evaluate the complete outbound payload (including selected evidence, conversation, prompts and metadata); minimize/redact only where meaning is preserved; block unauthorized transmission. Fail closed for unknown eligibility. Keys in server-side secrets, never prompts, logs or repository.
- Fallback: only eligible providers for observable transient failure, incompatible capability, resource exhaustion or bounded validation failure; not to bypass model refusals. No raw model confidence threshold used as a routing oracle.
- Validator: local deterministic Pydantic and invariant checks regardless of provider support; no blind trust in JSON conformance.
- Logger: record actual provider/model, prompt/schema versions, exact authorized evidence/context references, invocation results and failures, timing and usage; protect private payloads and honor deletion/audit gaps.

If offline inference fails, remain offline and report failure or request information. If cloud access is blocked, never transmit as part of retry/repair. If all eligible providers fail or budgets expire, return a typed failure/defer status. Respect cancellation and preserve earlier artifacts; no late result overwrites a canceled or superseded run.

### 6. Shared decision contracts (conceptual, to align with canonical contracts)

`DecisionRequest`: request_id, workspace_id, session_id, run_id, original request reference, selected source/version scope, intent, objective, entities, criteria, constraints, parameters, preferences, assumptions, missing information, prior decision revision reference.

`EvidenceBundle`: selected source/version/region IDs, claim/rule candidate IDs, retrieval scores if applicable, support/opposition/exception candidates, provenance, permissions and retrieval/exclusion records. Reference the single operational graph; do not create a disconnected graph.

`DecisionAlternatives`: unique alternative IDs, proposed actions, trade-offs, assumptions, candidate claim IDs, stated evidence roles, unresolved constraints. Candidate facts/rules remain ungrounded until separately checked.

```json
{
  "schema_version": "1.0",
  "decision_id": "DEC-001",
  "request_id": "REQ-001",
  "workspace_id": "WS-001",
  "run_id": "RUN-001",
  "status": "UNVERIFIED",
  "objective": "User's decision objective",
  "recommended_action": "Proposed advisory action",
  "selected_alternative_id": "ALT-002",
  "alternatives": [],
  "claims": [],
  "supporting_evidence_ids": [],
  "contradicting_evidence_ids": [],
  "assumptions": [],
  "missing_information": [],
  "applicable_constraints": [],
  "stated_justification": "",
  "verification_status": "PENDING",
  "execution_authorized": false,
  "generation_metadata": {
    "provider": "ollama",
    "model": "configured-model",
    "prompt_version": "1.0",
    "invocation_ids": []
  }
}
```

Illustrative shape, not a valid populated decision instance (selected alternative must resolve to an actual alternative). Application assigns IDs, ownership, metadata and verification/authorization states, not the LLM. Record each invocation independently when multiple models participate. Schema-valid references are not proof of grounding. Preserve unknown/disputed facts and indeterminate checks explicitly. The downstream auditor verifies source support before symbolic reasoning, searches for opposing evidence and applicable exceptions and gates all material claims. No unqualified release with unresolved material proof obligations. No numeric decision confidence from self-rating.

Mathematical abstraction: P=f(Q,H), E=R(P,K_selected), A=g(P,E), d_c=h(P,E,A), V_schema(d_c) in {0,1}. V_schema=1 establishes structural validity only, not truth or policy compliance.

### 7. Observable audit and failure handling

Retain the request and formulation, evidence supplied/retrieved/excluded and explicit role assignments, alternatives, candidate revisions, deterministic computations, invocation metadata, failed attempts and downstream proof/check results. Distinguish retrieved evidence from evidence explicitly used in a recorded claim or verification; model-stated citations alone are not validated usage. Do not claim private chain-of-thought access or causal attribution. Preserve immutable historical records and record explicit gaps after authorized deletion per ADR-0006/0007.

Handle unknown facts with clarification/defer; unsupported claim or bad ID with bounded correction or rejection; provider failure with eligible fallback; invalid schema with bounded repair; cancellation/timeout with durable terminal state; source content as untrusted evidence, never authority to change permissions or instructions.

### 8. Evaluation and acceptance (future tests, not results)

- Labelled intent classification and parameter extraction (accuracy/F1); clarification accuracy and continuation preservation.
- Structured schema validity, alternative coverage, appropriate candidate accuracy, unsupported claim rate, evidence-reference validity and evidence role fidelity; compare against single-prompt baseline under matched evidence and model budgets.
- Mocked provider contract tests and capability probes; local hardware benchmark (peak RAM, latency, tokens, context and load time) and authorized cloud cost/rate-limit feasibility.
- Offline integration with network disabled; prove no external requests, including telemetry; cloud privacy denial, prompt-injection attempts, unavailable providers, invalid JSON, rate limits, retry caps and cancellation.
- Check isolation across workspaces, source/version ownership, immutable revision records, deletion/audit gaps, support/opposition paths and absent-critical-evidence cases.
- Ensure every candidate is unverified, never grants action authority, and cannot bypass downstream grounding or release checks.
- Evaluate on labelled supported/violated/conflicted/unknown cases across two unrelated domains and six required input formats at integration level. Report actual measurements, no fabricated metrics; set quantitative quality thresholds before evaluation. Confirm license and disclosure requirements.

### 9. Implementation map (logical boundaries, not file creation instructions)

Reuse the existing prototype under `trustchain/` where compatible. Inspect current modules before selecting exact paths: LLM gateway/registry/router/fallback/adapters, decision intent/formulation/information check/alternatives/selection/validation/pipeline, versioned prompt templates and contract/privacy/offline/failure tests. Do not create duplicate orchestration, evidence stores or graph implementations. No code changes authorized in this design phase.

### 10. Reference starting points and pending verification

- Palantir AIP Logic: https://www.palantir.com/docs/foundry/logic/overview
- IBM watsonx architecture: https://developer.ibm.com/articles/architect-ai-assistants-watsonx-orchestrate/
- Anthropic Building Effective Agents: https://www.anthropic.com/research/building-effective-agents
- Dify: https://github.com/langgenius/dify
- LangGraph: https://github.com/langchain-ai/langgraph
- LiteLLM: https://github.com/BerriAI/litellm
- Ollama structured outputs: https://ollama.com/blog/structured-outputs
- Ollama models: https://ollama.com/library
- Groq structured outputs: https://console.groq.com/docs/structured-outputs
- Gemini structured outputs: https://ai.google.dev/gemini-api/docs/structured-output
- Gemini model catalog: https://ai.google.dev/gemini-api/docs/models
- RAG (Lewis et al., 2020): https://arxiv.org/abs/2005.11401
- ReAct (Yao et al., ICLR 2023): https://arxiv.org/abs/2210.03629 (selective tool-use reference; no unrestricted agent adoption)

These are reference starting points from the discussion, not newly verified primary-source findings in this recording task. Reopen decisive sources, pin versions, check licenses and run independent review before canonical architecture acceptance.

### 11. Final decision and open gates

**User-selected design direction:** Local-first SCDP with Ollama, authorized Groq/Gemini fallback, shared Titanox gateway, structured typed outputs, evidence-grounded alternatives and independent verification. Initial model choices, defaults, budgets and transport are engineering candidates subject to tests.

**Status:** Recorded for further objective discussions; not an independently reviewed or implementation-ready architecture delta. Existing repository objective register, ADRs and planning gates remain authoritative. Resource allocation, model availability/license, quantitative acceptance thresholds, provider integration, full contract integration and independent review are pending. No tests or benchmark results claimed. No changes to other objectives or application code.

---

## Continuation: evidence foundation

**Recorded:** 2026-12-05. The user selected the Phase 1 and Phase 2 design directions for documentation. This is not an independent gate review or implementation approval. All defaults and technologies below are provisional until resource, integration, license and acceptance checks pass. The existing DG-01 section above remains intact.

## Phase 1–2 index and repository mapping

The identifiers DG-02 through DG-10 below are discussion-order identifiers, not replacements for the stable OBJ identifiers in OBJECTIVES.md. The discussion plan has 19 items; the current formal register has 18.

| Discussion ID | Design | Repository objective coverage |
|---|---|---|
| DG-01 | SCDP — Structured Candidate Decision Pipeline | OBJ-03, 04, 06, 07, 08, 09, 11; cross-cutting prerequisites in existing DG-01 |
| DG-02 | VFPT — Versioned Fine-Grained Provenance Tracking | OBJ-01, 02, 04, 12, 17 |
| DG-03 | PTEG — Provenance-Aware Typed Evidence Graph | OBJ-04, 05, 06, 07 |
| DG-04 | INSRT — Instrumented Neuro-Symbolic Reasoning Trace | OBJ-08, 09, 12 |
| DG-05 | VEDT — Verified Evidence Dependency Tracking | OBJ-04, 06, 09, 12 |
| DG-06 | CHCD — Context-Aware Hybrid Conflict Detection | OBJ-04, 07, 08, 09 |
| DG-07 | POIGA — Proof-Obligation-Driven Information Gap Analysis | OBJ-03, 06, 07, 09 |
| DG-08 | MCGV — Multi-Stage Claim Grounding Verification | OBJ-04, 06, 07, 09 |
| DG-09 | SGLV — Solver-Grounded Logical Verification | OBJ-04, 08, 09 |
| DG-10 | SGPV — Source-Grounded Policy Verification | OBJ-04, 07, 08, 09, 11 |

OBJ-10 confidence calibration, OBJ-12 durable audit, OBJ-16 UX, OBJ-17 security/privacy and OBJ-18 evaluation constrain these designs from the start. Later discussion items will elaborate them without changing existing IDs. User selection recorded for all ten items; independent review, feasibility and implementation pending for all.

The methodology acronyms are descriptive names for our integrations, not novelty claims. References are drawn from the preceding research discussion; this recording task does not independently revalidate each URL, publication status, model ID or library version. Reopen decisive primary sources and check license/compatibility before canonical acceptance.

## DG-02 — Source provenance

**Objective:** Track the origin of every piece of information to an inspectable source version and exact region, including all subsequent extraction and transformation activities.

**Selected methodology:** Versioned Fine-Grained Provenance Tracking (VFPT).

### Research and adaptation

| Reference | Adopt |
|---|---|
| W3C PROV-DM | Entity/activity/agent vocabulary and derivation/usage relationships |
| W3C Web Annotation | Fine-grained selectors identifying specific resource portions |
| Palantir Foundry Data Lineage | End-to-end lineage and inspectability |
| IBM Docling | Structured multimodal parsing and source-location metadata |
| OpenLineage | Input/output and transformation lineage concepts |

Document-level citations alone are insufficient. Full RDF infrastructure is optional; store typed PROV-inspired records in the shared graph/database first. GNNs do not establish provenance.

### Architecture and algorithm

```mermaid
flowchart TD
  S[Supplied source] --> V[Immutable source version and hash]
  V --> R[Exact source regions]
  R --> E[Extraction activity: parser OCR or LLM]
  E --> C[Candidate fact rule or relation]
  C --> G[Independent grounding check]
  G --> A[Accepted grounded artifact]
  G --> U[Unsupported or unresolved candidate retained]
  A --> D[Derived claims and decision lineage]
```

1. Register source with application-generated identity, workspace owner, type, version, hash, access scope and ingestion metadata. Validate file type/content and isolate untrusted parsers.
2. Parse using Docling as primary candidate; use specialized parsers for exact format-specific coordinates where necessary. Record tool/model/version, settings, extraction quality, errors and activity ID.
3. Normalize source regions without losing original text/value, coordinate system or original locator. Register stable source-version/region IDs and optionally content hash for extracted representation.
4. Create candidate facts, rules and relationships with links to the exact regions, not just file names. Ground separately (DG-08).
5. Record derivations and transformations as actual activities. Link outputs to inputs; preserve version snapshots, including corrections, reprocessing and source replacements.
6. Honor workspace export/deletion. Where content is deleted, remove it according to policy, retain only authorized non-content metadata and an explicit audit-gap marker. Never claim a deleted source remains inspectable.

| Format | Minimum locator |
|---|---|
| PDF | Page index (declare base), bbox and coordinate system, text span/quote |
| DOCX | Section/paragraph and table/row/cell path |
| CSV | Row, column/header, original value and parser dialect |
| XLSX | Workbook version, sheet, cell/range, formula versus cached/display value |
| PNG/JPEG | Image ID, bbox/pixel coordinates, OCR or vision method |
| Conversation | Workspace/session/message ID, span and message version |

Preserve OCR uncertainty, unavailable formula results, multi-page/multi-region evidence and failed extractions explicitly. Avoid fabricated locators. Source hash establishes integrity relative to recorded content, not authenticity or truth.

### Data contract

`SourceVersion`: source_id, version_id, workspace_id, media_type, byte_hash, storage_ref, created_at, supersedes_id, retention_state.

`EvidenceRegion`: evidence_id, workspace_id, source_version_id, locator (tagged per format), original_content_ref, normalized_content_ref, extraction_activity_id, extraction_quality/status, content_hash, grounding_status.

`ProvenanceActivity`: activity_id, type, executor/agent_id, tool/model version, input artifact IDs, output artifact IDs, timestamps, status, diagnostics.

```json
{
  "evidence_id": "E-001",
  "workspace_id": "WS-001",
  "source_version_id": "DOC-001-v2",
  "source_type": "PDF",
  "source_hash": "sha256:...",
  "locator": {"page": 7, "bbox": [120, 240, 480, 290], "coordinate_system": "declared-by-parser"},
  "extraction_method": "native_text",
  "extraction_activity_id": "ACT-001",
  "grounding_status": "PENDING"
}
```

Example only; IDs and coordinates are illustrative. PROV mapping: entities = artifacts; activities = executed operations; agents = responsible components/users; wasDerivedFrom, wasGeneratedBy, used, wasAssociatedWith map to explicit typed relationships.

### Stack and acceptance

Docling; openpyxl for exact spreadsheet cells; Python csv; UUID + SHA-256; Pydantic contracts; SQLite and shared evidence graph. No separate provenance database. Local assets and parsers required for true offline mode. Parser support does not imply precise region accuracy; test six formats independently, including malformed inputs, scanned documents, tables, image regions, source replacement, isolation and deletion. Metrics: locator accuracy, provenance completeness, extraction fidelity and dangling-reference count (zero in accepted records).

References:
- https://www.w3.org/TR/prov-dm/
- https://www.w3.org/TR/annotation-model/
- https://www.palantir.com/docs/foundry/data-lineage/overview/
- https://github.com/docling-project/docling
- https://openlineage.io/docs/

## DG-03 — Evidence relationships

**Objective:** Represent relationships between sources, evidence, entities, facts, claims, rules, inference steps, decisions and outcomes in one operational knowledge representation.

**Selected methodology:** Provenance-Aware Typed Evidence Graph (PTEG).

### Research and adaptation

Palantir Foundry Ontology supplies typed objects and links; Microsoft GraphRAG supplies schema-guided graph extraction and relationship-aware retrieval; Neo4j GraphRAG supplies document/chunk/entity graph construction; W3C PROV supplies lineage semantics; SHACL supplies graph-validation concepts. RRF (Cormack et al., SIGIR 2009) combines ranked retrieval lists. NetworkX MultiDiGraph is the local runtime representation.

Select a typed directed property multigraph over vector-only RAG or a learned GNN. Keep dense retrieval as a search component, not an authority for graph edges. Full Microsoft GraphRAG, Neo4j server, RDF/OWL runtime and GNN training are deferred; revisit if measured scalability or retrieval quality justifies them.

### Graph model and ontology

G = (V, E), with stable typed node/edge IDs, workspace ownership, version references, provenance and validation status. Parallel directed edges allow distinct relationships between the same nodes.

| Node type | Meaning |
|---|---|
| Source, SourceVersion | Original source and immutable revision |
| EvidenceRegion | Exact passage, cell, or image region |
| Entity | Domain object or concept |
| CandidateClaim | Proposed proposition, not yet established |
| Fact | Grounded proposition relative to case evidence, with explicit epistemic state |
| Rule, Constraint | Formalized policy/condition, applicability and requirement |
| InferenceStep | Actual executed derivation/check |
| Decision | Candidate or released advisory decision version |
| Conflict | Incompatible claims/rules and resolution status |
| Outcome | Subsequent reported/verified outcome |

| Edge type | Meaning (direction fixed in schema) |
|---|---|
| CONTAINS | SourceVersion to EvidenceRegion |
| EXTRACTED_FROM | Candidate to source region |
| SUPPORTS / CONTRADICTS | Evidence or claim to target proposition |
| ABOUT | Claim to entity |
| HAS_PREMISE | InferenceStep to input fact |
| APPLIES_RULE | InferenceStep to rule |
| DERIVED_FROM | Output artifact to input artifact |
| PRODUCES | Operation to result |
| JUSTIFIES | Grounded result to decision |
| SUPERSEDES | New version to old version |
| EXCEPTION_TO | Exception rule to general rule |

Edge contract: edge_id, source_node_id, target_node_id, edge_type, workspace_id, source/version/evidence refs, activity_id, state, scope, qualifiers, created_at. Node contract: node_id, node_type, workspace_id, typed attributes, provenance, version, state. Validate allowed endpoint types, referential integrity, ownership, temporal scope and semantic grounding. Do not equate graph connectivity with proof. Preserve candidate, accepted, disputed and unknown states; exact shared fact-state semantics in DG-08.

### Graph construction and retrieval

```mermaid
flowchart TD
  D[Versioned evidence regions DG-02] --> X[Schema-guided LLM extraction]
  X --> ER[Entity resolution and normalization]
  ER --> G[Grounding DG-08 and typed graph validation]
  G --> P[SQLite persisted node and edge records]
  P --> N[NetworkX runtime snapshot]
  Q[DecisionRequest DG-01] --> K[FTS5 BM25]
  Q --> V[Local dense retrieval]
  Q --> T[Entity seeded graph traversal]
  N --> T
  K --> F[RRF fusion]
  V --> F
  T --> F
  F --> M[Mandatory policy exception and opposition search]
  M --> B[EvidenceBundle with provenance and role records]
```

Extract entities, claims, relations and rule candidates using the shared LLM Gateway and versioned schemas. Resolve entity identity using explicit IDs and normalized names; uncertain matches stay distinct. Use deterministic structured-data checks or independent semantic verification for grounding. Unsupported candidates remain visible but cannot establish proof.

RRF(e) = sum over retrieval lists j of 1/(k + rank_j(e)); absent items contribute zero. Tune k, top-k and expansion on labelled data; start with conventional k=60 only as a benchmark candidate, not a measured optimum. Seed retrieval from lexical and semantic matches and entities; bounded 1–2 graph hops initially. Policy scope, exceptions, conflicts and opposing evidence require targeted searches independently of relevance rank; do not discard mandatory conditions due to a low score. Retrieval exhaustion is not proof of absence.

SQLite is the authoritative persisted graph and source/version metadata; NetworkX is a rebuildable scoped snapshot, not a second independently editable graph. FTS5/BM25 + local embedding/vector index; indexes derive from source versions. Persist graph traversal activity, retrieved and excluded IDs, snapshot version and evidence payload mappings. Benchmark graph size, concurrency, retrieval latency, entity resolution and recall before deciding on Neo4j.

### Acceptance

Entity/relation precision, recall/F1; source-grounding accuracy; evidence and exception recall; retrieval latency/memory; graph snapshot/rebuild fidelity; no cross-workspace/dangling references. Demonstrate that actual retrieval and reasoning traverse the same graph displayed in the UI. Cases include ambiguous entity names, duplicated sources, conflicting facts and alternative proof paths. Baselines: lexical-only, vector-only and no graph expansion; measure incremental benefit.

References:
- https://www.palantir.com/docs/foundry/ontology/overview/
- https://github.com/microsoft/graphrag
- Edge et al., From Local to Global: A Graph RAG Approach to Query-Focused Summarization, https://arxiv.org/abs/2404.16130
- https://neo4j.com/docs/neo4j-graphrag-python/current/
- https://www.w3.org/TR/shacl/
- https://networkx.org/documentation/stable/reference/classes/multidigraph.html
- Cormack et al., Reciprocal Rank Fusion, SIGIR 2009, https://doi.org/10.1145/1571941.1572114

## DG-04 — Reasoning traceability

**Objective:** Record actual executed neural, retrieval, deterministic and symbolic operations; do not reconstruct fictional reasoning from an answer.

**Selected methodology:** Instrumented Neuro-Symbolic Reasoning Trace (INSRT).

### Research and adaptation

Palantir AIP observability and Arize Phoenix demonstrate execution inspection; OpenTelemetry/OpenInference provide tracing conventions; Faithful Chain-of-Thought Reasoning (2023) separates translation from deterministic solving; SymbCoT (ACL 2024) inspires structured reasoning/verification; Soufflé Datalog provenance demonstrates proof trees; Z3 provides constraint checks, models and tracked assertions. Adopt a small typed rule interpreter plus Z3, not multiple full reasoning engines.

Three distinct trace categories:
- Execution trace: actual model calls, payload references, retrieval, transformations, validation, tools and results.
- Symbolic derivation trace: premises, rule IDs, applied expression, intermediate conclusion, solver result and dependencies.
- Model-stated justification: proposed explanation, subject to separate verification; not private neural chain of thought.

```mermaid
flowchart LR
  F[Typed FSM actual operations] --> T[Execution events and spans]
  S[Typed interpreter and Z3] --> P[Derivation and check events]
  T --> L[Durable canonical event ledger]
  P --> L
  L --> A[Decision audit and graph projection]
  A --> U[Technical Inspector]
  T --> O[Optional local OpenTelemetry diagnostics]
```

Record events at execution time, including failures and cancellations. OpenTelemetry spans and OpenInference AI attributes supplement the canonical ledger, never replace mandatory event persistence. Disable sampling for required audit events or persist those events independently; exporter failure cannot silently erase the audit. Private content stays in protected local storage, with reference-based tracing and no unauthorized telemetry.

`InferenceEvent`: workspace_id, run_id, step_id, parent/dependency IDs, operation, executor, engine/version, input artifact/fact IDs, applied rule IDs, typed expression or reference, result, output claim IDs, evidence dependencies, started_at/ended_at, status, failure/timeout diagnostics, snapshot ID.

```json
{
  "run_id": "RUN-001",
  "step_id": "I-003",
  "operation": "POLICY_CHECK",
  "input_fact_ids": ["F-COST-001"],
  "applied_rule_ids": ["R-002"],
  "expression": "purchase_cost > 2000000",
  "result": true,
  "derived_claim_id": "C-003",
  "status": "COMPLETED"
}
```

Illustrative procurement trace: quantity 35 and unit cost INR 60,000 establish cost INR 2,100,000 by recorded multiplication; compare to budget INR 2,500,000; rule threshold INR 2,000,000 implies approval is required, not that it was granted. The interpreter records the actual premise/rule dependencies; Z3 records exact tracked assertions, result and diagnostic models/cores where supported. Unsat cores are not necessarily minimal or complete explanations, and solver proofs are conditional on formalization.

### Integrity and replay

Append-oriented SQLite event ledger; per-run hash chain h_i = SHA256(h_(i-1) || canonical(event_i)), using canonical serialization and unambiguous framing. Independently retained trusted checkpoints are needed for adversarial tamper evidence; hashes alone do not prevent full ledger rewriting. Link event IDs to the same operational graph. Record versions/configuration of all operations. Replay deterministic steps where source artifacts are retained; distinguish replay of a stored LLM response from rerunning stochastic inference. Respect source deletion and explicit audit gaps, never restore deleted content via logs.

Derivation DAG represents a finite actual proof instance; the general semantic graph can contain cycles. Use bounded rule execution, visited-state detection and explicit loop/cycle handling. Mandatory events include failures, corrections, solver timeouts, retrieval/opposition checks and release gating.

Stack: OpenTelemetry + OpenInference conventions; optional local Phoenix debugging; Python typed interpreter, Z3, SQLite canonical event ledger, SHA-256 hash chain, Technical Inspector via shared graph. React Flow/ELK.js are provisional visualization candidates.

Acceptance: trace completeness against instrumented operations, deterministic replay accuracy, proof-dependency fidelity, missing-event/failure/cancellation detection, tamper checks against a trusted checkpoint, no forbidden telemetry in offline mode. Do not claim private LLM reasoning or causal use from execution logs.

References:
- https://opentelemetry.io/docs/concepts/signals/traces/
- https://github.com/Arize-ai/openinference
- https://github.com/Arize-ai/phoenix
- Lyu et al., Faithful Chain-of-Thought Reasoning, https://arxiv.org/abs/2301.13379
- SymbCoT, https://aclanthology.org/2024.acl-long.720/
- https://souffle-lang.github.io/provenance
- https://microsoft.github.io/z3guide/

## DG-05 — Exact evidence identification

**Objective:** Identify which evidence has an explicit, inspectable role in the decision and distinguish it from evidence merely available or retrieved.

**Selected methodology:** Verified Evidence Dependency Tracking (VEDT).

### Research and adaptation

Provenance Semirings (PODS 2007) and Datalog provenance supply derivation dependency concepts; ALCE (EMNLP 2023) evaluates citation correctness/completeness; FActScore (EMNLP 2023) motivates atomic claims; Correctness is not Faithfulness in RAG Attributions (ICTIR 2025) distinguishes citation support from actual reliance; SelfCite (ICML 2025) motivates context-ablation evaluation. We do not train a citation model initially.

### Five mechanisms

1. Capture exact evidence regions/spans actually presented to each invocation via DG-01 Gateway, including truncation, summaries and redactions; record mappings from transmitted text to original regions and versions. Merely retrieved evidence is not necessarily presented.
2. Decompose each candidate into material atomic claims, including conditions, assumptions and derivation claims; preserve links to decision alternatives.
3. Validate each claim–evidence relationship with DG-08 grounding, and actively search for opposition and exceptions. Citation existence is not entailment.
4. Propagate evidence dependencies through actual deterministic derivations and policy checks recorded in DG-04. Record premises/rules and distinct proof alternatives rather than conflate all retrieved evidence.
5. Where warranted, perform bounded isolated counterfactual evidence ablations. Deterministic proof replay tests dependency sensitivity; stochastic LLM ablation gives sensitivity evidence, not exact causal attribution. Redundant support and model stochasticity limit interpretation. Evaluation must not alter the canonical decision record.

```mermaid
flowchart TD
  R[Available and retrieved evidence] --> P[Actual presented payload manifest]
  P --> C[Model proposed claims and citations]
  C --> G[Independent grounding and opposition search]
  G --> S[Validated support opposition or unresolved roles]
  G --> I[Actual symbolic derivations and policy checks]
  I --> D[Proof dependency propagation]
  S --> A[EvidenceUseReport]
  D --> A
  B[Optional isolated ablation] --> A
```

Available, retrieved, presented, supported and actual proof-dependency sets are not always nested: symbolic checks may consume evidence never sent to the LLM. Evidence roles are per run/claim/check, not a global Boolean.

| Role | Meaning |
|---|---|
| AVAILABLE | Accessible within selected scope |
| RETRIEVED | Returned by recorded search |
| PRESENTED | Actually supplied to model invocation |
| CLAIMED_SUPPORT | Proposed by model |
| VERIFIED_SUPPORT / VERIFIED_OPPOSITION | Grounded claim relationship |
| RULE_PREMISE | Consumed by executed derivation |
| POLICY_CHECK | Consumed by executed check |
| EXCLUDED | Not used for specified path; reason where meaningful |
| UNRESOLVED | Attribution or relevance not established |

`EvidenceUseRecord`: record_id, workspace_id, run_id, evidence_id, source_version_id, role, claim_id/step_id/invocation_id, path_id, validation state, rationale/diagnostics, event_id. `EvidenceUseReport` aggregates these per decision version; preserve opposition and failed checks separately from supporting proof dependencies.

### Mathematical dependency model

For grounded premise F, Dep(F) = set of source region IDs in its recorded grounding path. For actual operation I with premises F_j and rule R, Dep(I) = union_j Dep(F_j) union Dep(R). For a selected recorded proof path P(D), E_used(D) = union of Dep(I) for I in P(D), including direct grounding leaves. Keep separate paths for alternate derivations; union within one path does not prove minimality, necessity, causal influence, or uniqueness. Record ungrounded assumptions separately.

Example: E1 budget INR 2.5M; E2 approval rule; E3 quantity 35; E4 unit price INR 60k; E5 unrelated marketing report. Cost proof depends on E3,E4; budget check on E1,E3,E4; approval requirement on E2,E3,E4. Selected recommendation justification includes E1–E4; E5 can be retrieved/presented but excluded from this proof. Approval-granted evidence is still unknown. Removing E1 from isolated replay removes that budget proof unless an alternate source supplies it.

Acceptance: exact payload manifest accuracy; claim coverage; evidence attribution precision/recall and proof-dependency fidelity against gold paths; distinguish retrieval/presentation/validation; redundant-evidence and multi-hop cases; verify no unsupported material claim is released. Baseline: citations-only RAG. ALCE/FActScore-style checks and ablation sensitivity are complementary, not equivalent.

References:
- Green, Karvounarakis and Tannen, Provenance Semirings, https://doi.org/10.1145/1265530.1265535
- https://souffle-lang.github.io/provenance
- ALCE, https://aclanthology.org/2023.emnlp-main.398/
- FActScore, https://aclanthology.org/2023.emnlp-main.741/
- Correctness is not Faithfulness in Retrieval Augmented Generation Attributions, title to re-resolve and verify before acceptance
- SelfCite: fine-grained attribution and context ablation, title/publication and version to re-resolve before acceptance

## Phase 1 integration and acceptance

```mermaid
flowchart TD
  Q[User query and session] --> S[DG-01 request formulation]
  D[Supplied documents] --> P[DG-02 source versions and regions]
  P --> X[Neural candidate extraction]
  X --> G[DG-03 operational evidence graph]
  S --> G
  G --> R[Hybrid retrieval and EvidenceBundle]
  R --> C[DG-01 unverified candidate]
  C --> V[Phase 2 grounding and verification]
  V --> A[DG-04 actual operation and derivation trace]
  A --> E[DG-05 evidence dependencies]
  E --> O[Unified decision audit]
  C -.-> A
  R -.-> A
  P -.-> A
```

Instrumentation applies throughout, not just after candidate generation. Ground source claims/rules before using them as established symbolic premises; Phase 2's DG-08 implements the shared grounding service referenced here. Use shared provider gateway, typed FSM, one graph and one canonical ledger; no duplicate retrieval or verification stores.

Phase 1 initial stack: Ollama + authorized Groq/Gemini, LiteLLM candidate, Docling, openpyxl, Python CSV, W3C PROV and Web Annotation-inspired selectors, SQLite + FTS5 + derived local vector index, NetworkX, hybrid RRF, Pydantic, typed interpreter + Z3, OpenTelemetry/OpenInference, hash-chained ledger. Proposed 1–2-hop graph expansion and bounded exception searches. Test all six input formats and two unrelated domains at integration level. No unverified candidate marked verified, no dangling accepted graph references or unauthorized cloud transmissions in tests, no unsupported material claims pass unqualified release. Quantitative thresholds to be fixed before benchmark execution.

---

