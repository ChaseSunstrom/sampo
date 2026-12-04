---
id: T-5487
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-22T00:44:00Z
updated: 2026-11-28T19:06:04Z
trigger: scorecard
trigger_key: afc719955198d592
done_in: T-6745
---
# Scorecard: lanes waiting is past its bar
## Raw request
> Scorecard: lanes waiting is past its bar
> 
> lanes waiting reads 7 against its bar of <= 4, on 2 ticks in a row (research/direction.md section 8, the direction's measures). 7 finished lane(s) wait on a merge: T-3733, T-3958, T-4191 …
> 
> Find what holds it there and move it: `sampo scorecard` prints every measure, its bar and its mark.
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
- 2026-11-22T00:44:00Z created
- 2026-11-26T01:50:55Z batched into T-6745
- 2026-11-28T19:06:04Z done in T-6745 (batch)
## Follow-ups captured
