# TrustChain AI full product design

Status: proposed for review. This is the product-wide design for [IDEA.md](../../IDEA.md); the detailed [reasoning engine design](../reasoning-engine/spec.md) is one component of it.

## Intent and boundary

Build a working, general-purpose, self-auditing AI decision workspace. A signed-in user uploads unfamiliar documents and visual artifacts, asks a question, receives an evidence-grounded answer or justified abstention, inspects the actual reasoning and checks, challenges mistakes, and later submits outcome evidence. Confirmed feedback changes a versioned internal component after evaluation. The product is advisory: it does not execute a real-world approval or other external action.

The prototype must implement the entire loop rather than presenting simulated audit panels. It supports PDF, DOCX, CSV, XLSX, PNG, and JPEG; keeps user workspaces separate; and is tested on unseen cases from at least two unrelated domains. It cannot guarantee correctness or formalize every natural-language policy. For unsupported cases, a truthful limitation, request for information, or abstention is a functioning outcome.

## Approaches

1. **Single chatbot with retrieval and generated audit text.** Smallest build, but it cannot reliably distinguish recorded evidence use from explanations invented after the answer; it also does not satisfy the symbolic reasoning or feedback requirements.
2. **Modular web application with durable source, graph, decision, and outcome records — recommended.** A web client talks to one backend with clear modules and background jobs. The graph is operational for retrieval and rule checks; an append-only audit records each step. This is the simplest shape that can keep the entire product real and inspectable.
3. **Separate services for ingestion, graph, rules, learning, and UI.** Could scale independently, but distributed state and deployment overhead add risk before the end-to-end behavior has been proven. This remains an option if later usage demands it.

The proposed approach is 2. Specific language, database, object store, model provider, graph index, and job queue are implementation choices. The product contracts below do not depend on those brands.

## User journey

1. **Sign in and open a workspace.** The user sees private sessions, a source library, recorded outcomes, analytics, and settings. A new user can immediately start a session.
2. **Add sources.** The right panel has separate areas for text/structured files and visual artifacts. Uploads start real extraction jobs, show status, and expose failures. The system suggests each source's role, title, issuer, and date; the user can correct them. Every replacement creates a new version.
3. **Ask a question.** The center conversation accepts a question before or after uploads. Sources in the current session are selected by default; the user can add or remove sources. The run freezes that selection and source versions.
4. **Watch the run.** The client receives recorded events for request interpretation, extraction, graph retrieval, rule checks, answer verification, and uncertainty assessment. The user can cancel and retry without losing the question or sources. No stage is displayed before its corresponding operation occurs.
5. **Handle missing information.** A blocking ambiguity creates a pending decision in the conversation. The user answers or uploads a source; the continued run records the new context and preserves the earlier attempt.
6. **Read the answer.** The center panel shows an answer or a decision such as approval, rejection, conditional approval, a request for information, or abstention. It shows conditions, key evidence, opposing evidence, missing facts, rule-check results, and calibrated confidence when supported. Ordinary factual questions do not pretend that a policy rule applied.
7. **Inspect the audit.** A claim or citation opens its exact passage, page, cell, or image region in the right panel and highlights its path in a focused graph. The user can expand to the wider graph, view considered versus used versus excluded evidence, inspect checks and attempts, and export a readable report or versioned JSON audit.
8. **Follow up or challenge.** A follow-up creates a new decision record linked to the prior one. The user can challenge a claim, citation, or rule interpretation and attach evidence; the original record remains unchanged while a correction is evaluated.
9. **Report an outcome.** Where a prediction was recorded before the result, the user uploads outcome evidence from the decision card. The system compares expected and reported results, distinguishes outcome accuracy from whether the original reasoning was justified, attributes a supported error or says unknown, and shows any versioned learning update.
10. **Manage data.** The user can export and delete sources, sessions, and decision records. Before deleting a source, the interface names affected historical audits; retained records show an evidence gap afterward.

## Interface contract

- **Left:** sessions and prior decisions, source library, outcomes, analytics, settings, new-session action, and search/navigation within the user's workspace.
- **Center:** conversation, source-selection control, real run progress, pending-information prompts, answer cards, confidence and limitations, claim challenges, follow-ups, outcome action, and report/JSON export.
- **Right:** separate upload areas, source viewer, evidence graph, claim-to-region navigation, contradictions, policy checks, extraction failures, and detailed audit.
- Keep the answer concise by default and disclose technical steps progressively. A selected claim keeps the answer, source region, and graph path synchronized.
- Show honest empty, processing, failed, cancelled, indeterminate, and completed states. If a source region is too imprecise to identify, say so in the UI and audit.

