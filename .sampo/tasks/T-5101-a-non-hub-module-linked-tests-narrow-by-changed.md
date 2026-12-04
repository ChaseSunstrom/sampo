---
id: T-5101
type: PERFORMANCE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/map.py, plugin/tests/test_affected_narrow_links.py]
depends_on: [T-5100, T-4288]
source: user
created: 2026-11-19T06:10:26Z
updated: 2026-11-27T12:10:58Z
parent: T-4309
big_key: b2
big_sig: 74f61381
harness_plan: big
review_freed: 2026-11-22T17:00:28Z
batched_in: T-6774
---
# A non-hub module linked tests narrow by changed function too
## Raw request
> Child b2 of T-4309 (Tests cost what changed): A non-hub module linked tests narrow by changed function too
## Interpretation
T-4309's Design, the interfaces this child touches:
- note: existing (in flight, lanes): T-4288 tests stop stating the package for the covered note, the sampo.stamp audit event, sampo check --affected --why and the newest-record rule (cli.py, map.py, recall.py, helpers.py, runcover.py); T-5046 a refused ship full run names failing tests from its record (release._red_tests, built); T-5047 the train base probe and lane probe name failing tests from their record (train._first_failures, being built); T-4862 a lane check retry keeps the first try log; T-4986 a train bisection finds every culprit in one round (built, not merged: it reworks train._blame and the bisection in train._run, which c4 also edits).
- note: review 2026-11-19: second-run sites the first draft missed: cli._close_affected (sampo task finish runs the linked tests again for a flake and its refusal names the second run failures, with no run id) and the cmd_sentinel stored-check rerun (it keeps the second run output); c6 takes both and c5 scans cli.py too.
- interface: a site that may run tests again stamps its first run with core.new_run_id(cmd) and passes run_id to core.run_command; test_first_failure_sites (c5) holds every call of lanes.pm_rerun_cmd, release._rerun_red and each flake rerun of the same command in release.py, lanes.py, train.py and cli.py to that
- interface: a run-cache key plugin/lib/sampo/cli.py::_build_parser@VERB names one verb registration; a class records it when its process registered that verb for real (a sampo.parser audit event from cli add), and the whole function when it built every verb (b1); map.py names the segment a changed line falls in by the same rule (b5)
- note: external tasks each child waits on (no field for them in a block, so said here and in its first step): c1 on T-5046 and T-5047; c3 on T-5046; c4 on T-5047 and T-4986; a1, b1, b2, b3 and b5 on T-4288 (it edits run.py, runcover.py, cli.py, map.py, recall.py and helpers.py).
## Assumptions (confidence)
## Acceptance criteria
- [ ] a one-function edit to a .py file that is no hub keeps only the linked tests whose run-cache records ran a changed function or read the file whole, plus a test named after the file or marking it, a linked test with no function-keyed record, and every test the other sources add — verify with `python3 plugin/tests/run.py test_affected_narrow_links`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] in cli.affected, narrow the map links of every changed .py file that has function-keyed records the way _hub_tests narrows a hub, reading which linked tests hold function-keyed records from a map.py reader beside ran_tests; a change that cannot be mapped keeps every link  <- CURRENT
2. [ ] sampo check --affected --why (T-4288) says per file how many links the narrowing dropped
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:10:26Z created
- 2026-11-19T06:18:04Z set depends_on=['T-5100', 'T-4288']
- 2026-11-19T13:02:39Z blocked: can't brief now: the load gate refuses new lanes (load ~40 on 16 CPUs while train 7's land closes tasks and conflict lanes rerun tests) and 100 lanes wait to land; brief with T-5093 once trains land the backlog and the load is under 24
- 2026-11-22T17:00:54Z unblocked: blocked review: capacity is never a block (the reason read as capacity only, 98%)
- 2026-11-26T01:51:10Z batched into T-6774
## Follow-ups captured
- [ ] PERFORMANCE: PERF: measure the cost of the panel subparser built on every fm call in cli.py (about ten add_argument calls) and record the NUMBERS line (f-bbabee07 discovered)
