---
id: T-8696
type: FIX
tier: M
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
# The watchdog's throughput alarm separates landed-lane hours from the age of returned…
## Raw request
> FIX: The watchdog's throughput alarm separates landed-lane hours from the age of returned lanes still open
>   The alarm says builder-done to on trunk median 58.37 h, p90 180.5 h, but for lanes that landed, first builder return to landed is median 1.0 h, p90 52.6 h (372 lanes, 2026-11-22..11-29), and 73.9% of landed lanes had one builder start; the big number is the open backlog's age mixed into the same median, so the alarm points at the land when the time is in returned lanes that never reach acceptance.
>   Cause: outcome_of (plugin/lib/sampo/watchdog.py:86) appends now minus return for every returned-open lane into the same hours list as landed lanes' return-to-landed hours, and tick (:331) reports one median and p90 over both.
>   Fix: outcome_of returns landed_median_h and landed_p90_h over landed lanes, and open_median_age_h, open_p90_age_h and returned_open over open ones; verdict judges each against its own bar; the alarm line names which half regressed and, for the open half, the census stage holding most of those lanes (parked, review, verify), so the advice goes to that stage. The old median_h key stays for readers until they move.
>   Overlaps: T-6859, T-7121 (closed briefs' returns, a different outcome_of finding), T-8327, T-8379.
>   DONE-WHEN: with 3 landed lanes at 1 h each and 2 open lanes returned 100 h ago, outcome_of reports a landed median of 1 h and an open median age of 100 h, and the alarm line names the open backlog, not the land :: python3 plugin/tests/run.py test_watchdog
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
