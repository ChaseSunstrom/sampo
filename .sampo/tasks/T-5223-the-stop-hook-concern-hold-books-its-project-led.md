---
id: T-5223
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/hooks.py, plugin/tests/test_concern_hold_ledger.py]
depends_on: [T-4218, T-5212]
source: user
created: 2026-11-19T06:12:24Z
updated: 2026-11-26T01:51:16Z
parent: T-4319
big_key: c2
big_sig: 9ae2f0b9
harness_plan: big
batched_in: T-6785
---
# The Stop hook concern hold books its project ledger event
## Raw request
> Child c2 of T-4319 (The holds): The Stop hook concern hold books its project ledger event
## Interpretation
T-4319's Design, the interfaces this child touches:
- note: done: T-4202 the stop hold: hooks._concern_hold (plugin/lib/sampo/hooks.py:6386, called at 5536 on the drive path) over concerns.hold and hold_reason (plugin/lib/sampo/concerns.py:467, 499); capped once per saying and five concerns, off with the drive or a pause. Today it books only a machine-wide _event (hooks.py:6415), never the project ledger.
- interface: c2: the Stop hook concern hold also books c.log_event(p, "concern_hold", session=sid, data={"concerns": ids}) in the project ledger beside its global event (plugin/lib/sampo/hooks.py), so a report reads it with c.ledger_events(p, kinds) and never the machine-wide events file. c3 tests on ledger events of this exact shape, so it needs no wait on c2.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a Stop whose concern hold fires books one concern_hold event in the project ledger with the session and the held concern ids, and a Stop that holds nothing books none — verify with `python3 plugin/tests/run.py test_concern_hold_ledger`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] red tests: a seeded book with an unanswered concern and a Stop run that holds it, read back with c.ledger_events(p, kinds=("concern_hold",)); a second Stop on the same saying and a Stop with no concern book nothing  <- CURRENT
2. [ ] one c.log_event line in hooks._concern_hold beside its _event, on the branch that returns the reason
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:12:24Z created
- 2026-11-19T06:19:21Z set depends_on=['T-4218', 'T-5212']
- 2026-11-26T01:51:16Z batched into T-6785
## Follow-ups captured
