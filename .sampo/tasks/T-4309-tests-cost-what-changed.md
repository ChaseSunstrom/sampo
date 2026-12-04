---
id: T-4309
type: FEATURE
tier: HUGE
status: planned
priority: normal
scope: []
depends_on: [T-4307, T-5092, T-5093, T-5094, T-5095, T-5096, T-5097, T-5098, T-5099, T-5100, T-5101, T-5102, T-5103, T-5104]
source: user
created: 2026-11-11T16:55:57Z
updated: 2026-11-26T01:50:47Z
parent: T-4232
batched_in: T-6729
---
# Tests cost what changed
## Raw request
> Milestone m3 of T-4232 (PROGRAMME 1 Fast path: a change takes effect in minutes, at a tenth of the CPU): Tests cost what changed. Outcome: results are cached by content hash across lanes, trains and ship; a change to one function of a hub file selects the tests that reach it; a failure's name and traceback are read from the first run everywhere a second run exists today
## Interpretation
results are cached by content hash across lanes, trains and ship; a change to one function of a hub file selects the tests that reach it; a failure's name and traceback are read from the first run everywhere a second run exists today
This milestone is part of T-4232's Design: its own full plan (Design, Breakdown, Integration) is written when it starts: sampo big plan T-4309.
## Assumptions (confidence)
## Acceptance criteria
- [ ] results are cached by content hash across lanes, trains and ship; a change to one function of a hub file selects the tests that reach it; a failure's name and traceback are read from the first run everywhere a second run exists today
- [ ] every place that runs tests a second time (the ship affected and full runs, the train base probe, lane probes and merged-tree gate, the post-merge verify) names each failing test with its first exception line from the first run record, and none reruns to learn them — verify with `python3 plugin/tests/run.py test_first_failure_sites`
- [ ] a class cache entry holds across lanes, trains and the ship until something its own process ran changes: an edit to the runner scheduling, cache or report code, or to a bench script beside it, keeps every entry — verify with `python3 plugin/tests/run.py test_run_shared_reads`
- [ ] one tree runs the uncached full suite once: the ship clean full pass is kept by tree and the post-merge verify of that tree takes it, as the ship already takes the verify one — verify with `python3 plugin/tests/run.py test_full_pass_shared`
- [ ] an edit to one function of a hub file, or to one verb flags, selects only the test modules whose records ran it, and a non-hub module linked tests narrow the same way — verify with `python3 plugin/tests/run.py test_parser_segments test_affected_narrow_links`
- [ ] the narrowed selection replayed over the last 30 days of red merges names every class that went red, and says each miss in one line — verify with `python3 plugin/tests/run.py test_select_backtest`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the full plan: sampo big plan T-4309, then sampo big check T-4309  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-11T16:55:57Z created
- 2026-11-18T21:02:59Z slice: T-5049 ship refusal names failure from first run record
- 2026-11-18T21:03:01Z slice: T-5047 train probe names failure from first run record
- 2026-11-19T04:38:35Z two slices with one title were carved 25 s apart (T-5046, T-5049) and both were built; T-5049 dropped as the duplicate. The slicer should refuse a slice whose title matches an open sibling's
- 2026-11-19T05:05:32Z big plan: skeleton written (Design, Breakdown, Integration)
- 2026-11-19T06:10:26Z big expand: c1=T-5092, a1=T-5093, b3=T-5094, c2=T-5095, c3=T-5096, c4=T-5097, b1=T-5098, a2=T-5099, b5=T-5100, b2=T-5101, c6=T-5102, c5=T-5103, b4=T-5104
- 2026-11-19T06:22:17Z expanded by the milestone planner workflow: c1=T-5092 a1=T-5093 b3=T-5094 c2=T-5095 c3=T-5096 c4=T-5097 b1=T-5098 a2=T-5099 b5=T-5100 b2=T-5101 c6=T-5102 c5=T-5103 b4=T-5104; cross-milestone file clashes ordered T-4336 first (owns the measure registry), then by milestone number
- 2026-11-26T01:50:47Z batched into T-6729
## Follow-ups captured
## Design
note: Done = a test class result is cached by the digest of what its own process read, one cache shared by lane checks, train gates, the ship and the post-merge verify; one tree runs the uncached full suite once; an edit to one function of a hub file, or to one verb flags, selects only the tests whose records ran it; and every place that runs tests a second time names the failing tests and their first exception line from the first run record.
note: existing (done): T-3502, T-3593 and T-3603 the class cache keyed by what each class read, at function level (plugin/tests/run.py values, digest, units); T-3638 the post-merge verify takes cache hits with an uncached run on a cadence (lanes._pm_uncached_due); T-4266 with T-4267 joins, T-4268 the run record and shared times (core.run_record, run.py --last) and T-4269 known red first.
note: existing (done): T-3306 hub files select by changed symbol (cli._hub_tests, map.changed_symbols); T-3603 the run-cache source of the affected set (map.ran_tests); T-3468 and T-3666 the ship takes the gates pass and the verify uncached full pass on its tree (release._gated_pass, release._verified, lanes.pm_full_pass); T-4268 and T-4286 sampo check and lane accept name failures from the record (cli._cmd_check run_ids, train lane check near train.py 3461).
note: existing (in flight, lanes): T-4288 tests stop stating the package for the covered note, the sampo.stamp audit event, sampo check --affected --why and the newest-record rule (cli.py, map.py, recall.py, helpers.py, runcover.py); T-5046 a refused ship full run names failing tests from its record (release._red_tests, built); T-5047 the train base probe and lane probe name failing tests from their record (train._first_failures, being built); T-4862 a lane check retry keeps the first try log; T-4986 a train bisection finds every culprit in one round (built, not merged: it reworks train._blame and the bisection in train._run, which c4 also edits).
note: review 2026-11-19: second-run sites the first draft missed: cli._close_affected (sampo task finish runs the linked tests again for a flake and its refusal names the second run failures, with no run id) and the cmd_sentinel stored-check rerun (it keeps the second run output); c6 takes both and c5 scans cli.py too.
note: review 2026-11-19: a focus stats every playbook file through recall._books (recall.py, the kept playbook index for recall), not through playbooks.py; b3 owns recall.py.
interface: core.first_failures(root, cmd, run_id, output) returns a list of (class, test, first exception line), redacted and bounded: the run record stamped run_id first, else the FAIL and ERROR blocks of the output; the one reader every second-run site uses (c1)
interface: a site that may run tests again stamps its first run with core.new_run_id(cmd) and passes run_id to core.run_command; test_first_failure_sites (c5) holds every call of lanes.pm_rerun_cmd, release._rerun_red and each flake rerun of the same command in release.py, lanes.py, train.py and cli.py to that
interface: lanes.pm_full_pass(p, main, sha, cmd) records an uncached full pass by tree for the verify and the ship alike; lanes.pm_full_passes(p) is its one reader (a2); once T-4308 gives a row its checks field, the ship row names the checks that ship ran
interface: a run-cache key plugin/lib/sampo/cli.py::_build_parser@VERB names one verb registration; a class records it when its process registered that verb for real (a sampo.parser audit event from cli add), and the whole function when it built every verb (b1); map.py names the segment a changed line falls in by the same rule (b5)
decision: a class cache hit stands for a pass only on the same digest of what that class read; nothing proved by an uncached full run today is proved by a cache hit instead: the ship own full run stays uncached, and origin only ever receives a tree an uncached full run passed (the ship, or the verify, on that tree)
decision: run.py own code is an input of a class only where it runs in the class process (the job bootstrap, child_env and what they call); scheduling, slots, joins and reports are not; bench scripts beside it count only for the classes that import them; the recorder (runcover.py, run from the venv copy, so it records none of its own functions) and the run.py code that reads a record into paths or judges a pass stay in every digest, so a fix to what is recorded reruns what it recorded (a1)
decision: a narrower selection never stands alone: the train gate on the merged tree and the post-merge full verify stay its backstop, and the backtest (b4) replays the selection over the last 30 days of red merges before the narrowing is relied on
decision: a failure is named from the first run record, never from a second run output; a second run stays only where it decides something (a flake, a base own red), and its verdict is said beside the first run names
note: captured items the children absorb (adopt or fold, never copy): T-4298 into a1, b1, b5 and b3; T-4534 and T-3939 into b2; T-4463 and T-3983 are eased by b1, b5 and b2. Output-shape items of sampo check (T-3313, T-3774, T-4203, T-4253, T-4954) stay separate.
note: risk: T-4308 (Live at once) plans the verify behind and its revert in plugin/lib/sampo/lanes.py and a checks field on pm_full_pass rows (its c5); c2 and a2 touch only the verify naming and its pass lookup there. T-4312 may plan the parser built per verb for CPU; b1 changes only what the recorder keys, not how the parser is built.
note: external tasks each child waits on (no field for them in a block, so said here and in its first step): c1 on T-5046 and T-5047; c3 on T-5046; c4 on T-5047 and T-4986; a1, b1, b2, b3 and b5 on T-4288 (it edits run.py, runcover.py, cli.py, map.py, recall.py and helpers.py).
## Breakdown
[c1] One reader for a run first failures
type: FEATURE
tier: M
files: plugin/lib/sampo/core.py, plugin/lib/sampo/release.py, plugin/lib/sampo/train.py, plugin/tests/test_first_failures.py
covers: 2
criterion: core.first_failures reads failing tests and first exception lines from the record stamped with the run id, falls back to the output FAIL and ERROR blocks, and the ship refusal and the train probe notes read through it :: python3 plugin/tests/run.py test_first_failures
step: once T-5046 and T-5047 have landed, add core.first_failures(root, cmd, run_id, output) beside core.run_record from release._red_tests and train._first_failures, and make both call it
step: test a record, a cut output with no record, a subTest failing twice under one test, and a record that cannot be read

