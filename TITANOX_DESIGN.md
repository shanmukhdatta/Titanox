# Titanox — Objective-Level Design Decisions

**Purpose:** Record the user's objective-by-objective methodology selections for Titanox (SNH-AI-05). This is a working design specification, not a replacement for `OBJECTIVES.md`, `IDEA.md`, the carried-forward ADRs, or the independently reviewed architecture/decision ledger.

**Numbering:** The discussion's Objective 01 (Decision Generation) is identified here as **DG-01 / TITANOX-OBJ-001 (discussion ID)**. The existing repository register has 18 stable OBJ IDs and defines OBJ-01 as workspace and source lifecycle. Do not renumber or replace those IDs. The conversational plan of approximately 19 items is a separate design discussion sequence; future items must be cross-mapped before integration.

| Discussion item | Design | Status |
|---|---|---|
| DG-01 — Decision generation | Local-first Structured Candidate Decision Pipeline (SCDP) | User-selected direction; independent review, feasibility and implementation pending |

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
