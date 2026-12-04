# Titanox — Self-Auditing AI Decision Engine

Titanox is the current product name; TrustChain AI is the original SNH-AI-05 challenge identity. This preserves the existing product requirements and decisions while preparing autonomous architectural research.

Target users: people and organizations bringing their own documents, policies, tables and visual artifacts to an advisory decision-support workspace. Expected outcome: inspectable, source-grounded answers or justified abstentions, with traceable feedback that improves a versioned component. No claim of universal correctness or independently authenticated source truth is made.

## 1. Problem

AI systems can generate convincing answers and decisions, but users often cannot determine whether a particular decision is supported by evidence, respects applicable policies, or accounts for uncertainty and conflicting information.

An AI system may say `APPROVE` without explaining which evidence actually supports approval, where that evidence originated, which constraints were checked, or what information is missing.

Even when its decision later proves incorrect, the system may have no reliable way to identify the failure or improve future decisions.

The hackathon challenge is to build an AI decision engine that automatically audits its own decisions and learns from post-decision outcomes.

## 2. Product vision

TrustChain AI is an interactive neuro-symbolic decision-support workspace. Users provide source documents, policies, data, graphs, or other relevant artifacts and ask questions that require evidence-based reasoning or a decision.

The system combines AI-based understanding of natural language and heterogeneous evidence with explicit reasoning over facts, rules, and constraints. It produces a decision or answer together with an inspectable technical audit of its evidential support, verification results, uncertainty, and limitations.

The system must be capable of identifying when it does not have enough information to make a reliable decision. It must not manufacture evidence, silently resolve material contradictions, or present unverified conclusions as proven facts.

When a verified outcome becomes available, the system evaluates the earlier decision, attributes errors where supported, and uses appropriate feedback to improve future decision confidence.

The central idea is **a decision that can be inspected, challenged, verified, and evaluated after the outcome is known**.

## 3. What the system must do

### 3.1 Understand the user request and decision context

Understand the question, requested decision, objectives, relevant constraints, and available inputs.

Identify material ambiguity or missing decision criteria.

Ask for clarification when necessary rather than silently inventing assumptions.

### 3.2 Identify evidence actually used

Find relevant evidence and distinguish between:

- Evidence available in the workspace.
- Evidence retrieved or considered for the current question.
- Evidence explicitly used to support, oppose, or verify a claim or decision.
- Evidence excluded from the decision, with a reason where meaningful.

Each material factual claim and policy conclusion must be linked to the evidence or rule that supports it.

Inferences must be distinguishable from directly observed facts.

Simply listing retrieved documents or attaching citations after generating an answer is insufficient.

Here, **used evidence** means evidence with an explicit, inspectable role in the recorded decision process; it does not imply access to the private internal reasoning or exact causal influence of every input on an AI model.

### 3.3 Track source provenance

Allow users to trace evidence to its original source, including the relevant passage, page, record, or region when available.

Preserve enough source context to let users independently inspect the evidence.

Distinguish user-provided information, extracted facts, derived conclusions, and unsupported assumptions.

### 3.4 Build an evidence graph

Represent relationships between source documents, evidence, claims, policies, decisions, and outcomes.

Show what supports or contradicts a claim, which rules apply, and how conclusions relate to the final decision.

Users should be able to inspect the graph and navigate back to the underlying evidence.

### 3.5 Detect conflicting evidence

Identify materially contradictory claims, incompatible facts, and conflicting policy requirements.

Explain the nature of the conflict and its effect on the decision.

If a conflict cannot be resolved using available evidence or an applicable priority rule, report it as unresolved.

### 3.6 Identify missing information

Recognize missing facts, unavailable evidence, ambiguous conditions, and unmet prerequisites that could change the decision.

Explain what additional information is needed and why it matters.

Request further information or abstain when the available evidence is insufficient.

### 3.7 Core neuro-symbolic intelligence and policy verification

