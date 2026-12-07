# Matt Pocock workflow — pinned process reference

This is a **process reference for Titanox**, not a product requirement or proof that the skills are installed. Source version: [mattpocock/skills commit b2fb44151ea2afdfc7a15b5928eff495285e2dc4](https://github.com/mattpocock/skills/tree/b2fb44151ea2afdfc7a15b5928eff495285e2dc4), checked 2026-12-08.

## Verified primary sources

- [setup-matt-pocock-skills](https://github.com/mattpocock/skills/blob/b2fb44151ea2afdfc7a15b5928eff495285e2dc4/skills/engineering/setup-matt-pocock-skills/SKILL.md): inspect existing `AGENTS.md` or `CLAUDE.md`, tracker, conditional triage labels, glossary/ADR layout; preserve existing docs and update in place. Titanox already uses local Markdown tracker and a single domain context.
- [ask-matt](https://github.com/mattpocock/skills/blob/b2fb44151ea2afdfc7a15b5928eff495285e2dc4/skills/engineering/ask-matt/SKILL.md): working-directory project → `/grill-with-docs`; use `/wayfinder` when the unresolved effort is too large for one coherent discussion, not as a compulsory step.
- [grill-with-docs](https://github.com/mattpocock/skills/blob/b2fb44151ea2afdfc7a15b5928eff495285e2dc4/skills/engineering/grill-with-docs/SKILL.md): invokes both grilling and domain-modeling; resolve decisions and update agreed glossary/ADRs during the conversation.
- [domain-modeling](https://github.com/mattpocock/skills/blob/b2fb44151ea2afdfc7a15b5928eff495285e2dc4/skills/engineering/domain-modeling/SKILL.md): glossary is for domain vocabulary, no library/schema specifications; ADR only for hard-to-reverse, surprising, real trade-offs.
- [writing-for-agents](https://github.com/mattpocock/skills/tree/b2fb44151ea2afdfc7a15b5928eff495285e2dc4/skills/productivity/writing-for-agents): keep agent instructions focused; make detailed documentation discoverable via explicit task-triggered pointers.
- [to-spec](https://github.com/mattpocock/skills/tree/b2fb44151ea2afdfc7a15b5928eff495285e2dc4/skills/engineering/to-spec), [to-tickets](https://github.com/mattpocock/skills/tree/b2fb44151ea2afdfc7a15b5928eff495285e2dc4/skills/engineering/to-tickets), [implement](https://github.com/mattpocock/skills/tree/b2fb44151ea2afdfc7a15b5928eff495285e2dc4/skills/engineering/implement), [implement-spec](https://github.com/mattpocock/skills/tree/b2fb44151ea2afdfc7a15b5928eff495285e2dc4/skills/engineering/implement-spec): downstream flow only after Titanox approvals.

## Verified setup choice for this repo

- Agent file: existing `AGENTS.md`, updated **in place**; do not create a duplicate `CLAUDE.md`.
- Issue tracker: `.scratch/<feature>/spec.md` and `.scratch/<feature>/issues/NN-slug.md` (the existing local Markdown tracker).
- Domain: single context, root `GLOSSARY.md` and `docs/adr/`. Separate `decisions/` is Titanox's formal-reviewed objective ledger, not a second Matt Pocock domain context.
- Triage: five existing canonical statuses only. A separate legacy implementation-documentation work-state inventory does not change these roles.
- Skill availability: **not verified in this conversation's coding environment**. Fresh `main` intentionally contains no application code; the older implementation is retained in an archive branch. Before invoking `/grill-with-docs` confirm the installed versions and available skill names rather than assuming Markdown mentions install the skills.

## Recommended scoped route

1. Read `docs/handoff/pre-grilling-readiness.md`, `TITANOX_DESIGN.md`, `README.md`, and consult archived code only if a historical comparison is genuinely useful.
2. Verify skills available in the actual coding environment. If not, install them using their documented method and confirm they load. Avoid duplicate installations.
3. Run a focused `/grill-with-docs` for the first end-to-end slice: source snapshot → candidate/grounding → verification → frozen audited decision. The user decides material trade-offs; the agent researches factual/technical uncertainties.
4. Use `/wayfinder` only if unresolved decisions require multiple interdependent sessions. Do not let it replace the implementation specification.
5. After independent Titanox design approvals and explicit user authorization, proceed to `/to-spec`, `/to-tickets`, then `/implement` per ticket or `/implement-spec` for a suitable approved task graph, with TDD/review.
6. No external action/deployment/spending or fabricated pass status. Requirements, security and review gates in `PLANNING_PROFILE.md` remain binding.

Independent subagents are useful for bounded technical research and implementation **when the runtime actually supports them**. This preparation was conducted using GitHub-connected tools; no independent subagent dispatch or human approval should be claimed without its trace.
