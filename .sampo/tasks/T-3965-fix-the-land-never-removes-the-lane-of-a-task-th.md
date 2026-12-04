---
id: T-3965
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-08T17:52:26Z
updated: 2026-11-27T06:36:31Z
done_in: T-3969
---
# FIX: the land never removes the lane of a task that's already closed once its branch is…
## Raw request
> FIX: the land never removes the lane of a task that's already closed once its branch is merged: _land's 'landed' list skips closed tasks, so 19 lanes of done, merged tasks stood on disk (removed by hand on 2026-11-08 with sampo lane rm). The land's close pass (or lane list's self-check) should remove a merged lane whose task is closed, and a lane holding only ignored build output (T-3571: plugin/native/sampo-fast) should say how to clear it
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
- 2026-11-08T17:52:26Z created
- 2026-11-08T18:05:53Z batched into T-3969
- 2026-11-27T06:36:31Z done in T-3969 (batch)
## Follow-ups captured
