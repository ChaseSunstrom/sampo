---
id: T-5222
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/measure.py, plugin/tests/test_measure_steers.py, docs/map/files-lib-3.md]
depends_on: [T-5005, T-5145]
source: user
created: 2026-11-19T06:12:20Z
updated: 2026-11-26T01:51:17Z
parent: T-4319
big_key: c1
big_sig: bf533771
harness_plan: big
batched_in: T-6786
---
# sampo measure reads the steer meter: avoidable steers per day
## Raw request
> Child c1 of T-4319 (The holds): sampo measure reads the steer meter: avoidable steers per day
## Interpretation
T-4319's Design, the interfaces this child touches:
- note: shared files: T-5005 (lane) creates plugin/lib/sampo/measure.py, plugin/tests/test_measure.py and the fmmeasure rows in MASTER.md and docs/map/files-lib-3.md, so c1 and c4 wait on it. T-3516 (parked, rework) renames every MASTER.md and docs/map bullet from fmX to sampo/X.py; the one-line rows here rebase onto whichever lands first.
- interface: sampo measure NAME (T-5005, plugin/lib/sampo/measure.py) is the one reader of a number; c1 lets a MEASURES entry read the project itself, (p, since, until) -> a value in its own unit, beside the lane-seconds readers, and --max and --min hold that unit. Other milestones reuse this shape rather than add their own (T-4325 f4 says so, T-4321 relies on it); T-4337, T-4310 and T-4314 also plan unit or statistic fields in measure.py: whichever lands first sets the shape and the rest build on it.
- interface: measure names this milestone registers in measure.py: avoidable-steers (avoidable steer rows per day over the window, from steermeter.rows and rate), avoidable-steers-change (that figure minus the window before), false-holds (share of scored holds that were false), ignored-holds (scored holds whose concern was still open with no task an hour on).
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo measure avoidable-steers --window 7 gives avoidable rows per day from a seeded book and exits 1 past --max; avoidable-steers-change is below 0 when the week fell; the lane measures still read minutes — verify with `python3 plugin/tests/run.py test_measure_steers test_measure`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] red tests over a seeded steers.jsonl (avoidable and not, unread rows, two weeks): the per-day value, the change, exit 1 past --max, the unit in the JSON and the line  <- CURRENT
2. [ ] a MEASURES entry may read the project with its own unit; register avoidable-steers and avoidable-steers-change from steermeter.rows and rate; update the fmmeasure row in docs/map/files-lib-3.md
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:12:20Z created
- 2026-11-19T06:19:21Z set depends_on=['T-5005', 'T-5145']
- 2026-11-26T01:51:17Z batched into T-6786
## Follow-ups captured
