---
id: T-10443
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T16:57:36Z
updated: 2026-12-03T16:58:03Z
asked: derived
---
# Escalation ledger: pilot_escalate rows carry a verdict digest, a reason code and a join to the lane's later outcome
## Raw request
> Escalation ledger: pilot_escalate rows carry a verdict digest, a reason code and a join to the lane's later outcome
## Interpretation
Reading 1 (chosen): the two pilot_escalate writers (lens review at lanepilot.py:666, fix round at :1998) add a short reason code and a verdict digest next to the 300-char prose reason, and a pure join helper reads a ledger and returns each escalation with the lane's later outcome (landed, reopened, exception, open); rows without the new fields stay readable. Reading 2 (ruled out): a new ledger file or a schema migration of old rows, because the event log already holds every needed row and legacy rows only need a default.
## Assumptions (confidence)
## Acceptance criteria
- [ ] New pilot_escalate rows carry digest and reason code, legacy rows still read — verify with `python3 plugin/tests/run.py test_lanepilot -k EscalationLedger`
- [ ] A join function returns per-escalation outcome from a fixture ledger — verify with `python3 plugin/tests/run.py test_lanepilot -k EscalationLedger`
## Non-goals
## Approach (options → choice → why)
Option 1: extend the event data dicts in place plus a pure join function in lanepilot.py over event rows; likely outcome: small diff, old rows read with defaults. Option 2: use-what-exists: reuse the lanes.py outcomes reader and only add the fields; likely outcome: the outcomes reader is per task fate, not per escalation event, so it still needs a join step. Option 3: do-less: add the reason code only; fails if the return on an escalation stays unmeasurable, which was the point. Option 4: parse the prose reason after the fact; fails if wording changes and the code drifts from the text. Choice 1 (80%): smallest change that records data at write time and joins at read time.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Red first: EscalationLedger tests for new fields, legacy rows and the outcome join  <- CURRENT
2. [ ] Add reason enum and verdict digest to both pilot_escalate writers in lanepilot.py, keeping the prose reason
3. [ ] Add the join helper (escalation to later lane_landed, lane_reopened_by_revert, pilot_exception) and run the tests
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k EscalationLedger` → ✗ exit 1 · run.py: no test matches test_lanepilot with -k EscalationLedger [ran] [world c30dcdb9a4] (2026-12-03T16:58:03Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k EscalationLedger` → ✗ exit 1 · run.py: no test matches test_lanepilot with -k EscalationLedger [ran] [world c30dcdb9a4] (2026-12-03T16:58:03Z)
## Log
- 2026-12-03T16:57:36Z created
## Follow-ups captured
