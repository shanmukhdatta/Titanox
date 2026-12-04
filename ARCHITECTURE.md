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
