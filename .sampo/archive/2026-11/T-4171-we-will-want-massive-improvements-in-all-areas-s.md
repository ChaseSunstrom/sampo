---
id: T-4171
type: RESEARCH
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-11T05:23:59Z
updated: 2026-11-11T06:14:28Z
verified: weak
unproven: [meaning, research-uncited]
---
# We will want massive improvements in all areas, such as your ability to think, reason,…
## Raw request
> we will want massive improvements in all areas, such as your ability to think, reason, find issues/problems before I do, speed, effeciency, cost, etc. and not just simple things, but genuinely good, groundbreaking, keep improving on them, and again, this is something I shouldn't even need to say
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
none: research note only
## Verification evidence
- (audit self) `catalogue in research/brainstorm-2026-11-11; 16 groups marked with grounding and canaries; two spot checks by grep (capture_promises built, lanes.race Claude-only)` → 3 new tasks captured, 5 existing tasks named as the slate; 45 titles unread and said so [tree 32ae5716fc66] (2026-11-11T06:14:09Z)
- (audit intent) `catalogue recorded with grounding per group; decision and three captures made` → the request was groundbreaking, compounding ideas across thinking, foresight, speed and cost; the slate orders the steer measure and the user's-side ledger first because every later mechanism is judged by them; the run's yield was low and the catalogue says so [tree 32ae5716fc66] (2026-11-11T06:14:23Z)
- (audit edge) `catalogue recorded with grounding per group; decision and three captures made` → 45 of 412 titles were never grouped (a chunk's JSON failed) and are listed as open, not dropped; group J is marked unclear rather than new [tree 32ae5716fc66] (2026-11-11T06:14:23Z)
## Log
- 2026-11-11T05:23:59Z created
- 2026-11-11T06:14:28Z done
## Follow-ups captured
## Decision
Slate: T-4181, T-4188, T-4189, T-4185, T-4190, T-4192, T-4191, T-4193 in that order; groups C, E, G, N, P are built or covered; J and the 45 unread titles stay open. Why: my own read of the user's messages and the brainstorm agree that Sampo lacks the user's side of the state and a measure of steers; the brainstorm added three ideas (K, local best-of-N, cut on evidence).
## Lessons
- A brainstorm run on a pack I wrote returns the pack: feed raw evidence, expect few new ideas; small-model merge passes need a line format, not one large JSON list
