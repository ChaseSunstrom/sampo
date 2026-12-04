---
id: T-9800
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T00:42:11Z
updated: 2026-12-03T18:01:06Z
asked: derived
---
# The hourly foreman-tick wakes the idle lead at most once per tick, when the watchdog…
## Raw request
> FEATURE: the hourly foreman-tick wakes the idle lead at most once per tick, when the watchdog finds work only the lead can do (T-7060 scope split)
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
- 2026-12-02T00:42:11Z created
- 2026-12-03T18:01:06Z dropped: stale: T-7060 was reshaped by the user steer into the event-driven sentinel (not the hourly tick); sentinel.py:616 wakes the lead via bus.wake and restarts the runner (T-7061); Merge T-7060 (69917eed05)
## Follow-ups captured
