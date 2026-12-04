---
id: T-5205
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/yardrun.py, plugin/tests/test_yardrun.py, docs/map/files-lib-4.md]
depends_on: [T-5203, T-5006, T-5009]
source: user
created: 2026-11-19T06:11:58Z
updated: 2026-11-26T01:51:16Z
parent: T-4314
big_key: c2
big_sig: 61d61a24
harness_plan: big
batched_in: T-6784
---
# yardrun pins one task set and runs it on either arm
## Raw request
> Child c2 of T-4314 (The yardstick): yardrun pins one task set and runs it on either arm
## Interpretation
T-4314's Design, the interfaces this child touches:
- decision: waves: c1 and c4 share no file and run first; c2 after c1, c3 after c2, c5 after c3 and c4; docs/map/files-lib-4.md is c1 then c2; plugin/tests/test_yardrun.py is c2 then c3
## Assumptions (confidence)
## Acceptance criteria
- [ ] yardrun.pin writes one set; yardrun.run on arm local and on arm claude hands the same SWE ids, Terminal-Bench ids and long exam run to fake runners (the claude replay with a limit of every pinned goal); a suite that cannot run is skipped with its reason in the run record; the recorded gap is paired, counts only the newest run of each arm on the pinned ids and names both models — verify with `python3 plugin/tests/run.py test_yardrun`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write test_yardrun with fake bench_swe.run, benchtb.run_bench, long.run, long.grade and a fake budget check, then yardrun.pin, yardrun.run and the run record  <- CURRENT
2. [ ] record the paired gap row through the T-5009 ledger and add the yardrun line to docs/map/files-lib-4.md
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:11:58Z created
- 2026-11-19T06:19:15Z set depends_on=['T-5203', 'T-5006', 'T-5009']
- 2026-11-26T01:51:16Z batched into T-6784
## Follow-ups captured
