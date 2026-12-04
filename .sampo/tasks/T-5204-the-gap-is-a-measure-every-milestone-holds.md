---
id: T-5204
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/measure.py, plugin/tests/test_measure_yardstick.py, docs/map/files-lib-3.md]
depends_on: [T-5005, T-5009, T-5116]
source: user
created: 2026-11-19T06:11:58Z
updated: 2026-11-26T01:51:16Z
parent: T-4314
big_key: c4
big_sig: 3053d7f0
harness_plan: big
batched_in: T-6784
---
# The gap is a measure every milestone holds
## Raw request
> Child c4 of T-4314 (The yardstick): The gap is a measure every milestone holds
## Interpretation
T-4314's Design, the interfaces this child touches:
- decision: relied on, in a lane: T-5006 plugin/lib/sampo/yardstick.py rows, arm_of, gap, table over bench cases, SWE results.jsonl and tbench results.json; T-5005 plugin/lib/sampo/measure.py, sampo measure NAME with its MEASURES registry
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo measure yardstick-gap, yardstick-gap:KIND and yardstick-suites read the newest paired recorded row in the window (an unpaired row is passed over), print points, exit 1 past --max, under --min or with no row, and an unknown kind is a usage error naming the kinds — verify with `python3 plugin/tests/run.py test_measure_yardstick`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write test_measure_yardstick on a temp state dir with recorded rows (paired and unpaired, in and out of the window), then the file-backed measures and their unit in measure.py and the measure line in docs/map/files-lib-3.md  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:11:58Z created
- 2026-11-19T06:19:14Z set depends_on=['T-5005', 'T-5009', 'T-5116']
- 2026-11-26T01:51:16Z batched into T-6784
## Follow-ups captured
