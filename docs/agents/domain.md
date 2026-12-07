# Domain docs

This repo uses a single-context domain layout.

## Before exploring

- Read `GLOSSARY.md` at the repo root when it exists.
- Read relevant decisions in `docs/adr/` when they exist.

Proceed if either is absent. The `/domain-modeling` skill creates them when terms or decisions are resolved.

## File structure

- `GLOSSARY.md`: shared domain vocabulary at the repo root
- `docs/adr/`: architecture decision records at the repo root

## Use the glossary's vocabulary

Use the terms defined in `GLOSSARY.md` in issue titles, proposals, hypotheses, and test names. If a needed concept is absent, reconsider the term or note the gap for `/domain-modeling`.

## Flag ADR conflicts

If a proposed change contradicts an existing ADR, identify the conflict and explain why the decision may need revisiting.


## Distinct decision records

- `docs/adr/` holds existing carried-forward **product** ADRs and any future approved product-level trade-off recorded by domain-modeling; do not rewrite history.
- `decisions/` holds **formal independently reviewed objective decisions** (`ADR-OBJ-XX-rN.md`) and is constrained by `PLANNING_PROFILE.md` and `scripts/check_planning.py`.
- `TITANOX_DESIGN.md` and `docs/design/` describe **user-selected but not independently approved** methodology candidates. They are neither ADRs nor verification manifests.

Do not invent a multi-context `GLOSSARY-MAP.md`; the existing workspace, evidence, decisions and outcomes share a single product vocabulary. If a genuine bounded-context split emerges during grilling, resolve it explicitly first.
