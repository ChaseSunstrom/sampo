---
id: T-5265
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/night.py, plugin/tests/test_night.py, plugin/tests/test_night_trigger.py]
depends_on: [T-5262, T-5263]
source: user
created: 2026-11-19T06:13:15Z
updated: 2026-11-26T01:51:19Z
parent: T-4326
big_key: sweep
big_sig: a33268f4
harness_plan: big
batched_in: T-6790
---
# No nightly clock is left
## Raw request
> Child sweep of T-4326 (Day-time rhythm): No nightly clock is left
## Interpretation
T-4326's Design, the interfaces this child touches:
- decision: relied on, done: T-3303 plugin/lib/sampo/blocked.py, the hourly blocked review on night.tick (night.py:479; due, review, record, verdict cache per task and reason, models.decide on the own and loopback backends of the user only): the deferred review copies its shape
- decision: file order, so no two children share a file in one wave: MASTER.md conditions, then idle, then review; deferral.py and docs/map/files-lib-5.md conditions, then review, then read; test_defer_conditions.py conditions, then far; cli.py far, then review; night.py idle, then review, then sweep; test_night_trigger.py sweep, then docs; docs/map/files-lib-3.md week, then docs
- note: in flight on night.py and test_night.py: T-3265 (its lane stopped on a conflict since 2026-11-08; 61 lines) and T-5038 (a 7-line night candidate); neither rewrites the file, so no child waits on them, and the later one to land rebases
## Assumptions (confidence)
## Acceptance criteria
- [ ] night.units and write_staged hold only the hourly tick unit and cron line and the plan lines name the idle trigger and its catch-up; install removes an installed foreman-night unit of the project and uninstall still removes one; night.liveness names an installed foreman-night timer as a leftover nightly clock; the night help names the idle trigger, the catch-up and how to change the interval — verify with `python3 plugin/tests/run.py test_night_trigger`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write test_night_trigger, then drop the 02:30 unit from units and write_staged, remove an old nightly unit in install, keep its name in uninstall, name it in liveness, and update test_night where it asserted the nightly unit  <- CURRENT
2. [ ] rewrite the night docstring and help
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:15Z created
- 2026-11-26T01:51:19Z batched into T-6790
## Follow-ups captured
