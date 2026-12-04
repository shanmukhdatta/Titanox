---
name: objective-to-architecture
description: Run the project's objective-by-objective research, architecture, and independent design-review loop. Use for an explicit request to start or resume design planning, not for implementation.
---

# Objective to architecture

Turn the objective register into **one implementable design**, not a fixed number of isolated solutions. Work the frontier, use fresh-context subagents, and checkpoint every objective. The orchestrator is the single canonical writer. Design approval is not implementation approval.

Read `PLANNING_PROFILE.md` for project source locations, gate semantics and boundaries. Never infer objective counts or reference-environment requirements from this workflow.

## 1. Preflight

Read the project's `AGENTS.md`, source index, objective register, ledger, plan, architecture and glossary. Follow [execution protocol](references/execution-protocol.md#preflight). Establish actual source versions, scored boundary, threat skeleton, available tools, decision authority and current blockers. Use the [preflight template](templates/preflight.md).

**Done:** `research/PREFLIGHT.md` identifies verified facts, missing inputs and available capabilities; existing ledger validates. Block work whose mandatory evidence is missing.

## 2. Take the frontier

Apply [frontier rules](references/execution-protocol.md#frontier). Take the lowest-numbered eligible objective; inspect its official requirement, actual project interface, relevant design seeds and accepted dependencies. Reserve an attempt. Write its brief using [requirements template](templates/requirements.md). Investigate facts instead of asking the user for facts.

**Done:** every obligation has a source anchor, observable behavior and acceptance condition, or an explicit missing-fact blocker. Hard dependencies, soft links and reserved decisions are named.

## 3. Research

Use [research protocol](references/research-protocol.md). Dispatch 1–3 independent researchers with distinct questions, fresh context and unique report paths. Parallelize independent research; wait for evidence, not agreement. Reopen decisive sources yourself. Select one methodology using [synthesis template](templates/synthesis.md), including a simple baseline, rejected alternatives and what to adapt.

**Done:** each required report exists; decisive claims, licenses and constraints are checked; unresolved feasibility is a test obligation or blocker. No invented results.

## 4. Integrate

Dispatch a fresh architecture agent with pointers to the brief, synthesis, current architecture, glossary and relevant decisions. Follow [architecture protocol](references/architecture-protocol.md). Integrate one incremental delta using the [architecture template](templates/architecture-delta.md). Prefer shared capabilities and public test seams. Resolve delegated choices; surface material decisions using the authority rule.

**Done:** inputs, outputs, ownership, dependencies, execution and failure semantics, budget, acceptance scenarios and invalidated prior decisions are explicit. Candidate stays outside canonical accepted design.

## 5. Review

Dispatch a fresh reviewer who did not author the proposal. Apply [verification protocol](references/verification-protocol.md). Give pointers to the exact candidate and delta, not an endorsement request. Require PASS, REVISE or BLOCK against all mandatory gates.

**Done:** independent evidence and counterexamples support every gate. Changed candidate requires a fresh review. Revise within the attempt budget; block unresolved defects. A failed or unknown mandatory gate never becomes PASS by consensus.

## 6. Checkpoint

Use [documentation schema](references/documentation-schema.md) and [recovery rules](references/execution-protocol.md#checkpoint-and-recovery). Retain every attempt. Publish approved design, architecture delta, decision record and evidence manifest together; ledger last. Invalidate affected downstream approvals. For blocked work, record evidence, owner and next action. Validate; take the next eligible objective.

**Done:** canonical records and evidence agree, or the last valid checkpoint is recoverable. Continue while a frontier and execution budget remain.

## 7. Finish

Apply the [final review gate](references/verification-protocol.md#whole-system-review) and [final review template](templates/final-review.md). Run a fresh cross-objective review; allow one bounded global repair pass. Report exact counts, blockers, reserved decisions, proposed test seams and next action using the [overall states](references/execution-protocol.md#overall-states).

**Done:** every objective is independently approved or explicitly blocked, or an honest incomplete checkpoint records why the run stopped. READY requires all mandatory gates and a current final review. Stop before code or ticket generation. The user approves the consolidated design and test seams before the next phase.

This skill is an instruction workflow, not a scheduler. Actual tool availability, independent review and checkpoint validation determine progress.
