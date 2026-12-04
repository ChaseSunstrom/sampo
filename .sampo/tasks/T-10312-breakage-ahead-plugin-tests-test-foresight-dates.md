---
id: T-10312
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: foresight
created: 2026-12-03T06:01:25Z
updated: 2026-12-03T17:50:25Z
asked: derived
trigger: foresight-date
trigger_key: 66d71c8300e89118
dropped_as: mistake
---
# Breakage ahead: plugin/tests/test_foresight_dates.py:43 holds the date 2026-12-11, which…
## Raw request
> Breakage ahead: plugin/tests/test_foresight_dates.py:43 holds the date 2026-12-11, which passes in 8 days
> foresight-date plugin/tests/test_foresight_dates.py:43
> Probe: plugin/tests/helpers.py compares the clock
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
- 2026-12-03T06:01:25Z created
- 2026-12-03T17:50:25Z dropped: test_foresight_dates reads no clock: explicit today=/FOREMAN_TODAY pins; its 2026-12-11 tests pass with FOREMAN_TODAY=2027-02-01 (sibling T-9922..T-9924 dropped alike)
## Follow-ups captured
