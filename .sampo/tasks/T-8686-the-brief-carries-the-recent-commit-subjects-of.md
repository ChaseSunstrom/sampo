---
id: T-8686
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
# The brief carries the recent commit subjects of each range it touches
## Raw request
> FEATURE: The brief carries the recent commit subjects of each range it touches
>   163 escapes were defects in code an earlier task had already changed; the brief's past part (cli.py:9758 BRIEF_SPILL) carries past review findings, not the history of the lines.
>   Cause: a builder never sees why a range looks the way it does, so it undoes an earlier fix.
>   Fix: for each touched function, the brief lists the last three commits that changed it (git log -L on the function's range, subjects and task ids only, one line each), spilled with the other parts when the brief is too long.
>   Overlaps: T-6159, T-5597.
>   DONE-WHEN: a fixture repo whose function changed three times shows those three subjects in the lane brief :: python3 plugin/tests/run.py test_lanes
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
