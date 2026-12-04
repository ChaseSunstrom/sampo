---
id: T-8687
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T06:54:56Z
updated: 2026-11-30T06:55:06Z
asked: verbatim
batched_in: T-8690
---
# Each lane keeps a dead-end ledger that its builder, fixer and reviewer rounds all read
## Raw request
> FEATURE: Each lane keeps a dead-end ledger that its builder, fixer and reviewer rounds all read
>   1,868 refused commands in 323 sessions, 368 of them retried; each retry is a full turn.
>   Cause: a refusal or a failed approach in one round is not shown to the next round in the same lane.
>   Fix: the lane records each refused command and each abandoned approach (from the round's tool log and report) in one ledger under the lane; every later brief for that lane lists it as "already tried: what -> why it failed"; a command refused twice in one lane is not retried by the next round.
>   Overlaps: T-7797 (done), T-8662 (refusals name one next command, in T-8673).
>   DONE-WHEN: a command refused in a builder round appears in the fixer's brief for the same lane as a dead end :: python3 plugin/tests/run.py test_lanepilot
> CONTEXT: The user asked on 2026-11-30: "And not just small fixes, some but not all, huge batch tasks, etc. Completed quickly, etc. How you can reduce turns, tokens, cost, etc. On yourself and subagents as well, while massively improving quality, etc." This is round 2 of brainstorm T-8623 (ideas: research/brainstorm-20261130-004221/ideas.md and research/brainstorm-20261130-004456, the huge-batch lens). Round 1 is filed as T-8661..T-8669 in hosts T-8670..T-8673. The items below are the round-2 gaps no open task covers, grounded in the 8-day ledger and transcript mines (2026-11-22 to 11-29): builder done to on trunk median 42.6 h, p90 179 h; one-shot 34.6% (234 of 676 lane tasks); 17,344 round-2+ findings; subagents 44,395 calls at 55k each (2,437.7M tokens). They join two batches, huge batch throughput (the first three) and one-shot quality round 2 (the rest), each built in parallel lanes and landed in one train. Fix the class, not the instance.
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
- 2026-11-30T06:54:56Z created
- 2026-11-30T06:55:06Z batched into T-8690
## Follow-ups captured
