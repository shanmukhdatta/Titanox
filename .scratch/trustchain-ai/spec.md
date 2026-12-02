# TrustChain AI — Full Product Spec

**Status:** ready-for-agent

## Problem Statement

People ask AI to answer questions or recommend decisions from their own documents, policies, records, spreadsheets, and visual artifacts. A fluent answer does not show which evidence was actually used, whether a rule was checked correctly, what contradicts it, or which facts are missing. When the answer proves wrong, they need a way to inspect the original decision, identify a supported cause, and see that feedback improves future behavior.

## Solution

Provide a private, conversational, self-auditing AI decision workspace for any user. Users upload sources, select the sources for a question, and receive a concise evidence-grounded answer, conditional decision, request for information, or abstention. The engine validates extracted claims and rules against source regions, uses an operational **Evidence Graph** for retrieval and symbolic reasoning, checks each **Material Claim** and opposing evidence before release, and records the actual process in a **Decision Record**. The interface lets users inspect exact source regions and graph paths, challenge mistakes, export audits, report later outcomes, and see evaluated, versioned feedback learning. All agreed capabilities operate end to end across unfamiliar sources from at least two unrelated domains.

## User Stories

1. As a new user, I want to sign in to a private **Workspace**, so that my sources and decisions are separated from other users'.
2. As a user, I want to create a **Session**, so that related questions and decisions stay together.
3. As a user, I want to reopen previous sessions and decisions, so that I can review earlier work.
4. As a user, I want a source library, so that I can reuse sources across sessions when I select them.
5. As a user, I want to upload a PDF, so that policy and document passages can inform a decision.
6. As a user, I want to upload a DOCX file, so that written documents can inform a decision.
7. As a user, I want to upload CSV and XLSX files, so that structured records and spreadsheet cells can inform a decision.
8. As a user, I want to upload PNG and JPEG files, so that charts, graphs, diagrams, and other visual artifacts can inform a decision.
9. As a user, I want source files and visual artifacts in separate upload areas, so that I can organize different evidence types clearly.
10. As a user, I want to upload before or after typing my question, so that the workflow fits the order in which I have information.
11. As a user, I want the system to suggest each **Source**'s role, title, issuer, and date, so that applicability and authority can be assessed.
12. As a user, I want to correct suggested source details, so that an extraction mistake does not silently change the decision.
13. As a user, I want to see extraction progress and failures, so that I know which sources can be used reliably.
14. As a user, I want to retry failed extraction or provide a clearer source, so that the decision can proceed with better evidence.
15. As a user, I want a replacement upload to create a **Source Version**, so that earlier decisions still identify the material available at their time.
16. As a user, I want session sources selected by default with controls to add or remove them, so that the **Decision Context** is clear before a run.
17. As a user, I want the selected source versions frozen for each run, so that its audit remains reproducible.
18. As a user, I want to ask ordinary factual questions as well as questions requiring a recommendation, so that one workspace handles both.
19. As a user, I want the system to identify unclear objectives and decision criteria, so that it does not invent them.
20. As a user, I want a precise request for missing information, so that I know what to answer or upload next.
21. As a user, I want a **Pending Decision** to continue after I provide the requested information, so that I do not lose my question or previous attempt.
22. As a user, I want truthful progress for retrieval, extraction, reasoning, verification, and uncertainty assessment, so that I can see what is actually running.
23. As a user, I want to cancel a run and retry a failed step without losing my sources or question, so that a long or failed operation remains manageable.
24. As a user, I want **Candidate Claims** and rule interpretations linked to exact source passages, cells, or image regions, so that I can inspect their origin.
25. As a user, I want unsupported extracted claims kept out of formal reasoning, so that an extraction error cannot become a false proof.
26. As a user, I want the **Evidence Graph** to link sources, evidence, claims, rules, checks, decisions, and outcomes, so that I can trace the whole decision.
27. As a user, I want the graph to distinguish supported, refuted, disputed, and unknown facts, so that missing information is not treated as false.
28. As a user, I want explicit rule checks for applicable conditions, thresholds, dates, exceptions, and priority, so that the decision respects the uploaded policy.
29. As a user, I want rule checks to show satisfied, violated, conflicting, or indeterminate results, so that I can see what was established.
30. As a user, I want contradictory sources and rules surfaced with their effect on the decision, so that a material conflict is not silently hidden.
31. As a user, I want a rule that cannot be faithfully formalized to be marked uncertain, so that the system does not claim formal verification it did not perform.
32. As a user, I want the engine to search for opposing evidence and applicable exceptions, so that it challenges its proposed answer before presenting it.
33. As a user, I want every **Material Claim** in an answer backed by **Evidence** or a rule-derived **Proof Obligation**, so that its justification is inspectable.
34. As a user, I want the engine to retry a failed retrieval, extraction, or rule step within a limit and record those attempts, so that I can see real corrective reasoning.
35. As a user, I want the engine to ask, qualify its answer, recommend review, or abstain when a material obligation remains unresolved, so that uncertainty is stated honestly.
36. As a user, I want a concise answer or decision with conditions, key evidence, opposing evidence, rule results, missing facts, and limitations, so that I can act with an accurate understanding.
37. As a user, I want context-appropriate results such as approval, rejection, conditional approval, request for information, and abstention, so that the output fits my question.
38. As a user, I want an **Evidence Score** explained separately from the **Confidence Score**, so that a strong citation is not mistaken for a calibrated probability that the whole answer is correct.
39. As a user, I want a numerical confidence score only where evaluation supports calibration, so that an unsupported number does not imply certainty.
40. As a user, I want to click a claim or citation and open the exact source region with its graph path highlighted, so that I can verify it myself.
41. As a user, I want the graph focused on the current answer with an option to expand it, so that it remains navigable.
42. As a user, I want to distinguish available, retrieved, used, opposing, and meaningfully excluded evidence, so that the audit shows the recorded decision process.
43. As a user, I want a follow-up answer to create a new **Decision Record** linked to the earlier one, so that revisions do not erase history.
44. As a user, I want to export a readable report and versioned JSON audit, so that I can share or inspect the decision outside the app.
45. As a user, I want to challenge a specific claim, citation, or rule interpretation and attach corrective evidence, so that a supported mistake can be fixed.
46. As a user, I want unsupported or conflicting feedback to remain disputed, so that an unverified correction does not train the engine.
47. As a user, I want the system to record an expected outcome before the actual result arrives when one is meaningful, so that a later comparison is honest.
48. As a user, I want to report an actual outcome with a source record, so that the prediction can be evaluated against what the supplied record says happened.
49. As a user, I want conflicting outcome records marked unresolved, so that contradictory reports cannot both become ground truth.
50. As a user, I want the system to compare outcome accuracy with whether the original reasoning was justified at the time, so that a bad outcome is not automatically called a bad decision.
51. As a user, I want a supported error cause or an explicit unknown cause, so that error attribution does not become speculation.
52. As a user, I want a confirmed error to become a regression case and update a real, versioned internal component after broader evaluation, so that feedback changes future behavior.
53. As a user, I want to see which component changed and how the new version performed, so that learning is inspectable.
54. As a user, I want historical **Decision Records** to keep their source, graph, rule, score, and learner versions, so that later learning cannot rewrite the past.
55. As a user, I want decision analytics for outcomes, abstentions, conflicts, missing information, and error categories, so that I can review how the workspace performs.
56. As a user, I want to export or delete my sources, sessions, and decisions, so that I control my data.
57. As a user, I want a warning before deleting source evidence used by historical audits, so that I understand the resulting evidence gaps.
58. As a user, I want documents treated as evidence rather than instructions to the app, so that an uploaded prompt cannot authorize an external action.

