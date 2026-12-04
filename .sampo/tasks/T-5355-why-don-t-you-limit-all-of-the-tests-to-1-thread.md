---
id: T-5355
type: FEATURE
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-19T08:41:48Z
updated: 2026-12-03T17:55:04Z
explore: true
confirm: true
---
# Why don't you limit all of the tests to 1 thread, so everything else is usable
## Raw request
> why don't you limit all of the tests to 1 thread, so everything else is usable
> (fm second session: why don't you limit all of the tests to 1 thread, so everything else is usable — the closest closed item is putting agent sessions at idle priority through systemd, which is a different mechanism. Nothing shows the tests themselves were capped at one thread.)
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
- 2026-11-19T08:41:48Z created
- 2026-12-03T17:55:04Z dropped: stale: asks why tests are not limited to 1 thread; the need (other work stays usable) is met on trunk by idle priority for sessions and tests (T-4988, plugin/lib/sampo/cpu.py cap T-3592, NO_CPU_IDLE switch) and the app CPU cap; question with no open deliverable
## Follow-ups captured
