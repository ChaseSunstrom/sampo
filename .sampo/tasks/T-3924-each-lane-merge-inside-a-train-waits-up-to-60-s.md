---
id: T-3924
type: PERFORMANCE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-08T15:11:54Z
updated: 2026-11-26T01:50:14Z
batched_in: T-6667
---
# Each lane merge inside a train waits up to 60 s for the machine's load to fall under 1.5…
## Raw request
> Each lane merge inside a train waits up to 60 s for the machine's load to fall under 1.5 per CPU (fm lane merge: waiting for the machine's load), 8 minutes per train of 8 at load 30, though a git merge is light; the train's one gate run is what the load gate should guard, not each merge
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
- 2026-11-08T15:11:54Z created
- 2026-11-26T01:50:14Z batched into T-6667
## Follow-ups captured
