---
id: T-8661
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
# The always-loaded skill listing shrinks to the skills the model actually invokes in each…
## Raw request
> FEATURE: The always-loaded skill listing shrinks to the skills the model actually invokes in each project
>   skill_listing re-read 134.4M tokens over 8 days (about 6.4k per lead turn over 20,934 turns); invoked_skills bodies kept in context 292.7M. 6 of 33 Sampo skills use disable-model-invocation today, chosen by hand.
>   Cause: no measure of which skills the model invokes, so the listing carries every skill on every turn; the listing cap (test_docs.py, raised 2600 to 3000 bytes in T-7334) only stops growth.
>   Fix: a mine counts each skill's model invocations per project over 14 days from transcripts; a Sampo skill the model invoked 0 times is marked user-only (Sampo still loads it by path, sampo which still names it), and sampo doctor names other plugins' skills unused in this project for 14 days with the one setting that turns them off here. Metric: listing tokens per lead turn before and after.
>   Overlaps: T-6342 (skill body budget), T-8291 (always-loaded budget), T-6693 (which lists user-only skills).
>   DONE-WHEN: an unused skill is marked user-only by the mine and the listing cap test still passes :: python3 plugin/tests/run.py test_docs test_skill_route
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