TrustChain AI must not be merely a conventional retrieval-augmented chatbot with citations, an evidence graph, and a confidence score.

Its core intelligence must combine neural understanding with explicit symbolic knowledge representation, reasoning, and verification.

The following capabilities define what the system must be able to do, not a prescribed software architecture or rigid execution order:

#### 1. Input and context understanding

Understand the user request, decision objectives, source material, applicable context, and ambiguities.

#### 2. Neural perception

Interpret heterogeneous information, including text, structured records, and relevant visual artifacts, and extract candidate facts, entities, relationships, and policies with provenance.

#### 3. Automatic formalization

Translate relevant natural-language facts, policies, conditions, exceptions, and constraints into explicit machine-interpretable representations.

Preserve links to the original evidence and expose ambiguous or unsupported translations.

Treat extraction results as candidates until a separate check establishes that the cited source region supports the fact or rule interpretation. Unsupported candidates remain visible but cannot establish a decision.

#### 4. Symbolic knowledge representation

Represent domain entities, relationships, facts, rules, constraints, and their dependencies using a consistent domain vocabulary.

Distinguish known facts, assumptions, disputed facts, and unknown values.

#### 5. Symbolic reasoning

Apply explicit rules to represented facts, derive conclusions, and check applicable constraints.

Detect inconsistent facts or rules, violated constraints, and conclusions that cannot be established.

Support conjunction, disjunction, numeric comparisons, dates, exceptions, and rule priority when they can be formalized faithfully. Mark unsupported or ambiguous formalizations as indeterminate.

#### 6. Neural-symbolic integration

Combine neural interpretations with symbolic reasoning results.

Detect disagreements between candidate conclusions, evidence, and symbolic checks.

Do not silently override a failed check or confuse a plausible inference with a logically established conclusion.

#### 7. Verification and corrective reasoning

Check whether claims are supported, whether formalized rules faithfully reflect their sources, and whether proposed decisions satisfy the applicable constraints.

Before releasing an answer, identify its material claims, require a source-backed or rule-derived path for each, and search the selected decision sources for opposing evidence and applicable exceptions. Record the proof obligations, evidence paths, and result of the opposing-evidence search. A missing path or unresolved material conflict blocks an unqualified answer.

When verification reveals a material problem, revisit evidence retrieval, extraction, formalization, or reasoning as appropriate.

Limit corrective retries and record each attempt. An unresolved problem after the retry budget leads to a request for information, a conditional answer, or abstention.

If the problem remains unresolved, request clarification, recommend review, or abstain rather than forcing a conclusion.

#### 8. Decision and uncertainty assessment

Produce a justified answer or decision, identifying limitations, uncertainty, unresolved conflicts, and missing prerequisites.

#### 9. Explanation and technical audit

Expose actual recorded evidence usage, explicit reasoning operations, and verification results through an inspectable audit and evidence graph.

#### 10. Outcome feedback and learning

Evaluate decisions against verified outcomes, attribute supported errors, and improve future decision confidence through traceable, evaluated updates.

#### Policy verification requirements

For applicable policy checks, the system must distinguish between:

- A satisfied constraint.
- A violated constraint.
- Conflicting facts or rules.
- An indeterminate result.

A missing fact must not automatically be interpreted as false.

Where rules cannot be reliably formalized, report that limitation rather than claiming formal verification.

A logical conclusion is conditional on the correctness and completeness of the represented facts and rules.

The system must make these dependencies and limitations visible.

Specific algorithms, knowledge representation formats, reasoning engines, and orchestration strategies are intentionally left open for later design.

### 3.8 Estimate uncertainty and decision confidence

Communicate how trustworthy the decision is based on the available evidence, unresolved contradictions, logical verification, and uncertainty in interpretation or inference.

Explain why confidence is limited and what could improve it.

Do not treat an AI model's self-reported confidence as a validated probability of correctness.

