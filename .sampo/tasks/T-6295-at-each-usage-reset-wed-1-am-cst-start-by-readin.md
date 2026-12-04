---
id: T-6295
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-25T07:00:17Z
updated: 2026-11-26T01:49:31Z
asked: derived
steer_method_rate: 0.218
inferred_deps: [T-6197, T-6200]
inferred_why: T-6197: named in its request; T-6200: named in its request
batched_in: T-6608
---
# At each usage reset (Wed 1 am CST), start by reading…
## Raw request
> Usage reset (Wed 1 am CST): read ~/.cache/claude-ops/at_reset_pending.md first, then go ham in order (cost, perf, T-6200 kith post-mortem, T-6197 generality, rest), Haiku first, cost under 1/10 native; re-arm the land/ship monitor. kith stays stopped until T-6200 and its fixes land.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- At each usage reset (Wed 1 am CST), start by reading `~/.cache/claude-ops/at_reset_pending.md`. Treat it as the user's pending-work list and fold its items into the order below. If the file is missing or empty, say so and continue with the named items.
- Work through the queue in this order without waiting for prompts: (1) cost, (2) perf, (3) T-6200 kith post-mortem, (4) T-6197 generality, (5) the rest of the pending items. Finish each item, including its code, tests, docs and measurements, before moving to the next. Report any item that is blocked…
- Run on Haiku first. Move up to a larger model only for a step Haiku cannot do, and note the escalation and why.
- Keep the cost of each run under 1/10 of what the same work would cost natively. Record the actual spend against that cap, and stop and report if a step would exceed it.
- For T-6200, write the kith post-mortem: what happened, the root cause, the evidence, the fixes needed, and the checks that would catch a recurrence.
- For T-6197, generalize the fix beyond the single instance to the pattern behind it. Cover every surface, test and doc that pattern touches, and verify the result with concrete checks.
- Re-arm the land/ship monitor at the start of the run. Confirm it is armed and watching, and re-arm it again after any restart or reset.
- Keep kith stopped. Do not start, restart or resume it until T-6200 is done and its fixes have landed and been verified. Starting it again after that needs the user's go-ahead.
- Act on the work directly rather than advising. Treat landing, shipping, pushing, deleting, publishing and any other outward-facing or irreversible step as needing the user's explicit grant. A standing instruction to work through the queue does not grant these.
- Report outcomes faithfully: say what is done and verified, what failed with its output, and what was skipped.
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-25T07:00:17Z created
- 2026-11-26T01:49:31Z batched into T-6608
## Follow-ups captured