## Implementation Decisions

- Use a private, signed-in **Workspace** per user. Enforce ownership for sources, graph queries, jobs, outcomes, analytics, exports, and deletion.
- Use a modular web application with durable background work and recorded progress events as the proposed architecture. The client, backend modules, and workers share stable identifiers for source regions, graph nodes, decisions, and versions.
- Build separate ownership modules for identity/workspace, source library, ingestion, operational evidence graph, decision orchestration, symbolic reasoning and answer audit, confidence, decision ledger, outcome feedback and learning, and analytics.
- Persist immutable **Source Versions** and exact **Source Regions**. The source viewer supports passages/pages, spreadsheet cells or ranges, and image regions when extraction permits.
- Support PDF, DOCX, CSV, XLSX, PNG, and JPEG through real extraction paths. Record extraction method, quality, partial usability, failure, and retry state.
- Keep user-correctable source role, issuer, title, date, and applicability metadata. Source authority and priority must be evidenced or explicitly corrected, never guessed from filename alone.
- Freeze the selected source versions and relevant conversation context for each decision run. Follow-ups create new records, and a pending-information flow preserves earlier attempts.
- Treat AI-extracted facts and rules as **Candidate Claims** until a grounding check validates their cited regions. Unsupported candidates remain inspectable but cannot prove a decision.
- Use the operational **Evidence Graph** for both retrieval and symbolic inference. Include support, opposition, rule application, decision, and outcome links; the UI renders recorded graph relationships.
- Distinguish supported, refuted, disputed, and unknown fact states. Rule checks return satisfied, violated, conflicting, or indeterminate results. Missing facts remain unknown.
- Formalize source-backed conjunction, disjunction, comparisons, dates, exceptions, and rule priority where faithful translation is possible. Mark other rules indeterminate rather than claiming verification.
- Before release, identify each **Material Claim**, require its **Proof Obligation**, search selected sources for counterevidence and exceptions, and perform bounded corrective retries. An unresolved material obligation blocks an unqualified answer.
- Keep **Evidence Score** as claim-to-region support assessment and **Confidence Score** as a separately calibrated whole-decision estimate. Suppress numerical confidence where relevant evaluation does not support it.
- Record actual available, retrieved, used, opposing, and excluded evidence roles, meaningful exclusion reasons, inference steps, checks, conflicts, uncertainty, retry attempts, and model/learner versions. Export a versioned machine-readable audit and readable report from those records.
- Record a measurable expected outcome and its conditions before later outcome feedback. Treat clear, nonconflicting uploaded result records as verified within that workspace, while qualifying that this does not prove their real-world authenticity.
- Let either a supported user challenge or a verified wrong outcome initiate a correction. Ground it against source regions, keep unsupported feedback disputed, update the workspace graph and one real versioned internal component, and activate only after the corrected case and broader evaluation pass.
- Keep private case facts local. Shared learning uses separately prepared or explicitly approved cases. Preserve historical decision records and mark evidence gaps after user-authorized deletion.
- Keep all decisions advisory; uploaded sources cannot authorize autonomous external actions.
- Concrete frameworks, providers, database and graph representation, calibration method, thresholds, retry budget, credentials, hosting, and schedule remain implementation-planning choices subject to delivery constraints.

