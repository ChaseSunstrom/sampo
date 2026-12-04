---
id: T-3966
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-08T17:57:39Z
updated: 2026-11-27T06:36:31Z
done_in: T-3969
---
# PERFORMANCE: the land retries the closes of merged-but-open tasks (train._land's…
## Raw request
> PERFORMANCE: the land retries the closes of merged-but-open tasks (train._land's close(left)) only after its last train, so a task whose missing audits or proof were recorded meanwhile waits the whole land run (hours while 20+ lanes queue; 63 such tasks on 2026-11-08). Retry left after each train too: _refused_before already skips the unchanged ones, and the land itself makes the close commits, so no train is moved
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
- 2026-11-08T17:57:39Z created
- 2026-11-08T18:05:53Z batched into T-3969
- 2026-11-27T06:36:31Z done in T-3969 (batch)
## Follow-ups captured
