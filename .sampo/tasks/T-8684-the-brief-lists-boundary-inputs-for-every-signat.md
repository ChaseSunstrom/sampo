---
id: T-8684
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
# The brief lists boundary inputs for every signature the task touches, and the builder…
## Raw request
> FEATURE: The brief lists boundary inputs for every signature the task touches, and the builder tests each one or names a waiver
>   Edge cases are the largest round-2+ class: 3,301 of 17,344 findings; about 208 of 307 WHY-NOT-CAUGHT lines say no test covered the case.
>   Cause: nothing names the edges before the builder starts, so each review round finds the next one.
>   Fix: the lane brief reads each touched function's parameters (Python ast; other languages through their adapters, by name pattern otherwise) and lists the boundary rows that apply: empty, None or missing, zero and negative, the largest size, unicode and spaces in paths, a repeated call; the report answers each row with a test node or "waived: why"; the pilot refuses a report that leaves a row unanswered.
>   Overlaps: T-8667 (in T-8672), T-6814.
>   DONE-WHEN: a brief for a diff touching def f(path: str, n: int) lists the empty, None, negative and unicode rows, and a report that skips one is refused :: python3 plugin/tests/run.py test_lanes test_lanepilot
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