[c2] The post-merge verify names failing tests from its first run record
type: FEATURE
tier: M
files: plugin/lib/sampo/lanes.py, plugin/tests/test_pm_first_failure.py
after: c1
covers: 2
criterion: a red verify first run is stamped with a run id, and its red, flaky, inherited and reverted log lines and its postmerge record name each failing test with its first exception line from that run record, with no further run :: python3 plugin/tests/run.py test_pm_first_failure
step: stamp the verify full run (lanes pm_verify) and the HEAD run (_pm_green_at) with core.new_run_id, and keep core.first_failures in the postmerge record
step: say those names in the task log lines and the postmerge_red reason; the run alone still decides a flake

[c3] The ship affected stage names failing tests from its first run record
type: FEATURE
tier: S
files: plugin/lib/sampo/release.py, plugin/tests/test_ship_affected_names.py
after: c1
covers: 2
criterion: a ship stopped by its affected stage names up to three failing tests with their exception lines from the stage own record, as the full run refusal does :: python3 plugin/tests/run.py test_ship_affected_names
step: stamp release._affected_first run and its one slot-cut retry with a run id, and build its refusal from core.first_failures

[c4] The train merged-tree gate names failing tests from its first run record
type: FEATURE
tier: M
files: plugin/lib/sampo/train.py, plugin/tests/test_train_gate_first_failure.py
after: c1
covers: 2
criterion: a red gate row on the merged tree carries firsts from its own record, and the left-out, bisection and flaky notes name each failing test with its first exception line without a run to learn them :: python3 plugin/tests/run.py test_train_gate_first_failure
step: once T-4986 has landed (it reworks train._blame and the bisection round in train._run), stamp the gate runs in land_train run1 (the merged tree, the confirm, the bisection probes) and fill each row firsts from core.first_failures, as T-5047 does for the base probe
step: _blame and _why_red read the row firsts before the output text

