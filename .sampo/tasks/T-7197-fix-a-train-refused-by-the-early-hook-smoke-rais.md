---
id: T-7197
type: FIX
tier: S
status: captured
priority: normal
scope: [plugin/lib/sampo/train.py]
depends_on: []
source: discovered
created: 2026-11-27T06:30:11Z
updated: 2026-11-29T23:27:18Z
asked: derived
batched_in: T-8389
---
# FIX: a train refused by the early hook smoke raises before any lane is left out, so one…
## Raw request
> FIX: a train refused by the early hook smoke raises before any lane is left out, so one hook-breaking lane refuses the whole batch with no lane named; name the lane whose tree fails (bisect or the lane's own smoke) and leave only it out.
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
- 2026-11-27T06:30:11Z created
- 2026-11-29T23:27:18Z batched into T-8389
## Follow-ups captured
