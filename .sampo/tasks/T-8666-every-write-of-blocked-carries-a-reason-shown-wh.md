---
id: T-8666
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T06:38:47Z
updated: 2026-11-30T06:40:24Z
asked: verbatim
batched_in: T-8671
---
# Every write of blocked carries a reason, shown wherever the task is listed
## Raw request
> FIX: Every write of blocked carries a reason, shown wherever the task is listed
>   102 blocked intervals (2,435 h) have no recorded reason; blocked is 14.4% of task hours; 19 tasks have been blocked over 7 days (T-3518).
>   Cause: sampo task block asks for a why, but other writers of status blocked (task set, the land, the pilot, the runner) do not, so nothing can re-triage them.
>   Fix: one blocked writer used by every path, which refuses an empty reason (internal callers pass their refusal text); sampo task show, queue and the board print the reason and its age; a one-time back-fill takes each reasonless block's reason from its story or marks it for T-4123's hourly re-check.
>   Overlaps: T-4123 (stale blocks re-checked hourly, in T-6713).
>   DONE-WHEN: setting blocked with no reason is refused on every path and the reason prints in task show :: python3 plugin/tests/run.py test_core test_cli
> CONTEXT: The user asked on 2026-11-30: "And not just small fixes, some but not all, huge batch tasks, etc. Completed quickly, etc. How you can reduce turns, tokens, cost, etc. On yourself and subagents as well, while massively improving quality, etc." This steers brainstorm T-8623 (ideas: research/brainstorm-20261130-001228/ideas.md). The items below are the gaps no open task covers, grounded in the 8-day ledger and transcript mines (2026-11-22 to 11-29). Each joins one of four batches (lead and subagent economy, review and close, lifecycle, escapes caught in the lane) built in parallel lanes and landed in one train. Fix the class, not the instance.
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
- 2026-11-30T06:38:47Z created
- 2026-11-30T06:40:24Z batched into T-8671
## Follow-ups captured