[c6] The close linked tests name failing tests from their first run record
type: FEATURE
tier: S
files: plugin/lib/sampo/cli.py, plugin/tests/test_close_first_failure.py
after: c1, b2
covers: 2
criterion: a task finish whose linked tests fail on the first run and again on the flake rerun names each failing test with its first exception line from the first run record in its refusal and its close_affected event; a red first run that passes on the rerun is said flaky with the first run names; a sentinel stored check red twice keeps its first run names :: python3 plugin/tests/run.py test_close_first_failure
step: stamp the first run in cli._close_affected and in the cmd_sentinel stored-check loop with core.new_run_id, pass run_id to core.run_command, and on a red first run read core.first_failures; the second run still decides a flake
step: test a red then red close, a red then green close, a stored check red twice, and a first run that left no record (the output blocks)

[c5] Every second-run site reads the first run record
type: FEATURE
tier: S
files: plugin/tests/test_first_failure_sites.py
after: c2, c3, c4, c6
covers: 2
criterion: a scan of release.py, lanes.py, train.py and cli.py fails when a function that runs a test command a second time (lanes.pm_rerun_cmd, release._rerun_red, a flake rerun of the same command) does not stamp its first run with a run id and read the record (core.first_failures or core.run_record) :: python3 plugin/tests/run.py test_first_failure_sites
step: walk the four modules ASTs, list each rerun site with its first run, and fail naming the file, function and line of one that reads no record; a site whose command can never be tests/run.py is exempt by name with its reason
step: a fixture module with one unstamped rerun makes the scan fail

