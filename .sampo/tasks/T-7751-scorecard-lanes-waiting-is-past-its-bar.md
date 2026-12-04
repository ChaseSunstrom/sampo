---
id: T-7751
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-28T21:00:06Z
updated: 2026-11-29T23:27:26Z
asked: derived
trigger: scorecard
trigger_key: afc719955198d592
inferred_deps: [T-2987, T-3935, T-4845]
inferred_why: T-2987: named in its request; T-3935: named in its request; T-4845: named in its request
group: scorecard measures past their bars
batched_in: T-8396
---
# Scorecard: lanes waiting is past its bar
## Raw request
> Scorecard: lanes waiting is past its bar
> 
> lanes waiting reads 28 against its bar of <= 4, on 2 ticks in a row (research/direction.md section 8, the direction's measures). 28 finished lane(s) wait on a merge: T-2987, T-3935, T-4845 …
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
- 2026-11-28T21:00:06Z created
- 2026-11-29T23:27:26Z batched into T-8396
## Follow-ups captured
