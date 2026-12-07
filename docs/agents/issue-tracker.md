# Issue tracker: Local Markdown

Issues and specs for this repo live as Markdown files in `.scratch/`.

## Conventions

- One feature per directory: `.scratch/<feature-slug>/`
- The spec is `.scratch/<feature-slug>/spec.md`
- Implementation issues are one file per ticket at `.scratch/<feature-slug>/issues/<NN>-<slug>.md`, numbered from `01`
- New implementation tickets follow `/to-tickets`' Markdown fields: `**Blocked by:**` and `**Status:** ready-for-agent`
- Record triage state near the top as `Status:` or `**Status:**`; read and update either form, preserving the file's existing style. Use the values in `triage-labels.md`
- For an incoming issue handled by `/triage`, record exactly one `Category:` (`bug` or `enhancement`) and one triage `Status:`. Read and update bold Markdown field names as well
- Comments and conversation history go under a `## Comments` heading at the bottom of the file

## When a skill says "publish to the issue tracker"

Create a new file under `.scratch/<feature-slug>/`, creating the directory if needed.

## When a skill says "fetch the relevant ticket"

Read the referenced file. The user will normally pass its path or issue number.

## Wayfinding operations

Used by `/wayfinder`. The map is a file with one child file per ticket.

- Map: `.scratch/<effort>/map.md`, containing Notes, Decisions-so-far, and Fog
- Child ticket: `.scratch/<effort>/issues/NN-<slug>.md`, numbered from `01`, with the question in its body; `Type:` records `research`, `prototype`, `grilling`, or `task`, and `Status:` records `claimed` or `resolved`. These are wayfinding fields, separate from implementation-ticket triage states
- Blocking: a `Blocked by: NN, NN` line near the top; a ticket is unblocked when every listed ticket is `resolved`
- Frontier: scan `.scratch/<effort>/issues/` for open, unblocked, unclaimed files; first by number wins
- Claim: set `Status: claimed` and save before starting work
- Resolve: append the answer under `## Answer`, set `Status: resolved`, then add a gist and link to the map's Decisions-so-far

## Fresh implementation baseline

The old prototype's 17 tickets were archived on the [historic branch](https://github.com/shanmukhdatta/Titanox/tree/archive/trustchain-prototype-before-rebuild/.scratch/trustchain-ai/issues). No implementation tickets currently exist on active `main`; `.scratch/` is created lazily when the approved `/wayfinder` or `/to-tickets` workflow has something to record. The previous ticket completion data must not be treated as accepted new work or fresh test evidence. The five triage roles remain unchanged, and a ticket's triage status does not prove completion.

New implementation tickets require a settled specification, current dependency map, applicable architecture approval and explicit user authorization. Read [the fresh-start manifest](../../docs/fresh-start.md) before reviving any legacy ticket.