[a1] The runner own files count for a class only where its process runs them
type: PERFORMANCE
tier: M
files: plugin/tests/run.py, plugin/tests/test_run_shared_reads.py
covers: 3
criterion: an edit to run.py scheduling, slot, join or report code, or to bench_hooks.py, bench_playbooks.py, perf_bench.py or speed_promises.py, keeps every class cache digest; an edit to the job bootstrap, child_env or a helpers.py function a class ran changes that class digest; an edit to runcover.py or to the run.py code that reads a record into paths or judges a class pass changes every digest :: python3 plugin/tests/run.py test_run_shared_reads
step: once T-4288 has landed, replace run.py shared() (every .py beside it, whole) with the parts a class process runs: the BOOT text, child_env and what they call, by function as library code is; helpers.py and forkcli.py by the functions the class ran
step: keep runcover.py whole in every digest, with the run.py functions that read a record into paths and judge a pass: the recorder runs from the venv copy and records none of its own functions, so a fix to what is recorded or judged must rerun every class it recorded
step: a test that fails when a function the bootstrap or child_env calls is left out of the listed parts

[a2] One tree runs the uncached full suite once
type: PERFORMANCE
tier: M
files: plugin/lib/sampo/lanes.py, plugin/lib/sampo/release.py, plugin/tests/test_full_pass_shared.py
after: c2, c3
covers: 4
criterion: a ship clean uncached full run is kept by its tree through lanes.pm_full_pass; the post-merge verify of a merge whose tree has that pass in this environment records green from it with no suite run and counts it as its uncached run; a later ship of the same tree takes it too :: python3 plugin/tests/run.py test_full_pass_shared
step: release.ship records its own full pass (tree, cmd, env, and the checks it ran once T-4308 gives rows a checks field) with lanes.pm_full_pass after a clean run
step: pm_verify and _pm_green_at look up lanes.pm_full_passes for the tree first and say whose pass they took

[b1] One verb flags reach only the classes that parsed that verb
type: PERFORMANCE
tier: M
files: plugin/tests/runcover.py, plugin/tests/run.py, plugin/lib/sampo/cli.py, plugin/tests/test_parser_segments.py
after: a1
covers: 5
criterion: a class that ran one verb records cli.py::_build_parser@VERB, not the whole builder; a new flag on that verb changes only those classes digests; a class that built every verb, or a change before the first add, still reaches all of them :: python3 plugin/tests/run.py test_parser_segments
step: once T-4288 has landed, cli add() raises a sampo.parser audit event naming the verb it registers for real (not a skipped one); runcover records the segment key; run.py values() hashes a segment of _build_parser from its add statement to the next, the code before the first add counting for every verb

[b5] A changed line of the parser selects the tests of its verb
type: PERFORMANCE
tier: S
files: plugin/lib/sampo/map.py, plugin/tests/test_parser_segments.py
after: b1
covers: 5
criterion: map.ran_tests names the verb segment a changed line of _build_parser falls in, so a new flag on one verb selects only the test modules whose records hold that segment or the whole builder, and a change before the first add selects every class that ran the builder :: python3 plugin/tests/run.py test_parser_segments
step: the diff-to-function mapping in map.py (_ran_quals) splits _build_parser by the segment rule run.py values() uses (run.py imports no sampo module, so the rule is written twice), and a test holds both to the same segments on the real cli.py

