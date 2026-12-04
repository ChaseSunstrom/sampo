---
id: T-6558
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/tests/test_risk_collisions.py, plugin/lib/sampo/risk.py]
depends_on: []
source: discovered
created: 2026-11-25T23:57:57Z
updated: 2026-12-01T04:29:23Z
asked: derived
plan_verify: [python3 -m pytest -q plugin/tests/test_risk_collisions.py, python3 -m pytest -q plugin/tests/test_risk.py]
done_in: T-8320
---
# test_risk_collisions Replay fails in the minutes before UTC midnight: its 8 rows from base = now - 2 days span two days, reading (3, 0) for (8, 5)
## Raw request
> test_risk_collisions Replay fails in the minutes before UTC midnight: its 8 rows from base = now - 2 days span two days, reading (3, 0) for (8, 5)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] the replay test passes at any clock time — verify with `python3 plugin/tests/run.py test_risk_collisions -k replay_lists`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] pin base to midday of its day  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-25T23:57:57Z created
- 2026-11-27T12:28:46Z planning pass: scope plugin/tests/test_risk_collisions.py, plugin/lib/sampo/risk.py
- 2026-11-29T23:25:54Z batched into T-8320
- 2026-12-01T04:29:23Z done in T-8320 (batch)
## Follow-ups captured
