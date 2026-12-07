# Titanox — architecture checkpoint

**Formal status: NOT STARTED, 0/18 independently approved canonical objectives.** The **19/19 DG methodology discussions are documented**, which is a different measure and does not confer approval. No current application implementation exists on active `main`. Prior prototype and tests are preserved in the [archive branch](https://github.com/shanmukhdatta/Titanox/tree/archive/trustchain-prototype-before-rebuild).

## Current conceptual design (working, not accepted)

Titanox is a conversational decision-support workspace combining source-grounded neural interpretation, an operational evidence graph, symbolic reasoning, evidence checks, bounded self-audit, calibrated reliability where supported, and later verified outcome feedback.

The [working design index](TITANOX_DESIGN.md) leads to six detailed chapters:

1. [Decision and evidence foundation](docs/design/01-decision-evidence.md) — DG-01–05.
2. [Verification and validation](docs/design/02-verification.md) — DG-06–10.
3. [Trust and reliability](docs/design/03-trust-reliability.md) — DG-11–14.
4. [Decision accountability](docs/design/04-accountability.md) — DG-15–16.
5. [Feedback and controlled learning](docs/design/05-feedback-learning.md) — DG-17–19.
6. [Whole-system integration and evaluation](docs/design/06-integration-and-evaluation.md).

These methodology candidates need independent research, license/compatibility checks, resource benchmarking, shared schema contracts, privacy review, and acceptance criteria validation. Do not silently promote proposed packages or numerical thresholds to approved technology decisions.

## Invariants to resolve through design gates

- Identifiers and immutability: Source/SourceVersion/SourceRegion; snapshots, workspace identity, claim/rule/proof identity; run/decision/outcome/learning versions.
- Candidate versus grounded fact, four truth states, policy check states, and opposing-evidence search.
- Deterministic release with matching candidate revision/snapshot, actual provenance and audit persistence before user-visible substantive decisions.
- Cancellation, retries and finite correction budgets; no fabricated progress.
- Deletion and retention semantics, workspace isolation, model-provider authorizations, offline mode and feedback-poisoning defenses.
- Numeric uncertainty/calibration and evaluation population boundaries; unfamiliar and uncalibrated cases must not gain invented correctness probabilities.
- Two unrelated unseen domains, six formats and reproducible, independent evaluations.

## Authority and formal publication

`IDEA.md`, `PROBLEM_STATEMENT.md`, `OBJECTIVES.md`, `CONSTRAINTS.md` and carried-forward `docs/adr/` define product boundaries. `PLANNING_PROFILE.md` specifies eight review gates. `PROGRESS.md` is the actual formal ledger; independently accepted objective decisions will be written to `decisions/` with corresponding real research/gate evidence under `research/`.

The planning validator checks exact canonical headings and manifests. Do not create accepted `OBJ-XX` architecture sections or mark a gate PASS unless the prescribed independent review actually occurred. The [pre-grilling handoff](docs/handoff/pre-grilling-readiness.md) explains the next step.