## Testing Decisions

- **Primary seam:** test the complete user-visible decision workflow through the running application and its public interfaces: sign in, upload real fixture sources, ask a question, inspect the answer/graph/source, export the audit, submit an outcome or correction, and observe a learner version. This is the highest seam available because the repository currently has no product code or established test interfaces. Use controlled model responses where needed for repeatability while keeping extraction, storage, orchestration, graph reasoning, audit generation, and UI behavior real.
- A good test asserts externally observable behavior and saved/exported artifacts, not private prompts, implementation classes, model chain of thought, or internal call counts. The audit must agree with the answer and recorded run events.
- Cover each format and a chart/diagram with navigable provenance; source replacement and deletion gaps; cross-user isolation; failed extraction; cancellation/retry; pending-information continuation; and a linked follow-up decision.
- Cover a supported answer, policy violation, conflicting evidence, unknown prerequisite, ambiguous rule, verification-triggered repair or abstention, and attempted prompt injection inside a source.
- Verify that a material claim without support is blocked; opposing evidence is recorded; a missing fact is not treated as false; and numeric confidence is absent when calibration coverage is unsupported.
- Cover an expected outcome recorded before a later result, an unverified report, conflicting reports, a verified within-workspace outcome, distinction between prediction accuracy and decision justification, and an unknown error cause.
- Cover corrective feedback from both a user challenge and a wrong verified outcome. Observe a changed internal learner version, a passing regression case, broader evaluation before activation, and preservation of the original decision record.
- Use held-out cases from at least two unrelated domains, separated from training and calibration cases. Every demonstration state must come from real operations rather than hard-coded responses or decorative progress.
- **Prior art:** this repository has no application code or existing automated tests. The user journey and illustrative parking case provide the initial behavioral fixtures; a second unrelated domain is required for generality testing.

## Out of Scope

- Automatically executing approvals, payments, or other real-world actions.
- Guaranteeing every answer is correct, every uploaded source is authentic, or every natural-language policy can be formally verified.
- Treating an AI self-rating, citation count, graph connectivity, or generated explanation as proof of correctness.
- Exposing a private model chain of thought as an audit trail.
- Automatically learning across users from their private documents or outcomes without explicit approval.
- Requiring reinforcement learning of the entire language model; a tested versioned update to a real internal component satisfies the agreed feedback-learning behavior.
- Guaranteed support for formats beyond the six agreed file types, or live web retrieval of case facts that the user did not supply.

## Further Notes

- The detailed [product design](design.md), [reasoning design](../reasoning-engine/spec.md), [coverage check](coverage.md), root glossary, and architecture decisions preserve the interview context behind this spec.
- “Verified Outcome” means established relative to consistent records supplied in the user's workspace. It does not mean an external authority confirmed their authenticity.
- The app must report an honest limitation, request more information, or abstain for unsupported cases. That behavior is part of the working prototype.
- The deadline, budget, available API or cloud access, and hosting constraints remain unknown. They affect the concrete implementation plan and estimates, without removing any requirement from this spec.
