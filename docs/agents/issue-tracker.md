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


## Recorded completion versus triage status (Titanox extension)

Matt's five triage roles describe **issue intake readiness**, not whether a legacy feature is implemented. All 17 older `.scratch/trustchain-ai/issues/` files were left at `ready-for-agent` even though some include checked acceptance boxes or partial-implementation notes. Do not infer that 17 jobs remain to implement or that all checked boxes passed a fresh test run.

A separate optional field for **legacy tickets only** records the state of the *historical documentation*:

- `**Work state:** documented-complete` — all recorded checklist items checked, but runtime/tests **not re-verified** in this documentation pass.
- `**Work state:** documented-partial` — explicit unchecked acceptance or remaining modality/scope described; not complete.
- `**Work state:** unverified` — no sufficient recorded completion evidence.

Do not substitute these values for the five triage statuses and do not create new triage labels. New `/to-tickets` items may use their standard upstream fields and are only selectable for implementation after Titanox's architecture/design and user-authorization gates pass. Before scheduling work, inspect the actual acceptance criteria, prior commits, active dependencies and latest code, then validate with tests. See [legacy-ticket-inventory.md](legacy-ticket-inventory.md). An archived completed ticket is not a reusable new feature ticket.
