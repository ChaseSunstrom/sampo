---
id: T-4248
type: PERFORMANCE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T10:44:35Z
updated: 2026-11-26T01:50:14Z
batched_in: T-6667
---
# The load gate (no new lane over 1.5 per CPU) reads the 1-minute load average, which lags…
## Raw request
> the load gate (no new lane over 1.5 per CPU) reads the 1-minute load average, which lags a finished burst by minutes and counts sleepers: at 04:46 it refused a lane at 26.9 while the CPU was 70% idle and /proc/pressure/cpu avg10 was 0.4; read CPU pressure (avg10) or the run queue instead, keep the load average only as a fallback where PSI is missing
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
- 2026-11-11T10:44:35Z created
- 2026-11-26T01:50:14Z batched into T-6667
## Follow-ups captured
