---
id: T-8037
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-29T14:01:14Z
updated: 2026-11-30T03:17:49Z
asked: derived
done_in: T-8276
---
# The headless runner kept a worker running on T-7922 (pid 3633706) after T-7922 had…
## Raw request
> FIX: the headless runner kept a worker running on T-7922 (pid 3633706) after T-7922 had landed on trunk: a worker whose task landed or closed mid-run should be stopped and its slot reused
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
- 2026-11-29T14:01:14Z created
- 2026-11-29T23:25:04Z batched into T-8276
- 2026-11-30T03:17:49Z done in T-8276 (batch)
## Follow-ups captured