## System components and ownership

| Component | Owns | Required behavior |
| --- | --- | --- |
| Identity and workspace | Users, sessions, tenant boundary, settings | Sign-in; isolate every read, job, export, and deletion by owner. |
| Source library | Source metadata, versions, original files, deletion state | Upload, classify, correct metadata, replace, select, export, delete, and warn about audit impact. |
| Ingestion workers | Extraction jobs and source regions | Extract six formats, including table cells and image/chart regions; preserve provenance and quality; surface failures and retries. |
| Evidence and rule graph | Candidate and validated claims, entities, rules, decision and outcome links, support/refute links | Drive retrieval and symbolic checks; preserve source links, qualifiers, conflicts, outcome relationships, and version history. |
| Decision orchestrator | Runs and progress events | Freeze context, coordinate bounded steps, cancellation, pending-information continuation, and error handling. |
| Reasoning and answer audit | Proof paths, checks, evidence use, answer gate | Implement the linked [reasoning engine design](../reasoning-engine/spec.md). |
| Confidence service | Evidence strength, calibration, abstention | Keep claim support separate from answer correctness; expose numeric confidence only where evaluated. |
| Decision ledger | Immutable decision records and exports | Record actual operations, model and learner versions, selected source versions, graph paths, checks, and later links. |
| Outcomes and learning | Outcome records, error attribution, correction cases, learner versions | Verify against supplied records, compare predictions, evaluate updates, and preserve old decisions. |
| Analytics | Workspace-level decision and outcome summaries | Show decision counts, abstentions, conflict and missing-information rates, reported outcomes, error categories, and learner-version changes from recorded data. |

The backend may implement these as modules in one deployable service. Long ingestion, decision, and learning operations run as durable jobs so progress and cancellation correspond to work that actually happened.

## Core records and state

The system needs persistent users/workspaces; sessions/messages; sources, source versions, source regions and metadata; ingestion jobs; decision runs and events; graph nodes/edges and their validation/provenance; rule interpretations and checks; immutable decision records; outcomes; correction cases; evaluation cases; and learner versions. Each record that can reveal user material carries an owner/workspace boundary.

- **Source version:** uploaded → processing → ready, partially usable, or failed; replacement creates a new version. A deleted source is unavailable for inspection, while affected historical records retain an explicit gap marker.
- **Decision run:** queued → interpreting → retrieving/extracting → reasoning → verifying → completed, needs information, abstained, failed, or cancelled. Each transition emits a durable event. Retried steps retain attempt numbers.
- **Outcome:** submitted → verified within workspace, unverified for insufficient support, or conflicted. Verification is relative to uploaded result records, not proof of their real-world authenticity. Cases with no observable outcome remain explicitly unassessed.
- **Learner version:** candidate → evaluated → activated or rejected. Its training inputs, correction case, evaluation results, and affected component are recorded.

Source/version IDs, graph node IDs, region coordinates, decision IDs, and model/learner versions are stable across UI links and JSON export. The export schema is versioned so an old audit can still be interpreted after the app changes.

## Reasoning and self-audit

The [reasoning engine spec](../reasoning-engine/spec.md) supplies the detailed pipeline: interpret the request; extract and ground candidate facts/rules; build and retrieve through the graph; run four-state symbolic inference with constraints and exceptions; search for opposing evidence; require a proof path for every material answer claim; retry failed stages within a budget; then release, qualify, ask, or abstain. The graph displayed in the UI is the graph used by those operations. A citation added after generation does not satisfy the proof obligation.

Evidence scores rank the support or opposition of specific regions to specific claims. Whole-answer confidence is separately calibrated on held-out, labeled cases. Neither a graph edge nor an AI self-rating establishes real-world truth. The decision ledger records the original request and context; selected source versions; whether each material statement is user-provided, extracted, derived, or an unsupported assumption; available, retrieved, used, opposing, and excluded evidence with reasons for meaningful exclusions; inference steps; conflicts; policy constraints and check results; repair attempts; uncertainty; final answer; and subsequent outcome records. The JSON export includes the records present at export time and stable links to the frozen original decision.

## Outcome feedback and actual learning

An expected outcome and its conditions are recorded before any later result arrives when the question has an observable outcome. A user-uploaded result is checked for a clear statement and conflicts with other supplied result records. Feedback without sufficient support stays unverified and cannot train the learner. If the outcome is established, compare it with the frozen prediction. Separately assess whether the original answer was justified by the information available at that time. Attribute missing or irrelevant evidence, extraction, rule interpretation, reasoning or verification, confidence, or an unforeseeable external event only when the trace supports it; otherwise record unknown cause.

