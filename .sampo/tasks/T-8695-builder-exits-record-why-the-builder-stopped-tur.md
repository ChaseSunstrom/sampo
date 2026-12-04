---
id: T-8695
type: FIX
tier: L
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T07:12:38Z
updated: 2026-11-30T14:03:08Z
asked: verbatim
done_in: T-8697
---
# Builder exits record why the builder stopped: turn limit, API error, killed, timeout
## Raw request
> FIX: Builder exits record why the builder stopped: turn limit, API error, killed, timeout
>   381 builder reports never returned (205 tasks), and every one reads as no_report or uncommitted, so the lane gets the same generic recovery whatever happened.
>   Cause: plugin/lib/sampo/session.py:153-156 turns the stream's result event into ok and text only and drops its subtype (error_max_turns, error_during_execution); a process killed by a signal or a timeout writes no result event at all; STOP_CAUSES (plugin/lib/sampo/lanes.py:1670) has only git-state causes (uncommitted, no_report, merge_conflict, red_after_merge, guard_refused, changes_asked, usage_limit, stalled).
>   Fix: keep the result subtype, the exit code and the signal on the session's result or exit event; add stop causes turn_limit, api_error, killed and timeout, each with its own recovery_text and route: a tip whose commits already pass verify goes to review instead of a rebuild, a turn limit resumes with a larger turn budget or a split, an API error or a kill resumes the same session once. stop_causes and resume_cause read the new fields; an old event without them keeps today's reading.
>   Overlaps: T-8641 (builder report from the tool log: batch with it), T-6966, T-2354 (the stop-cause table), T-6982 (done).
>   DONE-WHEN: a fake stream ending in result subtype error_max_turns gives the lane stop cause turn_limit with its recovery text, a process killed by SIGKILL gives killed, and an event with no subtype still reads no_report :: python3 plugin/tests/run.py test_session test_lanes
> CONTEXT: The user asked on 2026-11-30: "And not just small fixes, some but not all, huge batch tasks, etc. Completed quickly, etc. How you can reduce turns, tokens, cost, etc. On yourself and subagents as well, while massively improving quality, etc." This is round 3 of brainstorm T-8623 (lens answers: research/brainstorm-20261130-005644). Round 3 is dry (2 grounded new items, under the stop line of 3): of 42 ideas, 2 survive, the rest were already built (T-6064 Read dedupe: Read repeats fell from about 40% to 1-3% a day after 2026-11-23), already filed, or measured and skipped (ready-queue aging: last acceptance to landed is median 0.3 h, p90 1.5 h). Both survivors serve the returned-and-not-landed backlog (62 lanes), which is where builder-done-to-trunk time goes.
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
- 2026-11-30T07:12:38Z created
- 2026-11-30T07:12:43Z batched into T-8697
- 2026-11-30T14:03:08Z done in T-8697 (batch)
## Follow-ups captured
