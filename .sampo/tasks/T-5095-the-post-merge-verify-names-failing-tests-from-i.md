---
id: T-5095
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_pm_first_failure.py]
depends_on: [T-5092]
source: user
created: 2026-11-19T06:10:26Z
updated: 2026-11-26T01:51:09Z
parent: T-4309
big_key: c2
big_sig: 8b860e0f
harness_plan: big
batched_in: T-6772
---
# The post-merge verify names failing tests from its first run record
## Raw request
> Child c2 of T-4309 (Tests cost what changed): The post-merge verify names failing tests from its first run record
## Interpretation
T-4309's Design, the interfaces this child touches:
- interface: a site that may run tests again stamps its first run with core.new_run_id(cmd) and passes run_id to core.run_command; test_first_failure_sites (c5) holds every call of lanes.pm_rerun_cmd, release._rerun_red and each flake rerun of the same command in release.py, lanes.py, train.py and cli.py to that
- note: risk: T-4308 (Live at once) plans the verify behind and its revert in plugin/lib/sampo/lanes.py and a checks field on pm_full_pass rows (its c5); c2 and a2 touch only the verify naming and its pass lookup there. T-4312 may plan the parser built per verb for CPU; b1 changes only what the recorder keys, not how the parser is built.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a red verify first run is stamped with a run id, and its red, flaky, inherited and reverted log lines and its postmerge record name each failing test with its first exception line from that run record, with no further run — verify with `python3 plugin/tests/run.py test_pm_first_failure`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] stamp the verify full run (lanes pm_verify) and the HEAD run (_pm_green_at) with core.new_run_id, and keep core.first_failures in the postmerge record  <- CURRENT
2. [ ] say those names in the task log lines and the postmerge_red reason; the run alone still decides a flake
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:10:26Z created
- 2026-11-26T01:51:09Z batched into T-6772
## Follow-ups captured
