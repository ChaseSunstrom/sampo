---
id: T-7893
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-29T06:45:04Z
updated: 2026-11-29T06:52:17Z
asked: derived
---
# Land trains run one express lane at a time (train 1: 1 express, 0 ordinary at 00:40);…
## Raw request
> Land trains run one express lane at a time (train 1: 1 express, 0 ordinary at 00:40); batch the express lanes with the ordinary ones when the express set is small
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
- 2026-11-29T06:45:04Z created
- 2026-11-29T06:52:17Z dropped: not a defect: live mode already trains every ready lane in one train (train.py cut = len(ready), express first); train 1 carried 1 lane because only T-7750 was ready, the rest were held for review or close fields
## Follow-ups captured
