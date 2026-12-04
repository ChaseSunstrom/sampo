---
id: T-5097
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/train.py, plugin/tests/test_train_gate_first_failure.py]
depends_on: [T-5092, T-5047, T-4986]
source: user
created: 2026-11-19T06:10:26Z
updated: 2026-11-26T01:51:10Z
parent: T-4309
big_key: c4
big_sig: 6290f6f6
harness_plan: big
batched_in: T-6773
---
# The train merged-tree gate names failing tests from its first run record
## Raw request
> Child c4 of T-4309 (Tests cost what changed): The train merged-tree gate names failing tests from its first run record
## Interpretation
T-4309's Design, the interfaces this child touches:
- note: existing (done): T-3306 hub files select by changed symbol (cli._hub_tests, map.changed_symbols); T-3603 the run-cache source of the affected set (map.ran_tests); T-3468 and T-3666 the ship takes the gates pass and the verify uncached full pass on its tree (release._gated_pass, release._verified, lanes.pm_full_pass); T-4268 and T-4286 sampo check and lane accept name failures from the record (cli._cmd_check run_ids, train lane check near train.py 3461).
- interface: a site that may run tests again stamps its first run with core.new_run_id(cmd) and passes run_id to core.run_command; test_first_failure_sites (c5) holds every call of lanes.pm_rerun_cmd, release._rerun_red and each flake rerun of the same command in release.py, lanes.py, train.py and cli.py to that
## Assumptions (confidence)
## Acceptance criteria
- [ ] a red gate row on the merged tree carries firsts from its own record, and the left-out, bisection and flaky notes name each failing test with its first exception line without a run to learn them — verify with `python3 plugin/tests/run.py test_train_gate_first_failure`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] once T-4986 has landed (it reworks train._blame and the bisection round in train._run), stamp the gate runs in land_train run1 (the merged tree, the confirm, the bisection probes) and fill each row firsts from core.first_failures, as T-5047 does for the base probe  <- CURRENT
2. [ ] _blame and _why_red read the row firsts before the output text
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:10:26Z created
- 2026-11-19T06:18:03Z set depends_on=['T-5092', 'T-5047', 'T-4986']
- 2026-11-26T01:51:10Z batched into T-6773
## Follow-ups captured