[b2] A non-hub module linked tests narrow by changed function too
type: PERFORMANCE
tier: M
files: plugin/lib/sampo/cli.py, plugin/lib/sampo/map.py, plugin/tests/test_affected_narrow_links.py
after: b5
covers: 5
criterion: a one-function edit to a .py file that is no hub keeps only the linked tests whose run-cache records ran a changed function or read the file whole, plus a test named after the file or marking it, a linked test with no function-keyed record, and every test the other sources add :: python3 plugin/tests/run.py test_affected_narrow_links
step: in cli.affected, narrow the map links of every changed .py file that has function-keyed records the way _hub_tests narrows a hub, reading which linked tests hold function-keyed records from a map.py reader beside ran_tests; a change that cannot be mapped keeps every link
step: sampo check --affected --why (T-4288) says per file how many links the narrowing dropped

[b3] Focus playbook and card notes are no input of a class that does not test them
type: PERFORMANCE
tier: S
files: plugin/tests/helpers.py, plugin/lib/sampo/recall.py, plugin/lib/sampo/lib.py, plugin/tests/test_focus_reads.py
covers: 3, 5
criterion: under the test environment default switch, task new --focus and focus stat no playbook file (recall._books, the kept playbook index) and read no library card; the modules that test recall, playbooks and cards turn it back on and still see them :: python3 plugin/tests/run.py test_focus_reads
step: once T-4288 has landed, a switch read first in recall._books and in any card lookup the focus path calls, as FOREMAN_NO_COVERED is for the covered note, set in SampoTestCase.setUp beside it and restored with the other switches
step: measure the playbook files the recorded classes hold whole (sampo check --affected --why broad) before and after

[b4] The narrowed selection is replayed over a month of red merges
type: FEATURE
tier: M
files: plugin/lib/sampo/selectproof.py, plugin/lib/sampo/cli.py, plugin/tests/test_select_backtest.py
after: b2, b5, c6
covers: 6
criterion: sampo check --affected --backtest DAYS replays the selection on each red post-merge verify and each lane a train left out for red tests in the window, prints one line per missed class with its merge, and exits 1 on any miss; a fixture whose selection misses a red class fails :: python3 plugin/tests/run.py test_select_backtest
step: plugin/lib/sampo/selectproof.py reads the postmerge records (red, reverted, with their red classes) and the land_train left-out reasons in the window; for each merge it adds a scratch worktree at the merge (c.scratch_tree, as pm_verify does) and calls cli.affected there since its first parent, running no test; the run-cache records are today, said once as the replay limit
step: the flag on sampo check and one summary line: red merges, classes, missed
## Integration
criterion: every child module passes together on the merged tree :: python3 plugin/tests/run.py test_first_failures test_pm_first_failure test_ship_affected_names test_train_gate_first_failure test_close_first_failure test_first_failure_sites test_run_shared_reads test_full_pass_shared test_parser_segments test_affected_narrow_links test_focus_reads test_select_backtest
covers: 1
criterion: the class cache, joins, run record, affected selection and the first-failure slices the children build on still hold with them in :: python3 plugin/tests/run.py test_run_cache test_run_join test_run_record test_affected_symbols test_affected_hubs test_ship_refusal_names test_train_first_failure
covers: 1
## Children
c1 → T-5092  One reader for a run first failures  (block 750d55a5)
a1 → T-5093  The runner own files count for a class only where its proce…  (block e4d23d93)
b3 → T-5094  Focus playbook and card notes are no input of a class that …  (block 7c827a33)
c2 → T-5095  The post-merge verify names failing tests from its first ru…  (block 8b860e0f)
c3 → T-5096  The ship affected stage names failing tests from its first …  (block 3880e591)
c4 → T-5097  The train merged-tree gate names failing tests from its fir…  (block 6290f6f6)
b1 → T-5098  One verb flags reach only the classes that parsed that verb  (block a60a2434)
a2 → T-5099  One tree runs the uncached full suite once  (block 18367933)
b5 → T-5100  A changed line of the parser selects the tests of its verb  (block e17c497a)
b2 → T-5101  A non-hub module linked tests narrow by changed function too  (block 74f61381)
c6 → T-5102  The close linked tests name failing tests from their first …  (block 598d9b6b)
c5 → T-5103  Every second-run site reads the first run record  (block b7c8ec8f)
b4 → T-5104  The narrowed selection is replayed over a month of red merg…  (block 38c14fb1)
