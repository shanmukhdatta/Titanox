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

# Phase 1 — Decision and evidence foundation (continued)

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

# Phase 2 — Verification and validation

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

# Phase 3 — Trust and decision reliability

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

# Phase 4 — Decision accountability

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

# Phase 5 — Feedback and continuous improvement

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

# Complete Titanox design — All five phases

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
