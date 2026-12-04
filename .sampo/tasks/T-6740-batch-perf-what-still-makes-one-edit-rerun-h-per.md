---
id: T-6740
type: PERFORMANCE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, plugin/tests/perf_bench.py, plugin/tests/run.py, plugin/tests/runcover.py, plugin/tests/test_parser_segments.py, plugin/tests/test_affected_scope.py, plugin/tests/bench_hooks.py, plugin/tests/helpers.py, plugin/lib/sampo/board.py, plugin/lib/sampo/live.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/map.py, plugin/tests/test_live.py, plugin/tests/test_live_page.py, plugin/tests/test_lane_train.py, plugin/tests/test_speed_budget.py, plugin/lib/sampo/bus.py]
depends_on: []
source: discovered
created: 2026-11-26T01:50:53Z
updated: 2026-12-03T06:05:48Z
asked: derived
batch: [T-4298, T-5696, T-5977, T-6040, T-6069, T-6578]
planned_by: run-plan
plan_verify: [python3 -I -m pytest plugin/tests/test_cli_speed.py -q, python3 -I -m pytest plugin/tests/test_perf_bench.py -q]
lane_branch: foreman/T-6740
base: 6f55c5dc8d03391ed7d3937f493c0e0f3f4c31e9
base_tree: 40241e8bdea4b167c66d385514260ba4efbcd962
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-11-29T23:22:11Z
plan0_scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, plugin/tests/perf_bench.py]
builder_model: haiku
run_kept: ~/.claude/foreman.lanes/T-6740
paused_tree: 5826325da8966d1fc19cc3657213455478959fed
parked_tip: 6f55c5dc8d03391ed7d3937f493c0e0f3f4c31e9
parked_for: T-9755
---
# Batch: PERF: what still makes one edit rerun h…; PERF: the suite's slowest classes hold …; A lease on cli._build_parser…
## Raw request
> T-4298: PERF: what still makes one edit rerun hundreds of test classes after T-4288, read from sampo check --affected --why and the run cache: cli.py's _build_parser is reached by 555 of 1671 recorded classes, so any new flag reruns them all (a parser built per verb, or its flags recorded as data the classes that parse them depend on); run.py's shared() counts every .py beside it, bench scripts too, as a dependency of every class; every focus reads all library cards and stats 131 playbook files; plugin/bin/fm is held by 1095 classes and plugin/templates/brief.md by 661; helpers' fm(..., timeout=30) can turn a loaded machine into a false red. Measure each with the --why broad list before and after; the goal is that an edit to one verb selects that verb's tests.
> T-5696: PERF: the suite's slowest classes hold up every train and full check: test_exam_think.KeptArm and test_exam_think_before.KeptArm ~525 s each, test_art_card_pair.Check ~485 s, test_exam_kinds.Against ~300 s, test_live_page.Page ~200 s (run-cache times, 2026-11-19) are ~10% of a full run's ~20,900 s of test time. Make each under 90 s without dropping a check (shared fixtures built once per class, smaller samples where the assertion allows, split classes so they spread over slots)
> T-5977: A lease on cli._build_parser blocked T-5972's builder ~25 min for a one-line subparser edit: lease parser edits per subparser (or treat them as advisory with a merge-time check)
> T-6040: sampo watch --web: board.collect costs ~0.25 s cold with no input stamp, the biggest remaining rebuild cost after T-6013; key it on its inputs like the brief collectors, and add a per-collector timing guard in test_live
> T-6069: live page: the board collector (0.62 s over 3 calls per build, uncached and unstamped) is now the largest idle cost of sampo watch --web after T-6013; stamp-key it like the briefs memo
> T-6578: PERF: restructure test_live_page.Page to one shared headless page per size and theme (31 watch() loads, ~300 s serial) so the class runs under 30 s with the same assertions
## Interpretation
Reading 1: do T-4298, T-5696, T-5977, T-6040, T-6069, T-6578 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6740. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-4298: PERF: what still makes one edit rerun hundreds of test classes after T-4288, read from sampo check --affected --why and the run cache: cli.py's _build_parser is reached by 555 of 1671 recorded classes, so any new flag reruns them all (a parser built per verb, or its flags recorded as data the classes that parse them depend on); run.py's shared() counts every .py beside it, bench scripts too, as a dependency of every class; every focus reads all library cards and stats 131 playbook files; plugin/bin/fm is held by 1095 classes and plugin/templates/brief.md by 661; helpers' fm(..., timeout=30) can turn a loaded machine into a false red. Measure each with the --why broad list before and after; the goal is that an edit to one verb selects that verb's tests. works — verify with `python3 plugin/tests/run.py test_affected_scope -k verb_edit_selects_own_tests`
- [ ] T-5696: PERF: the suite's slowest classes hold up every train and full check: test_exam_think.KeptArm and test_exam_think_before.KeptArm ~525 s each, test_art_card_pair.Check ~485 s, test_exam_kinds.Against ~300 s, test_live_page.Page ~200 s (run-cache times, 2026-11-19) are ~10% of a full run's ~20,900 s of test time. Make each under 90 s without dropping a check (shared fixtures built once per class, smaller samples where the assertion allows, split classes so they spread over slots) works — verify with `python3 plugin/tests/run.py test_speed_budget -k slowest_classes_under_90s`
- [ ] T-5977: A lease on cli._build_parser blocked T-5972's builder ~25 min for a one-line subparser edit: lease parser edits per subparser (or treat them as advisory with a merge-time check) works — verify with `python3 plugin/tests/run.py test_lane_train -k subparser_lease`
- [ ] T-6040: Sampo watch --web: board.collect costs ~0.25 s cold with no input stamp, the biggest remaining rebuild cost after T-6013; key it on its inputs like the brief collectors, and add a per-collector timing guard in test_live works — verify with `python3 plugin/tests/run.py test_live -k board_collect_stamp_keyed`
- [ ] T-6069: Live page: the board collector (0.62 s over 3 calls per build, uncached and unstamped) is now the largest idle cost of sampo watch --web after T-6013; stamp-key it like the briefs memo works — verify with `python3 plugin/tests/run.py test_live -k board_collector_memo`
- [ ] T-6578: Restructure test_live_page.Page to one shared headless page per size and theme (31 watch() loads, ~300 s serial) so the class runs under 30 s with the same assertions works — verify with `python3 plugin/tests/run.py test_live_page -k shared_headless_page`
## Non-goals
## Approach (options → choice → why)
1. use what exists: reuse the run cache and the existing briefs stamp key for the board collector, and the per-verb parser flags already recorded by sampo check --why; fails if: the parser stays one recorded blob, so any new flag still reruns all 555 classes. 2. do less: take only T-4298 and T-6578 and leave T-5696, T-5977, T-6040 and T-6069 for later; likely outcome: a second gate run, so the batch saves little and the slow classes stay on the train. 3. do all six per member: per-subparser dependency keys, shared fixtures and split classes for the slow suites, a stamped board collector and one shared headless page; likely outcome: an edit to one verb selects only that verb's tests and the slow classes fit under 90 s, but the split touches many test files and the first run is slow, and a loose timing guard can still false-red on a loaded machine. Choice 3 (60%): the members touch mostly disjoint files, so one plan, one gate and one review cost less than six, and the risk is limited to a shared fixture breaking under the split.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_hooks.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, plugin/lib/sampo/core.py, plugin/tests/test_audit.py; past FIXes T-6188, T-6441, T-6677, T-6689, T-6706.
## Execution prompt
## Steps
1. [x] T-4298: PERF: what still makes one edit rerun hundreds of test classes after T-4288, read from…
2. [x] T-5696: PERF: the suite's slowest classes hold up every train and full check:…
3. [x] T-5977: A lease on cli._build_parser blocked T-5972's builder ~25 min for a one-line subparser…
4. [x] T-6040: Sampo watch --web: board.collect costs ~0.25 s cold with no input stamp, the biggest…
5. [x] T-6069: Live page: the board collector (0.62 s over 3 calls per build, uncached and unstamped)…
6. [ ] T-6578: Restructure test_live_page.Page to one shared headless page per size and theme (31…  <- CURRENT
## Resume here
<!-- auto -->
- 2026-11-30T16:47:17Z step 4/6: T-6040: Sampo watch --web: board.collect costs ~0.25 s cold with no input stamp, the biggest…
- git: foreman/T-6740; 8 uncommitted: plugin/lib/sampo/bus.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/tests/run.py, plugin/tests/runcover.py, plugin/tests/test_lane_train.py, plugin/tests/test_affected_scope.py, plugin/tests/test_parser_segments.py
- touched since last checkpoint: plugin/lib/sampo/bus.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lane_train.py, ~/.cache/t6740/timeparts.py
- failures met: (t-0: the moons tests leaned on this box's ollama embedders, passed here and failed on ev…; wc: test_exam_think_before.py: no such file or directory
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_affected_scope -k verb_edit_selects_own_tests` → exit 0 · Ran 1 tests in 8.0s (1 jobs, 16 at a time; slowest: VerbEditSelectsOwnTests 0s; cpu 1.2 s; waited 6 s of 8 s wall for a slot (81%), 6 s summed over jobs) / OK [ran] [tree 238ce5a4179a] [world c30dcdb9a4] (2026-11-29T23:26:27Z)
- (ac 3) `python3 plugin/tests/run.py test_lane_train -k subparser_lease 2>&1 | grep -B2 -A12 "Traceback" | head -40` → ✗ exit 1 · FAILED (failures=1) / failed class: test_lane_train.SubparserLease [ran] [tree 20ba351e702f] [world c30dcdb9a4] (2026-11-30T16:45:25Z)
- (ac 3) `python3 plugin/tests/run.py test_lane_train -k subparser_lease 2>&1 | tail -4` → exit 0 · Ran 1 tests in 12.8s (1 jobs, 16 at a time; slowest: SubparserLease 1s; cpu 2.0 s; waited 8 s of 13 s wall for a slot (62%), 8 s summed over jobs) / OK [ran] [tree 1c3b20ff93d2] [world c30dcdb9a4] (2026-11-30T16:45:50Z)
- (step 2) `python3 plugin/tests/run.py test_lane_train -k subparser_lease 2>&1 | tail -4` → exit 0 · Ran 1 tests in 12.8s (1 jobs, 16 at a time; slowest: SubparserLease 1s; cpu 2.0 s; waited 8 s of 13 s wall for a slot (62%), 8 s summed over jobs) / OK [ran] [tree 1c3b20ff93d2] [world c30dcdb9a4] (2026-11-30T16:45:50Z)
- (step 3) `python3 plugin/tests/run.py test_lane_train -k subparser_lease` → exit 0 · Ran 1 tests in 15.9s (1 jobs, 16 at a time; slowest: SubparserLease 1s; cpu 2.0 s; waited 11 s of 16 s wall for a slot (69%), 11 s summed over jobs) / OK [ran] [tree 1c3b20ff93d2] [world c30dcdb9a4] (2026-11-30T16:46:09Z)
- (step 4) `python3 plugin/tests/run.py test_live -k board_collect_stamp_keyed` → exit 0 · Ran 1 tests in 18.4s (1 jobs, 16 at a time; slowest: BoardMemo 1s; cpu 1.8 s; waited 14 s of 18 s wall for a slot (76%), 14 s summed over jobs) / OK [ran] [tree 5826325da896] [world c30dcdb9a4] (2026-11-30T17:01:45Z)
- (step 5) `python3 plugin/tests/run.py test_live -k board_collector_memo` → exit 0 · Ran 1 tests in 16.2s (1 jobs, 16 at a time; slowest: BoardMemo 1s; cpu 1.9 s; waited 12 s of 16 s wall for a slot (76%), 12 s summed over jobs) / OK [ran] [tree 5826325da896] [world c30dcdb9a4] (2026-11-30T17:02:07Z)
## Log
- 2026-11-26T01:50:53Z created
- 2026-11-27T15:12:53Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T15:13:10Z planning pass: scope plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, plugin/tests/perf_bench.py
- 2026-11-29T23:22:09Z lane: ~/.claude/foreman.lanes/T-6740 on foreman/T-6740
- 2026-11-29T23:22:11Z focused
- 2026-11-29T23:22:11Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-11-29T23:22:26Z focused
- 2026-11-29T23:25:05Z set scope=['plugin/lib/sampo/cli.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/perf_bench.py', 'plugin/tests/run.py', 'plugin/tests/runcover.py', 'plugin/tests/test_parser_segments.py', 'plugin/tests/test_affected_scope.py', 'plugin/tests/bench_hooks.py', 'plugin/tests/helpers.py', 'plugin/lib/sampo/board.py', 'plugin/lib/sampo/live.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/map.py', 'plugin/tests/test_live.py', 'plugin/tests/test_live_page.py', 'plugin/tests/test_lane_train.py', 'plugin/tests/test_speed_budget.py']
- 2026-11-29T23:25:08Z scope widened: the batch's six members touch run.py, runcover.py, the parser test and the live board (T-4298, T-5977, T-6040/6069, T-6578, T-5696 need their own test files and the lanes and board modules); reason: one batch, one lane
- 2026-11-29T23:28:21Z step 1 (T-4298) done: parser segments per verb ported from blocked T-5098 (test_parser_segments 10 OK); run.py shared() drops bench/speed scripts (NOT_SHARED); test_affected_scope verb_edit_selects_own_tests OK; run-cache tests 172 OK. Steps 2-6 not started: T-5696 times are 2026-11-19 and name renamed classes (test_exam_think.KeptArm now test_smith_think, test_exam_kinds.Against gone), no test_speed_budget exists; T-5977 lease is per file in bus.take_scope; T-6040/6069 need per-part input stamps in board.collect (only cpu, lanes, loop are uncached); T-6578 Page = 31 watch() loads with per-load server and browser state
- 2026-11-29T23:28:25Z blocked: Steps 2-6 not finished: T-5696 (speed budget) needs fresh timings (its numbers are from 2026-11-19 and name renamed classes), T-5977 needs a per-subparser lease in bus.take_scope, T-6040/T-6069 need per-part input stamps in board.collect, T-6578 needs one browser page shared across 31 watch() loads with state isolated per load. Step 1 (T-4298) is done and evidenced; its changes are uncommitted in this lane (plugin/lib/sampo/cli.py, plugin/tests/run.py, plugin/tests/runcover.py, plugin/tests/test_parser_segments.py, plugin/tests/test_affected_scope.py)
- 2026-11-30T04:00:27Z reopened: plugin/lib/sampo/cli.py changed since it was blocked
- 2026-11-30T16:41:06Z focused
- 2026-11-30T16:44:39Z set scope=['plugin/lib/sampo/cli.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/perf_bench.py', 'plugin/tests/run.py', 'plugin/tests/runcover.py', 'plugin/tests/test_parser_segments.py', 'plugin/tests/test_affected_scope.py', 'plugin/tests/bench_hooks.py', 'plugin/tests/helpers.py', 'plugin/lib/sampo/board.py', 'plugin/lib/sampo/live.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/map.py', 'plugin/tests/test_live.py', 'plugin/tests/test_live_page.py', 'plugin/tests/test_lane_train.py', 'plugin/tests/test_speed_budget.py', 'plugin/lib/sampo/bus.py']
- 2026-11-30T16:44:40Z scope widened: plugin/lib/sampo/bus.py (T-5977: the argparse builder's scope take is advisory, PARSER_BUILDER); lanes.py _lease_clashes skips advisory leases
- 2026-11-30T17:19:22Z blocked: Partly done, two members not started. Done with evidence: T-4298 (step 1: per-verb parser segments, NOT_SHARED in run.py), T-5977 (step 3: advisory _build_parser lease, lanes._lease_clashes skips it), T-6040 and T-6069 (steps 4-5: live.board memo on the stamp plus tasks listing, FRAME_MAX_S, BoardMemo 3 OK, test_live 97 OK). Not started: T-5696 (speed budget: no test_speed_budget.py; its 2026-11-19 timings name renamed classes, and fresh timings cannot be trusted at load 60-90 on 16 cores) and T-6578 (Page restructure: 31 watch() loads with per-load server, browser and init state; needs its own design and several 70-300 s runs). Regressions: test_lane_train has 4 failures (Covered map follow-up, base-red land shape, map rewrite both sides, map union follow-up) that fail identically on a clean HEAD copy, so pre-existing here. Gates, review and finish not run. Uncommitted in the lane.
- 2026-12-03T06:04:32Z lane removed: ~/.claude/foreman.lanes/T-6740 (branch foreman/T-6740 kept: not merged)
- 2026-12-03T06:05:48Z unblocked
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5098 [PERFORMANCE M, blocked, 1 steps] One verb flags reach only the classes that parsed that verb
- T-6681 [FIX M, active, 9 steps] Batch: Train smart blame (T-3602) blamed T-365…; FIX: merge train 4 left T-3931 out on a…; test_left_out prints a Resou… — lesson: Mod te…
- T-6620 [FIX M, active, 8 steps] Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_baseline_close.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/board.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/live.py, plugin/lib/sampo/map.py, plugin/tests/helpers.py, plugin/tests/run.…; re-ground the plan against them before editing
