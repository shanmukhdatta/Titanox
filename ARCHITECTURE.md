# Titanox architecture checkpoint

No new architecture is approved by this preparation. Existing product scope: conversational decision support combining neural interpretation with source-grounded symbolic reasoning, evidence graph, self-audit, uncertainty and verified outcome feedback. This is a direction, not a researched selection of algorithms or technologies.

## Existing design seeds

- IDEA.md: current required observable product behavior.
- docs/adr/: ten carried-forward decisions about source grounding, graph reasoning, scoped learning, outcomes, versioning/deletion, proof obligations, candidate validation and confidence separation.
- Existing product and reasoning-engine specifications remain proposed design seeds. See references/README.md and READINESS.md for conflicts with older proposals.

## Contracts to establish in preflight

Source/version/region identity; candidate versus grounded claims/rules; fact and check states; workspace ownership; evidence-use roles; decision snapshot and release gate; run cancellation/idempotency; outcome verification; feedback versions; deletion/audit gaps; resource and evaluation boundaries. These are design obligations, not newly approved schemas.

No accepted objective delta, measured feasibility or implementation result exists yet.

## Preserved prototype

The consolidation into main retains the prior trustchain/ prototype, tests, requirements, README, implementation tickets and bounded calibration files from integration/trustchain-ai (596b133317cf4d095c504cddcd8359cf75bf3670). These are existing implementation candidates, not new independently accepted architecture deltas. Research must compare their actual behavior against the register and preserve work while identifying gaps.


## Current working methodology architecture — not yet accepted

The complete 19-item user-selected methodology discussion has now been recorded and split for navigation. It is **not** an independent architectural approval and must not be mapped to 18 canonical objective approvals automatically.

- [Design index and preliminary DG-to-OBJ crosswalk](TITANOX_DESIGN.md)
- [Decision and evidence foundation](docs/design/01-decision-evidence.md)
- [Verification](docs/design/02-verification.md)
- [Trust and reliability](docs/design/03-trust-reliability.md)
- [Accountability](docs/design/04-accountability.md)
- [Outcome feedback and learning](docs/design/05-feedback-learning.md)
- [Whole-system integration and evaluation](docs/design/06-integration-and-evaluation.md)

The proposed shared pipeline distinguishes: unverified candidates and evidence-backed claims; source-relative grounding and external truth; symbolic check and semantic interpretation; decision evidence quality and evaluated decision reliability; ex-ante decision validity and later outcome correctness. It places independent audit before final confidence/release and preserves a frozen audited decision snapshot before later outcome-driven updates.

The technology stack named in the working design is **candidate technology only**. Component/version/licensing, target-hardware feasibility, security and source deletion behavior, shared schema coherence, reproducible benchmark adequacy, and independent review remain required by `PLANNING_PROFILE.md`. Existing `trustchain/` code must be compared stage-by-stage rather than assumed to implement the working design.

See [pre-grilling handoff](docs/handoff/pre-grilling-readiness.md) for immediate next work. Preserve this file's checkpoint conventions; approved objective headings and manifests are published only through the canonical planning workflow.
