# Titanox

Titanox is a planned **private, source-grounded, self-auditing neuro-symbolic advisory workspace** for questions and decisions using user-supplied PDFs, DOCX, CSV, XLSX, PNG and JPEG files. The product intends to preserve provenance and reasoning traces, identify conflicts and missing information, verify rules, express uncertainty honestly, and evaluate later outcome feedback.

## Clean implementation baseline

**This `main` branch intentionally contains no application implementation yet.** It is the authoritative design and engineering-setup baseline for a new build. The previous bounded *TrustChain AI* prototype and its tests, tickets, runtime dependencies, and historical planning reports are preserved on the [read-only reference branch `archive/trustchain-prototype-before-rebuild`](https://github.com/shanmukhdatta/Titanox/tree/archive/trustchain-prototype-before-rebuild). They were removed from active `main` deliberately, not lost; see [fresh-start manifest](docs/fresh-start.md).

The user-selected methodology discussions cover **DG-01 through DG-19 (19/19 documented)**. The separate canonical architecture review ledger remains **0/18 formally approved objectives**. Designs are not automatically validated technology choices, code, or passing tests.

## Start here

| Task | Read |
| --- | --- |
| Understand the product and its measurable objectives | [IDEA.md](IDEA.md), [OBJECTIVES.md](OBJECTIVES.md), [PROBLEM_STATEMENT.md](PROBLEM_STATEMENT.md) |
| See the 19 methodologies and their six chapters | [TITANOX_DESIGN.md](TITANOX_DESIGN.md), [docs/design/](docs/design/) |
| Understand constraints and approval status | [CONSTRAINTS.md](CONSTRAINTS.md), [ARCHITECTURE.md](ARCHITECTURE.md), [PLANNING_PROFILE.md](PLANNING_PROFILE.md), [PROGRESS.md](PROGRESS.md) |
| Follow project-specific agent instructions | [AGENTS.md](AGENTS.md), [GLOSSARY.md](GLOSSARY.md), [docs/agents/](docs/agents/) |
| Understand what was removed and how to restore it | [docs/fresh-start.md](docs/fresh-start.md) |
| Begin focused Matt Pocock preparation/grilling | [docs/handoff/pre-grilling-readiness.md](docs/handoff/pre-grilling-readiness.md) |

## Existing checks

The only active Python checks are for the **planning workflow**, not the future application:

```sh
python3 scripts/check_planning.py
python3 -m unittest discover -s scripts -p 'test_check_planning.py' -v
```

No application entry point, application dependencies, integration tests, API keys, or deployment instructions are provided until the new specification and implementation are approved. Existing tests have not been re-run by the GitHub-connected documentation session.

## Next sequence

Verify that the desired Matt Pocock skills are installed in your coding agent. Start a focused `/grill-with-docs` session using the [handoff](docs/handoff/pre-grilling-readiness.md). Resolve the required architecture gates and obtain the necessary user approvals before `/to-spec`, `/to-tickets` and new application development.
