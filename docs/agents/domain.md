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