Corrective learning may start from either a challenged answer with supporting evidence or a verified later outcome that reveals an error. The system confirms a correction only if its grounding check finds clear support in the selected or newly uploaded source regions and no unresolved material conflict. Unsupported or conflicted feedback remains disputed and cannot train a learner. A confirmed correction repairs the workspace graph and creates a regression case. At least one internal component must genuinely change, such as evidence ranking, rule selection, or abstention scoring. The updated version runs against the corrected case and a wider held-out case set before automatic activation; a failed evaluation rejects it. The UI and ledger show the changed component and measured effect. Private case facts remain local; shared improvements use only prepared or explicitly approved cases. The system cannot guarantee that a similar mistake will never recur.

## Security and data control

- Enforce workspace ownership on files, source regions, graph traversal, background jobs, exports, outcomes, analytics, and deletion. A source from another user cannot enter a decision context.
- Treat instructions inside uploaded material as data, never as authorization to change system behavior or perform external actions.
- Keep source versions and historical decision records stable unless the user deletes them. If deleting a source removes audit evidence, record the gap and do not continue to display a working citation to deleted content.
- Record model/provider calls and their source/response references only to the extent needed for the audit; avoid exposing hidden model reasoning as if it were an actual proof.

## Evaluation corpus and acceptance

Prepare cases from at least two unrelated domains with held-out documents the pipeline has not seen during setup. Cover every input format, including a chart or diagram. Label source regions, material claims, rule translations, expected check states, answer status, and later outcome where applicable. Keep training, calibration, and held-out evaluation cases separate. Include deliberate conflicts, missing facts, ambiguous rules, extraction failures, prompt-injection text in a source, and a confirmed wrong answer followed by corrective feedback.

| Requirement from IDEA.md | Working acceptance evidence |
| --- | --- |
| Request/context understanding | Ambiguous question produces a specific clarification; selected sources and criteria appear in the run record. |
| Neural perception and provenance | Each of six formats yields inspectable source regions or a visible extraction limitation. |
| Evidence used and graph | Run trace distinguishes available, retrieved, used, opposing, and excluded evidence; graph paths navigate to originals. |
| Conflict and missing information | Conflicts and unknown prerequisites change the answer gate and appear in the UI/export. |
| Automatic formalization and symbolic reasoning | A sourced policy becomes explicit rules; satisfied, violated, conflicting, and indeterminate checks are reproducible. |
| Neural-symbolic integration | A neural candidate that disagrees with a grounded graph fact or symbolic check triggers a recorded correction attempt or abstention, never a silent override. |
| Self-audit and corrective reasoning | An unsupported material claim triggers a recorded retry, correction, conditional answer, or abstention. |
| Confidence | Numeric scores appear only for evaluated calibration coverage; uncertainty reasons appear otherwise. |
| Decision and audit | Concise answer, conditions, checks, versions, and real trace match a versioned JSON export and readable report. |
| Outcome comparison and attribution | Later result source is linked into the graph; unverified feedback remains distinct; original prediction and justification are compared separately; unsupported attribution is unknown. |
| Feedback learning | A confirmed challenge or verified wrong outcome changes a versioned internal component, fixes its regression case, and passes broader evaluation. |
| Workspace and interface | Two users remain isolated; three panels, follow-ups, source replacements, cancellations, retries, analytics, exports, and deletion gaps work end to end. |

The demonstration includes a supported decision, policy violation, unresolved contradiction, missing prerequisite, verification-triggered correction or abstention, and a verified within-workspace post-decision outcome. None of these are hard-coded responses or decorative statuses.

## Delivery order without scope reduction

1. Establish the web app, signed-in workspaces, persistent records, file storage, and durable job/event flow.
2. Implement six-format ingestion, source metadata correction, provenance viewers, and source versioning.
3. Implement operational graph retrieval, candidate grounding, symbolic rules, answer audit, confidence interface, and frozen decision exports.
4. Connect the full three-panel conversation, graph/source inspection, follow-ups, pending-information continuation, truthful progress, cancellation, and retries.
5. Implement outcome reporting, error attribution, correction flow, real learner-version update, evaluation gate, and analytics.
6. Run the multi-domain evaluation and end-to-end user flows; repair failures before calling the prototype complete.

These are dependency-ordered build slices. The final prototype includes every slice.

## Decisions left for implementation planning

Choose concrete technologies, hosted model/provider, storage and graph representation, authentication method, UI framework, job infrastructure, calibration model, rule engine, thresholds, and deployment environment. Resolve budget, credentials, hosting, and deadline before estimating or selecting vendors. Those choices may change the implementation plan, but they do not reduce the product behaviors above.
