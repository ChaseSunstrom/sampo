---
id: T-8663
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
# The lead's repeated multi-call chores become sampo do routines automatically
## Raw request
> FEATURE: The lead's repeated multi-call chores become sampo do routines automatically
>   19,273 of 20,934 lead turns were started by a tool result, so each extra call in a chore is a full context re-read. sampo repeats already counts repeats, but its top lines are test selectors ("python3 plugin/tests/run.py -k …" 1,540x, advised "a project script or alias"), which are per-task, not chores.
>   Cause: repeats --sequences and --forge run only by hand; selector commands drown the real sequences.
>   Fix: a daily pass runs repeats --sequences on the lead's transcripts; a sequence of 3+ Sampo verbs seen 5+ times in 3+ sessions is forged into a sampo do routine with a test and captured for adoption through a lane; test-runner selector commands are not reported as repeats. Metric: lead calls per chore for the top 5 sequences.
>   Overlaps: T-6817 (calling cards named at task new), T-6309 (investigation streaks to a scout).
>   DONE-WHEN: a repeated 3-verb sequence in a fixture transcript is forged into a routine and selector commands are not reported :: python3 plugin/tests/run.py test_repeats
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
