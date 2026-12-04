---
id: T-9125
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T22:56:21Z
updated: 2026-12-03T17:55:47Z
asked: derived
---
# test_parallel: test_a_task_on_the_same_files_waits_for_the_pending_merge fails at base…
## Raw request
> test_parallel: test_a_task_on_the_same_files_waits_for_the_pending_merge fails at base faf1db2b2f too: after the fake merge T-0001 is still unlanded, so T-0002 waits on its files (queue: waits on an unlanded lane's files)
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
- 2026-11-30T22:56:21Z created
- 2026-12-03T17:55:47Z dropped: stale: test_parallel test_a_task_on_the_same_files_waits_for_the_pending_merge passes alone on trunk (1 passed, 15 s)
## Follow-ups captured
