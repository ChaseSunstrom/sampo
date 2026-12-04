---
id: T-8664
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T06:38:47Z
updated: 2026-11-30T06:40:30Z
asked: verbatim
batched_in: T-8673
---
# Builder and fixer effort is chosen per tier and class from measured first-pass, and…
## Raw request
> FEATURE: Builder and fixer effort is chosen per tier and class from measured first-pass, and every launch records it
>   Builder effort vs first pass: low 85%, medium 54%, high 0% (confounded with tier, see T-6466); subagent thinking is the biggest re-read part inside subagents (451.3M of 2,437.7M).
>   Cause: effort is set by hand or by default, not from data, and launches do not all record it, so the confound cannot be separated.
>   Fix: the spawn chokepoint picks effort from a small table keyed by tier and class (low for S, medium for M), raised one step only for a class whose first pass at the lower level trails by a measured margin; every launch writes effort to its ledger row; sampo cost --by-effort compares within one tier.
>   Overlaps: T-6466 (in T-6715), T-5768 (spawn chokepoint and model table, in T-6695).
>   DONE-WHEN: an S lane launches at low effort, an M lane at medium, and both rows carry effort :: python3 plugin/tests/run.py test_lanes test_cost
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
- 2026-11-30T06:40:30Z batched into T-8673
## Follow-ups captured
