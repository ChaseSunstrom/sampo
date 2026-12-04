---
id: T-5260
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/measure.py, plugin/tests/test_measure_week.py, docs/map/files-lib-3.md]
depends_on: [T-5005, T-5255]
source: user
created: 2026-11-19T06:13:14Z
updated: 2026-11-26T01:51:19Z
parent: T-4326
big_key: week
big_sig: 1a17d164
harness_plan: big
batched_in: T-6790
---
# The week requests land in the week: sampo measure week-landed
## Raw request
> Child week of T-4326 (Day-time rhythm): The week requests land in the week: sampo measure week-landed
## Interpretation
T-4326's Design, the interfaces this child touches:
- decision: relied on, in a lane: T-5005 plugin/lib/sampo/measure.py, sampo measure NAME with the MEASURES registry; week-landed registers there (child week waits on it)
- decision: file order, so no two children share a file in one wave: MASTER.md conditions, then idle, then review; deferral.py and docs/map/files-lib-5.md conditions, then review, then read; test_defer_conditions.py conditions, then far; cli.py far, then review; night.py idle, then review, then sweep; test_night_trigger.py sweep, then docs; docs/map/files-lib-3.md week, then docs
## Assumptions (confidence)
## Acceptance criteria
- [ ] on a hand-built ledger, week-landed counts only captures whose source is in concerns.USER_SOURCES and that are at least 7 days old in the window, counts a task_done or a task_done_in within 7 days as landed and a plain drop as not, prints the percent, and exits 1 under --min while accept-to-live still reads minutes — verify with `python3 plugin/tests/run.py test_measure_week`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write test_measure_week, then let a MEASURES entry name its ledger kinds and unit, and register week-landed reading capture, task_done and task_done_in events  <- CURRENT
2. [ ] name week-landed in the fmmeasure entry of docs/map/files-lib-3.md
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:14Z created
- 2026-11-19T06:19:47Z set depends_on=['T-5005', 'T-5255']
- 2026-11-26T01:51:19Z batched into T-6790
## Follow-ups captured
