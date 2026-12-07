# Sources and authority

## Source register

| ID | Source/version | Authority and status |
|---|---|---|
| S1 | https://snh.hiringspectov.com/tracks/ai/ , SNH-AI-05 Problem/Challenge/Expected Output, accessed 2026-12-04 | Verified live official challenge; requirements paraphrased in PROBLEM_STATEMENT.md |
| S2 | https://snh.hiringspectov.com/rules/ , Project Requirements/Tools/Originality/Submission/Judging/IP, accessed 2026-12-04 | Verified live official rules |
| S3 | https://snh.hiringspectov.com/submission/ , accessed 2026-12-04 | Verified current required fields; template inspected as S5 |
| S4 | https://snh.hiringspectov.com/ , Timeline/Judging, accessed 2026-12-04 | Verified date and scoring; no exact cutoff time in inspected text |
| R1 | Titanox base commit fca349d6a08882099309398faafa4601b90f97f9; IDEA.md, GLOSSARY.md, docs/adr/, existing proposed specs | Current repository baseline, read in full; preserved. Source API: https://api.github.com/repos/shanmukhdatta/Titanox/git/trees/fca349d6a08882099309398faafa4601b90f97f9?recursive=1 |
| R2 | Ziridium commit c53f2c35fd7c1a912702df74645880d6c16a1d1d; .agents/skills/objective-to-architecture and scripts/check_planning.py plus tests | Workflow source only; not Titanox requirements. Source: https://github.com/shanmukhdatta/Ziridium/tree/c53f2c35fd7c1a912702df74645880d6c16a1d1d/.agents/skills/objective-to-architecture |
| L1 | IDEA.md, libfile_81a67d3770308191a11cb3c8c0c73ec4, version 1, read 2026-12-04 | Older product copy. Allows bounded demonstration; current repo expands to two unseen domains and six formats. Current repo wins. |
| L2 | Pasted markdown.md, libfile_079de5be2dc88191885d7dc4c2be7aa1, read 2026-12-04 | Older specification labelled pending approval; named stack and reported prototype metrics are historical proposals/claims, not verified current results |
| C1 | Recovered user discussions, 2026-12-04 | Titanox naming and conversational neuro-symbolic direction approved; no new algorithm/stack selection inferred |
| R3 | Titanox main merge commit 48cef6efcee3b0f31a58bef9ecf6911c6b97cd5c, 2026-12-07; TITANOX_DESIGN.md | 19/19 user-selected discussion-methodology designs recorded; still not 18 independently approved OBJ decisions, implementation results, or validated stack |
| R4 | mattpocock/skills commit b2fb44151ea2afdfc7a15b5928eff495285e2dc4, 2026-12-07 | Pinned external workflow reference (setup, domain-modeling, grill-with-docs, ask-matt, writing-for-agents); use as process guidance, not Titanox requirements |

## Authority resolution

Organizer sources determine competition obligations. Explicit latest user decisions and the current repository establish product behavior. Existing ADRs remain carried-forward constraints; proposed specs guide research only. Prior assistant output, generated images and old metric claims do not prove implementation, correctness or organizer mandates. Resolve source disagreement explicitly; never silently downgrade current product requirements.

No original organizer PDF, official evaluator archive, licensed calibration dataset or deployment manifest is present. Live official pages recover the original challenge, so an absent PDF does not block requirements understanding. Dataset creation/selection belongs to architecture/evaluation planning. Keep primary-source links, versions, access dates and exact anchors in each future research report; do not fabricate local copies of documents not retrieved.

## Material conflicts recovered

Older pending specification uses FastAPI/Z3/SQLite/React, four modality groups including JSON/YAML, informational routing without an audit, and prototype performance claims. Current IDEA leaves technologies open, mandates six named formats including XLSX, and requires material claims to be gated and follow-ups recorded. Retain older methods as candidates only; no routing bypass of current audit requirements. The latest ten ADRs concern behavioral invariants, not the old nine stack-specific ADRs.

S5: https://snh.hiringspectov.com/submission/format/ , accessed 2026-12-04; inspected in full. Presentation and AI checklist requirements are in PROBLEM_STATEMENT.md.

The user explicitly authorizes copying the workflow between their named repositories. This does not establish a blanket third-party release license.


## Current design authority pointers

`TITANOX_DESIGN.md` is now the **working methodology index** for the 19 user-selected DG discussion items, with all original detailed design text preserved in `docs/design/01-*` through `06-*`. Its methods are **not independently approved architecture** and never override `IDEA.md`, `OBJECTIVES.md`, official requirements, or carried-forward `docs/adr/` constraints. Historical implementation evidence is preserved on the [archive branch `archive/trustchain-prototype-before-rebuild`](https://github.com/shanmukhdatta/Titanox/tree/archive/trustchain-prototype-before-rebuild), not in current `main`. It is available for comparison but is not evidence of a newly implemented full design.

The Matt Pocock workflow source is pinned at [mattpocock/skills commit b2fb441](https://github.com/mattpocock/skills/tree/b2fb44151ea2afdfc7a15b5928eff495285e2dc4). Its setup/agent-document conventions are adapted to Titanox's existing local Markdown tracker, not copied as new product requirements. See `docs/agents/upstream-workflow.md`.


## Fresh-start reset (8 December 2026)

The archived repository at commit `8b742ae27980576b4b6302df2cfac573cfbcb49e` preserves the entire previous prototype, test corpus, older specifications and dated preparation reports. Following user direction, those 69 tracked files were removed from active `main`; the product requirements, 19-design methodology, ten carried-forward ADRs and formal 18-objective review workflow were retained. See [docs/fresh-start.md](../docs/fresh-start.md). The removal is a working-tree reset, not a claim of duplicated or worthless evidence.