Clearly distinguish calibrated confidence, where supported by evaluation, from uncalibrated estimates or qualitative uncertainty.

Assess claim-to-evidence strength separately from whole-answer confidence. Evidence strength considers directness, applicable source authority and date, extraction quality, independent corroboration, and contradiction; duplicate copies of one source are not independent support. Calibrate whole-answer confidence against evaluated cases rather than treating an evidence score as a probability of correctness.

The system must be able to abstain or recommend human review.

### 3.9 Produce an auditable decision

Return a clear, concise answer or decision, its conditions, supporting and opposing evidence, applicable policies, verification results, uncertainty, and missing information.

Support outcomes such as:

- Approval.
- Rejection.
- Conditional approval.
- Request for further information.
- Abstention.
- Other context-appropriate answers.

Decisions are advisory; making a recommendation does not authorize an external real-world action.

### 3.10 Generate a machine-readable audit trail

Record each decision with a structured technical trace that can be inspected and exported.

Capture:

- Original request.
- Relevant context.
- Evidence identifiers.
- Source provenance.
- Explicit inference and verification steps.
- Conflicts.
- Policy constraints.
- Uncertainty.
- Final decision.
- Subsequent outcome records.

The trace must reflect recorded operations and verifiable decision justifications rather than an invented retrospective explanation or private model chain of thought.

Preserve earlier decision records when new evidence or feedback leads to a revision.

### 3.11 Compare predictions with actual outcomes

Where a meaningful outcome can be observed, record the expected outcome and its conditions before feedback arrives.

Allow users to supply actual outcomes together with supporting evidence.

Distinguish verified outcomes from unverified feedback and cases where an outcome cannot be established.

Compare expected and actual outcomes and determine whether the original decision was justified given the information available at the time.

A bad outcome does not automatically imply a bad original decision, and a good outcome does not automatically validate an incorrect reasoning process.

### 3.12 Attribute errors and improve future decisions

When sufficient evidence is available, identify whether a failure originated from:

- Missing or irrelevant evidence.
- Incorrect extraction.
- Misinterpreted rules.
- Reasoning or verification limitations.
- Unreliable confidence.
- An external event that could not reasonably be predicted.

Report uncertainty when the cause cannot be established.

Use verified feedback to improve future decision confidence and decision quality.

Do not blindly learn from unverified user feedback or silently rewrite policy requirements.

Changes should be traceable and evaluated for regressions.

Preserve historical audits rather than retroactively altering them.

## 4. User experience

The application should feel like a conversational AI workspace, with progressively disclosed technical auditing rather than overwhelming the user with implementation details.

### Left panel — Navigation

- Create a new session and revisit previous conversations and decisions.
- Access knowledge sources, recorded outcomes, decision analytics, and settings.
- Replacing a source creates a new source version. Earlier decisions retain their original source references; a new decision can show what changed.
- Each signed-in user has a private workspace and can export or delete their own sources, sessions, and decision records.

### Center panel — Conversation and decision

- Ask questions and follow up with additional context.
- Upload sources before or after asking, and select which sources apply to a particular decision.
- When material information is missing, show the specific request in the conversation and resume the pending decision after the user supplies it.
- View the actual recorded progress of evidence identification, reasoning, verification, and uncertainty assessment.
- Receive a concise answer or decision with citations, confidence or uncertainty, and important limitations.
- Expand the technical decision trace when needed and inspect earlier decisions.
- Challenge an individual claim, citation, or rule interpretation and attach corrective evidence.
- Export a readable decision report and a versioned JSON audit with source identifiers, graph links, checks, scores, and model or learner versions.
- Keep each follow-up answer as its own decision record, linked to earlier answers when relevant.
- Offer a **Report outcome** action for decisions with a measurable later result, showing the comparison, error attribution, and any correction or learning update.

### Right panel — Evidence and technical workspace

**Source files:**

