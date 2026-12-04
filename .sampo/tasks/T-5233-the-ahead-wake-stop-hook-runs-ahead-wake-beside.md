---
id: T-5233
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/hooks/ahead-wake, plugin/hooks/hooks.json, plugin/tests/test_docs.py, plugin/tests/test_ahead_wake.py, docs/map/files-1.md]
depends_on: [T-5232, T-4532]
source: user
created: 2026-11-19T06:12:48Z
updated: 2026-11-26T01:50:48Z
parent: T-4321
big_key: c4
big_sig: 20cc66d7
harness_plan: big
batched_in: T-6731
---
# The ahead-wake Stop hook runs ahead.wake beside wait-timer
## Raw request
> Child c4 of T-4321 (Predict, probe, act, score): The ahead-wake Stop hook runs ahead.wake beside wait-timer
## Interpretation
T-4321's Design, the interfaces this child touches:
- note: gap (review): plugin/tests/test_docs.py:503-508 asserts exactly one asyncRewake Stop hook and that it is wait-timer: a second waker must change that rule in the same change (c4).
- note: no duplicate (review): no task names ahead-wake, ahead.wake, the foresight measures or cross-session scoring. T-4320 (m3, planned) wakes idle sessions for stalled builders and long waits through wait-timer (hooks.wait_timer), not for a foresight row, and adds no Stop hook. T-4532 (captured research) is the live check of the asyncRewake wake itself.
- note: shared files: the docs/map rows are one line each; T-3516 (parked) renames every docs/map bullet, so they rebase onto whichever lands first. T-5026 (lane) changes 7 lines of ahead.py and T-3360 (lane) one line of hooks.json; no lane rewrites ahead.py, hooks.py or hooks.json heavily (61 lines of hooks.py at most).
- interface: ahead.wake(raw) -> 0 or 2 (the lead line on stderr) in plugin/lib/sampo/ahead.py (c1) is the body of plugin/hooks/ahead-wake (c4), a second asyncRewake Stop hook in plugin/hooks/hooks.json listed after wait-timer, exec form, empty args, timeout above WAKE_S; it books ahead.act(p, row_id, woke, session=sid).
## Assumptions (confidence)
## Acceptance criteria
- [ ] hooks.json lists hooks/ahead-wake as a second asyncRewake Stop hook after wait-timer, exec form with empty args and a timeout above WAKE_S, and test_docs' waker rule names both; the script exits 0 at once on an empty or broken payload or any error, exits 2 with the lead on stderr for a seeded confirmed do row of its turn, and a newer Stop's wake of the same session ends the older one — verify with `python3 plugin/tests/run.py test_ahead_wake test_docs`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] red tests: the script on a broken payload exits 0 quickly; on a seeded project with a short wait it exits 2 with the lead; two Stops of one session leave one wake running; the test_docs waker rule counts wait-timer and ahead-wake by name  <- CURRENT
2. [ ] plugin/hooks/ahead-wake built as wait-timer is (any error exits 0, SIGTERM exits 0, one pid file per session), the hooks.json entry, the test_docs waker rule, a row in docs/map/files-1.md
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:12:48Z created
- 2026-11-19T06:19:23Z set depends_on=['T-5232', 'T-4532']
- 2026-11-26T01:50:48Z batched into T-6731
## Follow-ups captured
