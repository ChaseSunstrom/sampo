---
id: T-5509
type: FEATURE
tier: L
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T01:41:47Z
updated: 2026-11-27T00:06:18Z
inferred_deps: [T-5485, T-5495]
inferred_why: T-5485: named in its request; T-5495: named in its request
batched_in: T-7027
---
# FEATURE: after the performance work, the agent itself is much faster, cheaper and…
## Raw request
> FEATURE: after the performance work, the agent itself is much faster, cheaper and quicker in every way: the user, 2026-11-21: "and once the performance stuff is done, make it so youre also incredibly faster, more efficient, cheaper, and quicker, in all ways, so it doesn't take forever to get stuff done, etc. etc. and how can we make stuff get done quicker like right now instead of having to wait a few hours or more?" Measure per task type and tier: turns, tokens (fresh vs cache), wall time and hand-offs from request to done, then cut the largest wastes first: guard blocks that cost a turn (237 in 7 days), serial main-thread steps (review, relay, re-review, land, hand close), re-reads of large files, oversized briefs, the wrong model for a step, and waits on test slots. A request the user sends goes first and gets a live answer within minutes, with its build in a lane at once. Depends on T-5495, T-5496, T-5494, T-5499, T-5484, T-5485
## Interpretation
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
- 2026-11-22T01:41:47Z created
- 2026-11-26T01:49:32Z batched into T-6610
- 2026-11-27T00:06:16Z unbatched: T-6610 was dropped
- 2026-11-27T00:06:18Z batched into T-7027
## Follow-ups captured