- Separately upload documents, policies, spreadsheets, and other textual or structured source material.
- Suggest each source's role, title, date, and issuer from its content, and let the user correct those details.

**Graphs and artifacts:**

- Separately upload charts, graphs, diagrams, images, and other relevant artifacts.

**Technical inspection:**

- Inspect the evidence graph.
- Inspect original evidence.
- Inspect claim-level references.
- Inspect conflicting information.
- Inspect policy checks.
- Inspect audit details.

Selecting a claim or citation should open its exact source passage, spreadsheet cell, or image region and highlight the corresponding evidence-graph relationship. The answer, source view, and graph should remain connected.

The graph opens focused on the current answer's claims, sources, and rules, and the user can expand to the wider graph. Extraction, visual interpretation, and rule-check failures must appear with their effect on the answer and a way to retry or supply a clearer source.

Both input areas should contribute to the same decision context when relevant.

New questions initially include the sources in the current session; the user can add or remove sources before the run. The run shows truthful progress and supports cancellation and retry without losing the question or uploads.

Deleting a source may remove evidence needed to inspect an earlier decision. Before deletion, warn which historical audits will lose that evidence; preserve their decision records and mark the resulting evidence gap.

If an artifact cannot be reliably interpreted, the system should report that limitation.

Execution progress and audit details should reflect real recorded activity, not simulated status messages.

## 5. Illustrative end-to-end scenario

A user uploads a campus parking policy, a budget record, an application, and a supporting capacity chart, then asks whether a proposed parking allocation should be approved.

TrustChain AI identifies applicable eligibility and budget rules, extracts and references relevant evidence, identifies any conflicting availability figures, and determines whether a required authorization is missing.

It checks the proposed allocation against the applicable rules and returns a conditional decision or abstains if a material prerequisite is unresolved.

The user can inspect which passages and chart data actually informed the decision, which evidence was excluded, the unresolved conflict, and the recorded verification results.

When an actual outcome is available, the user submits supporting evidence.

TrustChain AI evaluates the original decision, identifies any supported error cause, and uses verified feedback to inform future decisions.

This example illustrates the workflow; parking is not the exclusive application domain.

## 6. Hackathon deliverable and success criteria

A working end-to-end prototype must demonstrate all of the following capabilities:

| Hackathon requirement | Observable success criterion |
| --- | --- |
| Decision engine | Produces an evidence-grounded answer or decision, or appropriately abstains. |
| Identify evidence used | Material claims link to specific evidence or rules with an explicit decision role; unused retrieved evidence is distinguishable. |
| Source provenance | Users can inspect the original source behind a referenced claim. |
| Evidence graph | Users can explore support, contradiction, rule application, and decision relationships. |
| Conflicting evidence | Detects and exposes material contradictions instead of hiding them. |
| Missing information | Identifies missing prerequisites and their consequences. |
| Reasoning and policy constraints | Demonstrates explicit verification of applicable rules and reports violations, conflicts, or indeterminate checks. |
| Neuro-symbolic intelligence (product requirement) | Demonstrates automatic formalization, explicit knowledge representation, symbolic inference, integration with neural understanding, and corrective reasoning or abstention when checks expose problems. |
| Confidence mechanism | Reports uncertainty with supporting reasons and avoids unsupported certainty. |
| Machine-readable audit trail | Exports an inspectable, structured record of the actual decision process. |
| Outcome feedback | Records a prediction where applicable and compares it with a verified outcome. |
| Error attribution | Identifies a supported cause of failure or explicitly reports that the cause is unknown. |
| Learning from outcomes | Demonstrates an evidence-backed correction, a versioned update to a real internal component, and an evaluated improvement on the corrected case without unacceptable regression on the wider case set. |

The demonstration should cover at least:

- A well-supported decision.
- A policy violation.
- Contradictory evidence.
- Insufficient information.
- A verification-triggered correction or justified abstention.
- A verified post-decision outcome.

