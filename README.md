# Titanox

**Titanox** is a private, conversational, source-grounded neuro-symbolic advisory workspace. The user supplies documents, policies, tables, and visuals; the intended product traces claims to the supplied evidence, reasons with explicit rules, identifies conflicts or missing information, audits releases, and evaluates later outcomes without inventing certainty.

## What exists today

The repository retains an **earlier bounded prototype named TrustChain AI** in `trustchain/`. It supports private sessions, document/source management, cited source-relative answers, narrow deterministic rule checks, a basic evidence graph, recorded decision runs, audits, outcomes, and limited feedback. This is **not yet** the full 19-methodology implementation; general natural-language rule interpretation, grounded visual content reasoning, broad calibration, and full learning remain unverified or incomplete. See [the original prototype README and exact limitations](docs/prototype-status.md) and [the six-format demo](docs/multidomain-acceptance.md).

Run the existing prototype on macOS with Python 3.9+, Swift, and its dependencies (the PDF extractor uses macOS PDFKit):

```sh
python3 -m pip install -r requirements.txt
python3 -m trustchain.app --host 127.0.0.1 --port 8000 --db trustchain.sqlite3
```

Then open `http://127.0.0.1:8000`. The existing tests can be invoked with `python3 -m unittest discover -s tests -v`; do not assume they passed in your environment without running them. An optional Groq candidate provider uses server-side `.env` configuration; never commit secrets or claim provider outputs are independently verified.

## Product, architecture, and design

| Question | Source |
| --- | --- |
| What must Titanox do? | [IDEA.md](IDEA.md), [OBJECTIVES.md](OBJECTIVES.md), [PROBLEM_STATEMENT.md](PROBLEM_STATEMENT.md) |
| What are the 19 selected discussion methodologies? | [TITANOX_DESIGN.md](TITANOX_DESIGN.md) and [docs/design/](docs/design/) |
| Which architecture is currently approved? | [ARCHITECTURE.md](ARCHITECTURE.md), [PROGRESS.md](PROGRESS.md), [PLANNING_PROFILE.md](PLANNING_PROFILE.md) |
| What does the existing code actually do? | [Prototype record](docs/prototype-status.md), `trustchain/`, `tests/` |
| How should an agent work here? | [AGENTS.md](AGENTS.md), [GLOSSARY.md](GLOSSARY.md), [docs/agents/](docs/agents/) |
| Where are prior decisions and tracked work? | `docs/adr/` (carried-forward), `decisions/` (formal reviewed decisions), `.scratch/` (specs/tickets) |
| How to start the next engineering discussion? | [Pre-grilling handoff](docs/handoff/pre-grilling-readiness.md) |

## Current readiness

The five-phase working discussion design records **DG-01–19 (19/19)**; the separate formal `OBJECTIVES.md` ledger still records **0/18 independently approved objective designs**. The recorded prototype is not evidence of full design implementation. This documentation branch prepares for `/grill-with-docs`, **not** for immediate application implementation or deployment.

See [CONSTRAINTS.md](CONSTRAINTS.md) for project limits and [references/README.md](references/README.md) for source authority and version provenance.
