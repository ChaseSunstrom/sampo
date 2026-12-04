---
id: T-5225
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/measure.py, plugin/lib/sampo/cli.py, plugin/tests/test_holds_measure.py, docs/map/files-lib-3.md]
depends_on: [T-5222, T-5223, T-5224, T-5005, T-5221]
source: user
created: 2026-11-19T06:12:24Z
updated: 2026-11-26T01:51:17Z
parent: T-4319
big_key: c4
big_sig: 1329170e
harness_plan: big
batched_in: T-6786
---
# The hold gauge is read in sampo measure and sampo status
## Raw request
> Child c4 of T-4319 (The holds): The hold gauge is read in sampo measure and sampo status
## Interpretation
T-4319's Design, the interfaces this child touches:
- note: done: T-4189 a repeated report reopens the cause: concerns.repeated, act and tick (plugin/lib/sampo/concerns.py:953-1111), run by sampo steers --tick from the Stop hook detached spawn (steermeter.spawn_detached); the finish gate concerns.safe_gaps in plugin/lib/sampo/cli.py:1087.
- note: shared files: T-5005 (lane) creates plugin/lib/sampo/measure.py, plugin/tests/test_measure.py and the fmmeasure rows in MASTER.md and docs/map/files-lib-3.md, so c1 and c4 wait on it. T-3516 (parked, rework) renames every MASTER.md and docs/map bullet from fmX to sampo/X.py; the one-line rows here rebase onto whichever lands first.
- interface: sampo measure NAME (T-5005, plugin/lib/sampo/measure.py) is the one reader of a number; c1 lets a MEASURES entry read the project itself, (p, since, until) -> a value in its own unit, beside the lane-seconds readers, and --max and --min hold that unit. Other milestones reuse this shape rather than add their own (T-4325 f4 says so, T-4321 relies on it); T-4337, T-4310 and T-4314 also plan unit or statistic fields in measure.py: whichever lands first sets the shape and the rest build on it.
- interface: measure names this milestone registers in measure.py: avoidable-steers (avoidable steer rows per day over the window, from steermeter.rows and rate), avoidable-steers-change (that figure minus the window before), false-holds (share of scored holds that were false), ignored-holds (scored holds whose concern was still open with no task an hour on).
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo measure false-holds and ignored-holds answer from holdscore.score and exit 1 past --max; a hold a Stop run booked is scored by them an hour on; sampo status prints one Holds line for the week once a hold was booked, and none before — verify with `python3 plugin/tests/run.py test_holds_measure`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] red tests with seeded holds: the two measures and their bounds; one end-to-end case from a Stop run hold to its score; the status line present with a hold and absent without  <- CURRENT
2. [ ] register false-holds and ignored-holds in measure.py from holdscore.score; one guarded line in cmd_status beside the steer meter line (plugin/lib/sampo/cli.py); add both names to the fmmeasure row in docs/map/files-lib-3.md
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:12:24Z created
- 2026-11-19T06:19:22Z set depends_on=['T-5222', 'T-5223', 'T-5224', 'T-5005', 'T-5221']
- 2026-11-26T01:51:17Z batched into T-6786
## Follow-ups captured
