---
id: T-5104
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/selectproof.py, plugin/lib/sampo/cli.py, plugin/tests/test_select_backtest.py]
depends_on: [T-5100, T-5101, T-5102, T-4288]
source: user
created: 2026-11-19T06:10:26Z
updated: 2026-11-26T01:51:11Z
parent: T-4309
big_key: b4
big_sig: 38c14fb1
harness_plan: big
batched_in: T-6775
---
# The narrowed selection is replayed over a month of red merges
## Raw request
> Child b4 of T-4309 (Tests cost what changed): The narrowed selection is replayed over a month of red merges
## Interpretation
T-4309's Design, the interfaces this child touches:
- note: existing (in flight, lanes): T-4288 tests stop stating the package for the covered note, the sampo.stamp audit event, sampo check --affected --why and the newest-record rule (cli.py, map.py, recall.py, helpers.py, runcover.py); T-5046 a refused ship full run names failing tests from its record (release._red_tests, built); T-5047 the train base probe and lane probe name failing tests from their record (train._first_failures, being built); T-4862 a lane check retry keeps the first try log; T-4986 a train bisection finds every culprit in one round (built, not merged: it reworks train._blame and the bisection in train._run, which c4 also edits).
- note: review 2026-11-19: second-run sites the first draft missed: cli._close_affected (sampo task finish runs the linked tests again for a flake and its refusal names the second run failures, with no run id) and the cmd_sentinel stored-check rerun (it keeps the second run output); c6 takes both and c5 scans cli.py too.
- interface: a site that may run tests again stamps its first run with core.new_run_id(cmd) and passes run_id to core.run_command; test_first_failure_sites (c5) holds every call of lanes.pm_rerun_cmd, release._rerun_red and each flake rerun of the same command in release.py, lanes.py, train.py and cli.py to that
- interface: a run-cache key plugin/lib/sampo/cli.py::_build_parser@VERB names one verb registration; a class records it when its process registered that verb for real (a sampo.parser audit event from cli add), and the whole function when it built every verb (b1); map.py names the segment a changed line falls in by the same rule (b5)
- note: external tasks each child waits on (no field for them in a block, so said here and in its first step): c1 on T-5046 and T-5047; c3 on T-5046; c4 on T-5047 and T-4986; a1, b1, b2, b3 and b5 on T-4288 (it edits run.py, runcover.py, cli.py, map.py, recall.py and helpers.py).
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo check --affected --backtest DAYS replays the selection on each red post-merge verify and each lane a train left out for red tests in the window, prints one line per missed class with its merge, and exits 1 on any miss; a fixture whose selection misses a red class fails — verify with `python3 plugin/tests/run.py test_select_backtest`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] plugin/lib/sampo/selectproof.py reads the postmerge records (red, reverted, with their red classes) and the land_train left-out reasons in the window; for each merge it adds a scratch worktree at the merge (c.scratch_tree, as pm_verify does) and calls cli.affected there since its first parent, running no test; the run-cache records are today, said once as the replay limit  <- CURRENT
2. [ ] the flag on sampo check and one summary line: red merges, classes, missed
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:10:26Z created
- 2026-11-19T06:18:05Z set depends_on=['T-5100', 'T-5101', 'T-5102', 'T-4288']
- 2026-11-26T01:51:11Z batched into T-6775
## Follow-ups captured
