---
id: T-5102
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/tests/test_close_first_failure.py]
depends_on: [T-5092, T-5101]
source: user
created: 2026-11-19T06:10:26Z
updated: 2026-11-26T01:51:11Z
parent: T-4309
big_key: c6
big_sig: 598d9b6b
harness_plan: big
batched_in: T-6775
---
# The close linked tests name failing tests from their first run record
## Raw request
> Child c6 of T-4309 (Tests cost what changed): The close linked tests name failing tests from their first run record
## Interpretation
T-4309's Design, the interfaces this child touches:
- note: existing (in flight, lanes): T-4288 tests stop stating the package for the covered note, the sampo.stamp audit event, sampo check --affected --why and the newest-record rule (cli.py, map.py, recall.py, helpers.py, runcover.py); T-5046 a refused ship full run names failing tests from its record (release._red_tests, built); T-5047 the train base probe and lane probe name failing tests from their record (train._first_failures, being built); T-4862 a lane check retry keeps the first try log; T-4986 a train bisection finds every culprit in one round (built, not merged: it reworks train._blame and the bisection in train._run, which c4 also edits).
- note: review 2026-11-19: second-run sites the first draft missed: cli._close_affected (sampo task finish runs the linked tests again for a flake and its refusal names the second run failures, with no run id) and the cmd_sentinel stored-check rerun (it keeps the second run output); c6 takes both and c5 scans cli.py too.
- interface: a site that may run tests again stamps its first run with core.new_run_id(cmd) and passes run_id to core.run_command; test_first_failure_sites (c5) holds every call of lanes.pm_rerun_cmd, release._rerun_red and each flake rerun of the same command in release.py, lanes.py, train.py and cli.py to that
- interface: a run-cache key plugin/lib/sampo/cli.py::_build_parser@VERB names one verb registration; a class records it when its process registered that verb for real (a sampo.parser audit event from cli add), and the whole function when it built every verb (b1); map.py names the segment a changed line falls in by the same rule (b5)
- note: external tasks each child waits on (no field for them in a block, so said here and in its first step): c1 on T-5046 and T-5047; c3 on T-5046; c4 on T-5047 and T-4986; a1, b1, b2, b3 and b5 on T-4288 (it edits run.py, runcover.py, cli.py, map.py, recall.py and helpers.py).
## Assumptions (confidence)
## Acceptance criteria
- [ ] a task finish whose linked tests fail on the first run and again on the flake rerun names each failing test with its first exception line from the first run record in its refusal and its close_affected event; a red first run that passes on the rerun is said flaky with the first run names; a sentinel stored check red twice keeps its first run names — verify with `python3 plugin/tests/run.py test_close_first_failure`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] stamp the first run in cli._close_affected and in the cmd_sentinel stored-check loop with core.new_run_id, pass run_id to core.run_command, and on a red first run read core.first_failures; the second run still decides a flake  <- CURRENT
2. [ ] test a red then red close, a red then green close, a stored check red twice, and a first run that left no record (the output blocks)
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:10:26Z created
- 2026-11-26T01:51:11Z batched into T-6775
## Follow-ups captured
