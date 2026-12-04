---
id: T-8682
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T06:54:56Z
updated: 2026-11-30T06:55:04Z
asked: verbatim
batched_in: T-8689
---
# Sweep lanes pull sites from one shared queue and resume per site after a lane dies
## Raw request
> FEATURE: Sweep lanes pull sites from one shared queue and resume per site after a lane dies
>   381 builder reports never returned (205 tasks); a dead lane today restarts its whole brief, and fixed shards finish unevenly, so the slowest shard sets the sweep's end (20 lanes parked past 2 h).
>   Cause: a lane's work is the whole brief; nothing records which sites passed, so a restart redoes them.
>   Fix: a sweep's manifest is a queue under the host; each lane takes the next unclaimed site, writes pass or fail per site with the content hash of the edited range, and takes another; a dead lane's claimed sites go back to the queue after its lease expires; a resumed sweep skips every site whose hash still matches a pass.
>   Overlaps: T-7797 (dead-end lanes, done), T-8126 (resume, done).
>   DONE-WHEN: killing a lane mid-sweep and resuming redoes zero sites that had passed, and an idle lane takes a site from a slower lane's remainder :: python3 plugin/tests/run.py test_batch test_lanes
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
- 2026-11-30T06:55:04Z batched into T-8689
## Follow-ups captured
