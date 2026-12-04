---
id: T-5229
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/hooks.py, plugin/tests/test_wait_typical.py]
depends_on: [T-5226, T-5228]
source: user
created: 2026-11-19T06:12:41Z
updated: 2026-11-26T01:51:16Z
parent: T-4320
big_key: waittyp
big_sig: b39e3d10
harness_plan: big
batched_in: T-6785
---
# A waited job wakes the session past 1.5 times its own typical
## Raw request
> Child waittyp of T-4320 (Nothing sits): A waited job wakes the session past 1.5 times its own typical
## Interpretation
T-4320's Design, the interfaces this child touches:
- decision: a stalled lane is already noticed: lanes.stalled (FM_STALL_MIN 15 min, T-1156, plugin/lib/sampo/lanes.py:930), lanes.stop_causes and recovery_line in sampo next (core.py:7578) and in the drive (hooks.py:6508), dormant lanes off the builder cap (lanes._stalled_ids, T-4153); missing is the wake: the drive wait record leaves agents out (hooks.py:6628, not agents: they end), so the timer exits at once when a turn waits on builders alone
## Assumptions (confidence)
## Acceptance criteria
- [ ] the drive records each waited job typical (selfcheck.typical_of by its command, its kind or the train) as typ in its wait record, and the wait-timer wakes once the job is over_typical, the line naming elapsed against typical; with no history JOB_TYPICAL_MIN and LONG_JOB_S hold as before, a typical only brings the deadline earlier, and a turn or a later Stop cancels it — verify with `python3 plugin/tests/run.py test_wait_typical`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] tests first in plugin/tests/test_wait_typical.py; the drive fills typ beside kinds in wait_jobs; the wait_timer deadline is the earlier of job_limit and the over_typical point; wait_wake states elapsed against typical  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:12:41Z created
- 2026-11-26T01:51:16Z batched into T-6785
## Follow-ups captured
