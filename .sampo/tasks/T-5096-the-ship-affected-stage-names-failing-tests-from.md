---
id: T-5096
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/release.py, plugin/tests/test_ship_affected_names.py]
depends_on: [T-5092, T-5046]
source: user
created: 2026-11-19T06:10:26Z
updated: 2026-11-26T01:51:10Z
parent: T-4309
big_key: c3
big_sig: 3880e591
harness_plan: big
batched_in: T-6773
---
# The ship affected stage names failing tests from its first run record
## Raw request
> Child c3 of T-4309 (Tests cost what changed): The ship affected stage names failing tests from its first run record
## Interpretation
T-4309's Design, the interfaces this child touches:
- interface: a site that may run tests again stamps its first run with core.new_run_id(cmd) and passes run_id to core.run_command; test_first_failure_sites (c5) holds every call of lanes.pm_rerun_cmd, release._rerun_red and each flake rerun of the same command in release.py, lanes.py, train.py and cli.py to that
## Assumptions (confidence)
## Acceptance criteria
- [ ] a ship stopped by its affected stage names up to three failing tests with their exception lines from the stage own record, as the full run refusal does — verify with `python3 plugin/tests/run.py test_ship_affected_names`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] stamp release._affected_first run and its one slot-cut retry with a run id, and build its refusal from core.first_failures  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:10:26Z created
- 2026-11-19T06:18:03Z set depends_on=['T-5092', 'T-5046']
- 2026-11-26T01:51:10Z batched into T-6773
## Follow-ups captured
