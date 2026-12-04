# Titanox — source-grounded problem statement

## Official challenge

Source S1: https://snh.hiringspectov.com/tracks/ai/ , SNH-AI-05 section, accessed 2026-12-04. Original title: TrustChain AI: Self-Auditing AI Decision Engine. Titanox is the user-selected product name.

The challenge asks for a decision system that audits evidence, reasoning, uncertainty, conflicts, policies and later outcomes, then learns from outcomes. The following IDs paraphrase official capabilities and outputs; they are not a verbatim reproduction.

| ID | Official obligation | Objective coverage |
|---|---|---|
| REQ-01 | Record evidence actually contributing to the decision. | OBJ-06, OBJ-09 |
| REQ-02 | Preserve inspectable source lineage. | OBJ-02, OBJ-06 |
| REQ-03 | Expose contradictory evidence. | OBJ-07, OBJ-09 |
| REQ-04 | Estimate decision confidence. | OBJ-10 |
| REQ-05 | Identify missing decision information. | OBJ-03, OBJ-07, OBJ-09 |
| REQ-06 | Export a machine-interpretable decision record. | OBJ-12 |
| REQ-07 | Compare a prior prediction with a reported outcome. | OBJ-13 |
| REQ-08 | Use outcome feedback to update later confidence. | OBJ-15 |
| REQ-09 | Deliver a working self-auditing decision engine and evidence graph, including reasoning and policy checks. | OBJ-04, OBJ-05, OBJ-08, OBJ-09, OBJ-11, OBJ-12 |
| REQ-10 | Explain supported error causes. | OBJ-14 |

## Official delivery and rules

Source S2: https://snh.hiringspectov.com/rules/ , sections Project Requirements, Third-Party Tools, Originality, Submission, Judging and IP; accessed 2026-12-04. Individual work only; significant third-party use must be disclosed and explainable. Public APIs/models/tools are permitted. Originality, permissions, honest results and accessible evaluator links are required. Existing work requires meaningful modification or disclosure. Do not publish confidential materials.

Source S3: https://snh.hiringspectov.com/submission/ , accessed 2026-12-04. The form requires participant/contact identifiers, problem, solution, technologies, a viewable Drive presentation/PDF, a source-repository URL and a demo-video URL (maximum five minutes). It links a presentation format; see references/README.md. Do not submit automatically.

Source S4: https://snh.hiringspectov.com/ , timeline/judging, accessed 2026-12-04. Submission date: 6 December 2026; evaluation: 7–13 December. Exact cutoff time/timezone not published in reviewed text.

| Judging dimension | Weight |
|---|---|
| Technical implementation | 25% |
| Innovation/originality | 20% |
| Problem-solving/impact | 20% |
| User experience | 15% |
| Scalability/feasibility | 10% |
| Presentation/demo | 10% |

## Reference environment and limits of authority

No challenge-specific runtime, dataset, evaluator archive, fixed model, quantitative latency limit or Sentinel Sandbox is specified in the reviewed SNH-AI-05 section. Do not inherit Ziridium restrictions. Submission-form requirements supersede the rules page's conditional list for currently required fields. Check organizer communications for updates before final delivery.

## Product requirements, distinct from organizer rules

Current IDEA.md §§3–4, 6–9 adds six input formats, conversational three-panel UX, neural-symbolic reasoning, grounded answer gates, private workspaces, preserved versions, calibrated numeric confidence, verified correction learning and unseen testing across two unrelated domains. These are the existing product baseline, not claims about organizer mandates. OBJECTIVES.md covers them. Demo scenarios in IDEA §6 are product acceptance criteria; no organizer minimum domain count or specific solver is claimed.

## Official presentation format

S5: https://snh.hiringspectov.com/submission/format/ , accessed 2026-12-04. Use identity/project details; problem/stakeholders; solution architecture, tools and work built during event; AI approach/components; impact/demo summary. Append models/provider, applicable datasets/fine-tuning, training time, tokens for 2–3 scenarios, latency, GPU/memory, applicable embeddings/vector store and pipeline details. Mark non-applicable fields honestly.
