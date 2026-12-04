---
id: T-10313
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: foresight
created: 2026-12-03T06:01:37Z
updated: 2026-12-03T17:50:29Z
asked: derived
trigger: foresight-date
trigger_key: 794b55533ac4f81c
dropped_as: mistake
---
# Breakage ahead: plugin/tests/test_retired_models.py:35 holds the date 2026-12-11, which…
## Raw request
> Breakage ahead: plugin/tests/test_retired_models.py:35 holds the date 2026-12-11, which passes in 8 days
> foresight-date plugin/tests/test_retired_models.py:35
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
- 2026-12-03T06:01:37Z created
- 2026-12-03T17:50:29Z dropped: test_retired_models.py:35 passes an explicit today ('2026-12-11') to m.retiring; no clock read; passes with FOREMAN_TODAY=2027-02-01
## Follow-ups captured
