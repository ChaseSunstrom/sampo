---
id: T-3630
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T06:25:09Z
updated: 2026-11-26T01:50:17Z
batched_in: T-6671
---
# T-3625 base check wraps its command in nice … bash -c before core.run_command, which…
## Raw request
> FIX: T-3625 base check wraps its command in nice … bash -c before core.run_command, which hides it from normalize_verify (T-3411 rewrites only commands starting python3 -m unittest); call c.normalize_verify(wt, cmd) first as _probe does (train.py ~96)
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
- 2026-11-07T06:25:09Z created
- 2026-11-26T01:50:17Z batched into T-6671
## Follow-ups captured
