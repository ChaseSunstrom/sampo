---
id: T-7980
type: FIX
tier: S
status: captured
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/shadow.py]
depends_on: []
source: discovered
created: 2026-11-29T09:44:21Z
updated: 2026-11-29T23:28:24Z
asked: derived
batched_in: T-8446
---
# Lane removal races a live builder (a non-cache file added between _is_cache and the…
## Raw request
> Lane removal races a live builder (a non-cache file added between _is_cache and the delete: re-check or fail closed when the lane is busy), and a SIGKILLed shadow watcher leaves its temp home with no reaper (sweep stale shadow temp homes)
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
- 2026-11-29T09:44:21Z created
- 2026-11-29T23:28:24Z batched into T-8446
## Follow-ups captured
