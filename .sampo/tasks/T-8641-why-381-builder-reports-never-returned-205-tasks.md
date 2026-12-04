---
id: T-8641
type: RESEARCH
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T06:04:51Z
updated: 2026-11-30T14:03:09Z
asked: verbatim
done_in: T-8697
---
# Why 381 builder reports never returned (205 tasks) and why 174 tasks spent over 1 h…
## Raw request
> RESEARCH: Why 381 builder reports never returned (205 tasks) and why 174 tasks spent over 1 h between landing and done (5,243 h)
>   "its builder has not returned" 261 pilot outcomes and 9 repeat andons; the landed-to-done tail has no established cause.
>   Find: for each, the share caused by Agent-tool builders whose report the lead never read, headless runs that died, lanes remade under a running builder, and closes queued behind a land; name the fix per share.
>   Overlaps: T-5960 T-6966 T-6187.
> CONTEXT: The user asked on 2026-11-29: "And not just failures, but everything, why things took so long, weren't caught, or done quicker, and for cheaper, etc." Mined: the ledger since 2026-11-22 for time (where task hours go), cost (every recorded USD row), escapes (defects a later task found) and rework (repeat rounds, refusals, edits after start). Classes already covered by open tasks got data notes there; the items below are the classes no open task covers. Fix the class, not the instance.
> DONE-WHEN: a research note splits both counts by cause with ledger evidence and files one fix per cause :: sampo research list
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
- 2026-11-30T06:04:51Z created
- 2026-11-30T06:55:25Z overlap: T-8683 (in T-8690) makes every report claim cite a test node; build the claim table from the same tool log (brainstorm T-8623)
- 2026-11-30T07:12:43Z batched into T-8697
- 2026-11-30T14:03:09Z done in T-8697 (batch)
## Follow-ups captured
