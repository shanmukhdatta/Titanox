# IDEA.md coverage check

Checked against [IDEA.md](../../IDEA.md), the [full product design](design.md), the [published product spec](spec.md), and the [reasoning engine design](../reasoning-engine/spec.md). “Planned” means the behavior, owning component, and acceptance evidence are described; it does not mean implemented.

| IDEA.md area | Design location | Status |
| --- | --- | --- |
| 1–2. Problem and product vision | Full design: Intent and boundary; User journey | Planned |
| 3.1. Request and decision context | Full design: User journey; engine: Decision pipeline 1 | Planned |
| 3.2. Available, retrieved, used, opposing, and excluded evidence | Full design: Reasoning and self-audit; engine: Core data model and pipeline 5 | Planned |
| 3.3. Source provenance and origin distinctions | Full design: Core records; engine: SourceRegion and CandidateClaim | Planned |
| 3.4. Evidence graph, including outcomes | Full design: Evidence and rule graph; engine: OutcomeRecord | Planned |
| 3.5. Conflicting evidence | Full design: Reasoning and self-audit; engine: pipeline 5–8 | Planned |
| 3.6. Missing information and continuation | Full design: User journey 5; Decision run state; engine: pipeline 1 and 8 | Planned |
| 3.7. Neural perception, formalization, symbolic reasoning, integration, and self-audit | Full design: Reasoning and self-audit; engine: pipeline 2–8 | Planned |
| 3.8. Evidence strength, confidence, and abstention | Full design: Confidence service; engine: Evidence score and decision confidence | Planned |
| 3.9. Answer and decision outcomes | Full design: User journey 6; engine: pipeline 8 | Planned |
| 3.10. Technical trace and machine-readable audit | Full design: Decision ledger; engine: DecisionRecord and pipeline 9 | Planned |
| 3.11. Prediction, later outcome, and justification comparison | Full design: Outcome feedback; engine: OutcomeRecord | Planned |
| 3.12. Error attribution and evaluated learning | Full design: Outcome feedback; engine: Feedback and learning | Planned |
| 4. Left/center/right workspace and all user flows | Full design: User journey and Interface contract | Planned |
| 5. Illustrative parking scenario | Full design: Evaluation corpus and acceptance; treated as one possible domain | Planned |
| 6. Hackathon capability and demonstration criteria | Full design: Evaluation corpus and acceptance table | Planned |
| 7. Boundaries, private sources, and advisory action | Full design: Intent and boundary; Security and data control | Planned |
| 8–9. Core principle and resolved requirements | Full design: Reasoning and self-audit; acceptance; linked engine spec | Planned |

## Still required before an implementation schedule

- User-provided delivery constraints: deadline, budget, available AI/hosting access, and hosting restrictions.
- Selection of concrete stack, schemas, interfaces, model provider, thresholds, and deployment based on those constraints.
- An implementation plan and tickets, followed by product code and end-to-end verification.

No product component has been implemented in this repository yet.