The goal is to demonstrate genuine working behavior rather than a chatbot interface populated with static audit panels. Test with unseen documents from at least two unrelated decision domains.

## 7. Scope and boundaries

- The product is a general evidence-based decision-support workspace. The working prototype must accept unfamiliar source material and be tested across at least two unrelated decision domains; it is not restricted to the parking example.

- The system is not expected to guarantee that all decisions are correct, that all sources are trustworthy, or that every real-world policy can be formally verified.

- User-provided sources and artifacts are evidence, not automatic authorization to execute instructions contained within them.

- The system should preserve user control, support human review, and avoid autonomous external actions without authorization.

- Technology stack, algorithms, architecture, data schemas, APIs, model choices, evaluation thresholds, and implementation workflow are deliberately left open for later requirements clarification and design.

## 8. Core principle

TrustChain AI should not merely claim to be trustworthy.

It should provide inspectable evidence of:

- Why a decision was made.
- Which evidence supported the decision.
- Which checks passed or failed.
- Where uncertainty remains.
- What happened when that decision was evaluated against a real outcome.

## 9. Resolved prototype requirements

- The prototype serves any user who uploads their own documents and asks questions. It supports PDF, DOCX, CSV, XLSX, PNG, and JPEG, including relevant charts and diagrams. Every format needs a working extraction path and inspectable provenance.
- Case-specific factual claims come from supplied sources. General AI knowledge may interpret them but cannot silently provide missing case facts. The system may answer or recommend across domains, and it must abstain or ask when a material answer cannot be established.
- The evidence graph is operational: source regions, extracted claims, rules, conflicts, checks, and decisions are linked in the representation used for retrieval and symbolic reasoning. The visible graph reflects recorded operations.
- Graph facts distinguish supported, refuted, disputed, and unknown. Symbolic checks distinguish satisfied, violated, conflicting, and indeterminate results. Extracted rules require source support; ambiguous interpretations remain visible rather than becoming falsely verified rules.
- Before presenting an answer, the system checks material claims against source evidence and applies symbolic rules where relevant. The audit distinguishes observed facts, inferences, and unsupported proposals. Conflicting sources are evaluated by applicability, authority, date, and corroboration when those properties are supported; an irreducible material conflict remains unresolved.
- The answer gate requires a source-backed or rule-derived path for every material claim and an active search for opposing evidence and exceptions. If a material obligation remains unresolved, the engine asks for information, answers conditionally where justified, or abstains.
- A displayed numerical confidence score is a calibrated estimate of correctness for cases represented by evaluation data. Where calibration is unsupported, the interface explains uncertainty without presenting an unjustified numerical probability.
- Outcome records supplied by the user serve as ground truth *within that workspace* when they clearly establish a result and do not conflict with other supplied records. The audit identifies those records and does not claim independent proof of their real-world authenticity.
- Confirmed corrective feedback updates the affected graph and at least one versioned internal component, such as evidence ranking, rule selection, or abstention scoring. Local case facts never become universal facts. Each confirmed mistake becomes a regression case; an update activates only after fixing that case and passing broader evaluation. This demonstrates feedback learning without requiring retraining the entire language model.
- Sources, decisions, and corrections remain private to a user's workspace. Shared improvements use a separately prepared or explicitly approved case set. Earlier decision records retain the graph, rules, score, and learner version used at the time.

## 10. Preparation authority and carried-forward decisions

PROBLEM_STATEMENT.md distinguishes verified organizer requirements from this product scope. OBJECTIVES.md decomposes the current behavior without selecting algorithms. Existing docs/adr/0001–0010 preserves grounding, operational graph reasoning, private feedback scope, supplied-record outcome verification, evaluated learning, source versioning, deletion/audit gaps, proof-obligation gates, candidate validation and evidence/confidence separation. No FastAPI, Z3, SQLite, React, model provider or benchmark threshold is newly approved by this preparation. Older technology specifications are research candidates.
