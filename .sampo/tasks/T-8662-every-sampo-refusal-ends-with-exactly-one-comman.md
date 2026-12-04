---
id: T-8662
type: FIX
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
# Every Sampo refusal ends with exactly one command the caller can run next, checked to…
## Raw request
> FIX: Every Sampo refusal ends with exactly one command the caller can run next, checked to parse
>   1,868 refused commands in 323 sessions (top: "T-5731 is a builder's task"), 368 retried commands, 146 workaround scripts: each refusal costs a full lead turn (about 110k cache read) and usually a second one.
>   Cause: refusal texts (cli.py:14324 _no_lead_refusal, cli.py:1608 _refuse_unrunnable and the guard's messages) describe the problem; some name no next step, some name several, and none is tested to be runnable.
>   Fix: one refusal helper that takes the reason and one next command; every refusal path uses it; a test walks every refusal text and parses its next command with the CLI's own parser (sampo VERB --help exits 0).
>   Overlaps: T-7426 (stable codes for land, pilot and runner holds, in T-8357).
>   DONE-WHEN: every refusal path names one parseable next command :: python3 plugin/tests/run.py test_cli_ergonomics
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
