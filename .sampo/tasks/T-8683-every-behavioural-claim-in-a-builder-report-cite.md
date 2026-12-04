---
id: T-8683
type: FIX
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
# Every behavioural claim in a builder report cites the test that shows it, and an uncited…
## Raw request
> FIX: Every behavioural claim in a builder report cites the test that shows it, and an uncited claim is refused at return
>   740 round-2+ findings were untested claims; 913 of 941 fix rounds ran no test, and 723 of 955 were followed by another changes_asked.
>   Cause: the report is prose; nothing ties "handles the empty case" to a test node id, so the reviewer has to find the gap.
>   Fix: a builder or fixer report lists each claim as "claim -> test node id"; the pilot runs the named nodes on the lane tip at return and refuses a report whose claim names no node, or whose node is missing or red; the reviewer gets the claim table, not the prose.
>   Overlaps: T-8667 (edge and sibling lines, in T-8672), T-8641 (report from the tool log).
>   DONE-WHEN: a report claim with no test node, or with a node that does not exist, is refused at the builder's return :: python3 plugin/tests/run.py test_lanepilot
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
