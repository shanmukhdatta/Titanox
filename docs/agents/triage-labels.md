# Triage labels

The skills use five canonical triage states. The `Status:` or `**Status:**` value in a local issue file uses the corresponding string below.

| Role | Status value | Meaning |
| --- | --- | --- |
| `needs-triage` | `needs-triage` | Maintainer needs to evaluate the issue |
| `needs-info` | `needs-info` | Waiting on the reporter for more information |
| `ready-for-agent` | `ready-for-agent` | Fully specified and ready for an agent |
| `ready-for-human` | `ready-for-human` | Requires human implementation |
| `wontfix` | `wontfix` | Will not be actioned |

When a skill mentions a triage role, use its status value from this table.

For an incoming issue handled by `/triage`, also record one category as `Category: bug` or `Category: enhancement` (or the same field name in bold Markdown). Implementation tickets created by `/to-tickets` already have `ready-for-agent` status and do not need another triage pass. Wayfinder tickets use `Status: claimed` or `Status: resolved` for their own workflow, not a triage state.


The optional `**Work state:**` field described in `issue-tracker.md` is a **separate Titanox documentation inventory**, not a sixth triage status. Do not infer completed work solely from `ready-for-agent` or from checked boxes without verification.
