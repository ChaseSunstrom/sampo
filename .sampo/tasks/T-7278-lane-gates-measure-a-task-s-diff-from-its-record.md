---
id: T-7278
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T09:23:38Z
updated: 2026-11-30T04:26:24Z
asked: derived
inferred_deps: [T-3339]
inferred_why: T-3339: named in its request
done_in: T-8316
---
# Lane gates measure a task's diff from its recorded base_tree (set at focus); a task…
## Raw request
> FIX: lane gates measure a task's diff from its recorded base_tree (set at focus); a task focused weeks before its close reads every trunk change as its own, so the speed, scope and sensitive gates refuse on files the task never touched (T-3339 closed on this)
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
- 2026-11-27T09:23:38Z created
- 2026-11-29T23:25:49Z batched into T-8316
- 2026-11-30T04:26:24Z done in T-8316 (batch)
## Follow-ups captured
