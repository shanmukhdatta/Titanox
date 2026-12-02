# TrustChain AI reasoning engine design

Status: proposed design for review

## Intent

Build the general-purpose self-auditing decision engine described in [IDEA.md](../../IDEA.md). A user supplies unfamiliar documents and a question; the engine returns an answer or justified abstention whose material claims, rule checks, uncertainty, and later corrections can be inspected. The prototype must exercise a real graph-based retrieval and symbolic reasoning pipeline across at least two unrelated domains and all agreed input formats.

## Approaches

1. **LLM answer plus LLM judge.** Fast to assemble, but a judge can repeat the answerer's mistakes and cannot establish formal policy compliance or faithful evidence use.
2. **Provenance graph, source grounding, and symbolic checks — selected.** AI interprets heterogeneous sources; validated claims and rules enter an operational graph; a symbolic evaluator checks supported rules; a separate answer gate checks each material claim and searches for opposing evidence. This costs more processing and leads to honest abstentions.
3. **Formal proof of every natural-language question.** Provides strong guarantees only after complete, correct formalization. Arbitrary uploaded documents and open-ended questions cannot reliably meet that premise, so this is unsuitable as the general prototype contract.

## Core data model

- **SourceVersion**: immutable content identity, owner, source role, title, issuer, date, and extraction status.
- **SourceRegion**: exact page and passage, table cell/range, or image region within a SourceVersion; extraction method and quality are recorded.
- **CandidateClaim**: subject, predicate, value, polarity, time/scope qualifiers, origin type (user-provided, extracted, derived, or assumption), and linked SourceRegions. It starts unvalidated.
- **ValidatedClaim**: candidate plus grounding verdict and evidence links. It may be supported, refuted, disputed, or unknown; multiple independent claims may describe the same subject.
- **Rule**: source-backed conditions, conclusion, exceptions, applicability scope, and any evidenced priority. Its original wording and formal translation remain linked. Ambiguous or unsupported translations cannot pass a formal check.
- **ReasoningStep**: inputs, operator, output, and rule identity. It creates a reproducible proof path through the graph.
- **DecisionRecord**: frozen question, selected source versions, graph snapshot or stable node references, available/retrieved/used/opposing/excluded evidence roles and meaningful exclusion reasons, rule checks, repair attempts, material claims, final answer, confidence status, and model/learner versions.
- **OutcomeRecord**: later uploaded result region, verified/unverified/conflicted status relative to supplied records, comparison with the original prediction, and any correction or learning version; its graph links connect the outcome to the decision and result evidence.

These are conceptual records, not a mandated database schema.

## Decision pipeline

1. **Interpret the request.** Identify the requested answer or action, decision criteria, expected measurable outcome when one exists, ambiguity, and proof obligations. Ask before proceeding when a missing criterion could change the decision.
2. **Ingest selected sources.** Extract text, tables, and visual information from PDF, DOCX, CSV, XLSX, PNG, and JPEG. Preserve source versions and regions. A failed or low-quality extraction is recorded and cannot silently become a fact.
3. **Propose graph content.** AI proposes entities, claims, relationships, and policy rules with exact source links. Normalize entities carefully so similar names or dates do not silently merge distinct cases. Keep source role, authority, temporal scope, and qualifiers.
4. **Ground candidates.** Check each material candidate against its original region in a separate verification operation. For rules, check conditions, exceptions, thresholds, and scope against the policy wording. Reject unsupported translations from the executable rule set; retain them as visible candidates.
5. **Retrieve and challenge.** Search the selected sources and graph for direct support, applicable rules, counterclaims, exceptions, and conflicting versions. Record queries, retrieved candidates, and which items were actually used. Duplicate copies of one origin count as one corroborating source.
6. **Reason symbolically.** Evaluate rule conditions using four fact states: supported, refuted, disputed, unknown. Implement conjunction, disjunction, negation, numeric and date comparisons, exceptions, and source-backed priority. A check returns satisfied, violated, conflicting, or indeterminate with its proof path. A missing value is unknown, never automatically false. Priority may resolve a conflict only when the source or corrected metadata establishes it.
7. **Draft and self-audit.** Compose the answer from graph results. Decompose it into material claims; require a source-backed or rule-derived path for each. Check whether the wording preserves conditions and uncertainty. Search again for opposing evidence and exceptions. If a material check fails, retry only the affected retrieval, extraction, or formalization step within a bounded budget. Log every attempt.
8. **Gate the answer.** Release an unqualified answer only if its material proof obligations pass. Otherwise give a conditional answer where justified, request missing information, recommend review, or abstain. Show the reason and the exact blocking obligation.
9. **Record and present.** Freeze the decision record and render the concise answer, source citations, rule results, uncertainty, focused graph, and exportable JSON/readable report from that same record. The displayed progress corresponds to recorded operations.

