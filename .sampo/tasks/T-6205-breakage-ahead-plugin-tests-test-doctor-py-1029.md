---
id: T-6205
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: foresight
created: 2026-11-23T06:00:19Z
updated: 2026-11-26T01:51:23Z
asked: derived
trigger: foresight-date
trigger_key: 254bbe289fa2c038
batched_in: T-6798
---
# Breakage ahead: plugin/tests/test_doctor.py:1029 holds the date 2026-11-30, which passes…
## Raw request
> Breakage ahead: plugin/tests/test_doctor.py:1029 holds the date 2026-11-30, which passes in 7 days
> foresight-date plugin/tests/test_doctor.py:1029
> Probe: the file compares the clock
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
- 2026-11-23T06:00:19Z created
- 2026-11-26T01:51:23Z batched into T-6798
## Follow-ups captured
