---
id: T-6277
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: foresight
created: 2026-11-24T06:00:13Z
updated: 2026-11-28T01:28:29Z
asked: derived
trigger: foresight-date
trigger_key: 1430dfcab2fb6821
done_in: T-6767
---
# Breakage ahead: plugin/tests/test_genesis.py:1338 holds the date 2026-12-01, which…
## Raw request
> Breakage ahead: plugin/tests/test_genesis.py:1338 holds the date 2026-12-01, which passes in 7 days
> foresight-date plugin/tests/test_genesis.py:1338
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
- 2026-11-24T06:00:13Z created
- 2026-11-26T01:51:07Z batched into T-6767
- 2026-11-28T01:28:29Z done in T-6767 (batch)
## Follow-ups captured