## Evidence score and decision confidence

An evidence score ranks one region's support for one claim. Inputs include directness of the passage, extraction quality, applicable authority, temporal relevance, independent corroboration, and contradiction. The score and components must be inspectable. It is a retrieval and support assessment, not the probability that the final answer is correct.

Whole-decision confidence uses evaluated cases and features such as proof-obligation coverage, rule results, unresolved conflicts, extraction quality, and evidence support. A held-out set calibrates the estimate. Show a numeric probability only for question types and domains where calibration was evaluated; otherwise show qualitative uncertainty. Detect obviously unfamiliar or poorly extracted cases and favor review or abstention. A score never overrides a failed material rule or an unresolved proof obligation.

## What verification can establish

- **Logical validity:** the conclusion follows from the represented facts and rules. This can be checked deterministically.
- **Source grounding:** the represented facts and rules are supported by selected source regions. AI-assisted grounding remains fallible, so the audit states the supporting passages and limitations.
- **Real-world truth:** uploaded documents alone cannot establish authenticity. The engine treats consistent uploaded result records as ground truth only within the user's workspace.
- **Prediction accuracy:** only a later outcome record can establish whether a recorded prediction matched the reported result. A poor outcome does not alone prove the original decision was unjustified.

## Feedback and learning

When a user challenges a claim or a verified outcome reveals an error, keep the original decision record intact. Confirm a correction only when a grounding check finds clear support in supplied source regions without an unresolved material conflict. Unsupported or conflicting feedback remains disputed. Identify the failed stage when supported, then repair the affected workspace graph. Confirmed errors become regression cases. Update at least one versioned internal component that affects future decisions, such as evidence ranking, rule selection, or abstention. Activate a new version automatically only after it fixes the corrected case and passes the broader prepared evaluation set; otherwise reject it. Local case facts never become universal facts; shared learning uses only prepared or explicitly approved cases. A corrected regression case proves that specific mistake was fixed for the evaluated version, not that similar mistakes are impossible.

## Acceptance checks

- Run unseen cases from at least two unrelated domains, including all six supported file types and a chart or diagram with inspectable source regions.
- Demonstrate a supported answer, a violated policy, conflicting evidence, missing information, a verification-triggered repair or abstention, and a later uploaded outcome.
- For each case, inspect the actual graph retrieval, candidate grounding, symbolic proof path, opposing-evidence search, answer gate, and exported decision record.
- Confirm a corrective-feedback case changes a real versioned component, fixes its regression case, and does not create an unacceptable regression on the prepared set.
- Confirm the user can navigate from a claim to its source, see why a confidence number is or is not shown, and inspect original records after a correction.

## Implementation choices left to the builder

Select models, storage, a rule engine, a graph index, calibration method, retry budget, thresholds, and deployment within the behavior above. Record chosen thresholds and model versions. Do not claim formal verification for a rule the system could not formalize faithfully. The product remains advisory and does not execute external decisions.
