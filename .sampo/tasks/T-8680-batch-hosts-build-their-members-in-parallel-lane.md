---
id: T-8680
type: FEATURE
tier: L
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
# Batch hosts build their members in parallel lanes, review the union once and land in one…
## Raw request
> FEATURE: Batch hosts build their members in parallel lanes, review the union once and land in one train
>   A batch today (cli.py:5094 cmd_batch, :5118 _make_batch) is one host task built by one builder that does every member serially, so a 6-member batch takes six members' wall time in one lane; builder done to on trunk is a median 42.6 h, p90 179 h, and 63 returned lanes were not landed in 24 h.
>   Cause: the host is the unit of building as well as of review and gates; members with disjoint footprints still queue behind each other.
>   Fix: at launch the host splits its members by footprint (the lane lease paths); disjoint members each get their own lane and builder (Haiku first), overlapping ones share a lane; one combined review reads the union diff with each member's criteria; one train lands every member lane together (the train already bisects a red one out); the host closes when its last member lands, and a member that fails alone is parked without holding the rest.
>   Overlaps: T-5667 (in T-6818), T-3137 (in T-6612, merge latency).
>   DONE-WHEN: a 3-member batch with disjoint footprints launches 3 lanes, records one review over the union diff, and lands all 3 in one train :: python3 plugin/tests/run.py test_batch test_lanes test_train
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
- 2026-11-30T06:55:04Z set tier=L
- 2026-11-30T06:55:04Z batched into T-8689
## Follow-ups captured
