---
id: T-5226
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/hooks.py, plugin/tests/test_wake_builders.py]
depends_on: [T-5045, T-3540, T-5223]
source: user
created: 2026-11-19T06:12:36Z
updated: 2026-11-26T01:51:16Z
parent: T-4320
big_key: wake
big_sig: 99f6fc1f
harness_plan: big
batched_in: T-6785
---
# A session idle on its builders is woken when one stalls or hangs
## Raw request
> Child wake of T-4320 (Nothing sits): A session idle on its builders is woken when one stalls or hangs
## Interpretation
T-4320's Design, the interfaces this child touches:
- decision: a stalled lane is already noticed: lanes.stalled (FM_STALL_MIN 15 min, T-1156, plugin/lib/sampo/lanes.py:930), lanes.stop_causes and recovery_line in sampo next (core.py:7578) and in the drive (hooks.py:6508), dormant lanes off the builder cap (lanes._stalled_ids, T-4153); missing is the wake: the drive wait record leaves agents out (hooks.py:6628, not agents: they end), so the timer exits at once when a turn waits on builders alone
## Assumptions (confidence)
## Acceptance criteria
- [ ] a Stop that waits on builder agents (alone or beside jobs) arms the wait-timer; it sleeps to the earliest lane stall (FM_STALL_MIN with no lane change) or call deadline (STUCK_CALL_S), re-reads on waking and arms again until the builders return or its own hook time runs out; a lane past the limit or a hung call wakes the session once (exit 2) with the task or agent, the cause and its one recovery; a lane whose builder has a call running under STUCK_CALL_S, a lane that moved, a call that ended, a returned builder or a user turn stay quiet; no display and no systemd timer needed — verify with `python3 plugin/tests/run.py test_wake_builders`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] tests first in plugin/tests/test_wake_builders.py with a fake lane and call stamp, short limits through the env and DISPLAY unset  <- CURRENT
2. [ ] the drive records the builders out (task id and lane path, from the briefs whose builder is out) as lanes in its wait record; wait_timer arms on them as well as on jobs, re-reads lanes.stalled (fresh briefs, not its cache) and core.stuck_calls at each deadline and says each once through hooks._wait_claim
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:12:36Z created
- 2026-11-19T06:19:22Z set depends_on=['T-5045', 'T-3540', 'T-5223']
- 2026-11-26T01:51:16Z batched into T-6785
## Follow-ups captured
