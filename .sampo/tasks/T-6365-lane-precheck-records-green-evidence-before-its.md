---
id: T-6365
type: SECURITY
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-25T09:54:41Z
updated: 2026-11-29T23:08:23Z
asked: derived
done_in: T-6670
---
# Lane precheck records green evidence before its tree check (lanes.py ~1240, from…
## Raw request
> SECURITY: lane precheck records green evidence before its tree check (lanes.py ~1240, from T-6158): record_runs/record_steps run with the tree _verify returned, then the code refuses when the tree is empty or isn't the branch tip's, so a falsy tree or a dirty lane still leaves green step records. Check first, record after; record_runs/record_steps refuse a falsy tree for green results (fail closed)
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
- 2026-11-25T09:54:41Z created
- 2026-11-26T01:50:16Z batched into T-6670
- 2026-11-29T23:08:23Z done in T-6670 (batch)
## Follow-ups captured
