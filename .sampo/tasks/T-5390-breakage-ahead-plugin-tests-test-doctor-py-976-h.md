---
id: T-5390
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: foresight
created: 2026-11-20T06:00:15Z
updated: 2026-11-26T01:51:23Z
trigger: foresight-date
trigger_key: 12ad2398dbed8bab
batched_in: T-6798
---
# Breakage ahead: plugin/tests/test_doctor.py:976 holds the date 2026-11-30, which passes…
## Raw request
> Breakage ahead: plugin/tests/test_doctor.py:976 holds the date 2026-11-30, which passes in 10 days
> foresight-date plugin/tests/test_doctor.py:976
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
- 2026-11-20T06:00:15Z created
- 2026-11-26T01:51:23Z batched into T-6798
## Follow-ups captured
