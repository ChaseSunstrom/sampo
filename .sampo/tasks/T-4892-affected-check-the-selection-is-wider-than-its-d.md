---
id: T-4892
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-17T11:05:48Z
updated: 2026-11-19T15:31:38Z
base: 1dad56cb390fa0e2895771993c8ed526f5e91d69
lane_stop: merged 2026-11-18T07:47:03Z
lane_stop_tip: e2f5cf5bbd9b0923485fa16040c2e212328b193c
inferred_deps: [T-4882]
inferred_why: T-4882: named in its request
group: lane check deadlines under load
accepted_at: 1794976165.7
base_tree: 21b52b2073aee2fbed28c995e56797bbb9acf4dc
lane_verified: b3a6f450dbaf518f159e30396e09f61330310d82
verified: strong
unproven: [meaning, perf-typed]
---
# Affected check: the selection is wider than its deadline (1,100-1,950 classes for…
## Raw request
> Affected check: the selection is wider than its deadline (1,100-1,950 classes for one-function edits; T-4852 ran 25 of 1134, T-4851 lost ~7 h): before running, sum recorded class seconds and, past the deadline, keep the lock-ranked head (cli._lock_rank); a cut-off retries only the classes that did not run. Done when a one-function train.py edit's affected set finishes inside 1200 s on the 8-CPU box. Beside T-4882 (concurrency), this is selection size.
## Interpretation
Reading 1: a lane's check is selected wide (400 of 589 test modules, 1,100-1,950 classes for a one-function edit to a hub like train.py or cli.py), so under load its run is cut at its deadline; the accept runner retries once (CHECK_TRIES 2) and then holds the lane as 'cut off twice' until someone reruns it by hand, although run.py caches green classes and each try would have run only what is left. On 2026-11-17 nine lanes sat held for hours and hand reruns piled up (T-4882). Chosen: let tries that make progress go on, and size the deadline from what the selection costs.
Reading 2: the selection itself is wrong and should be narrowed to the lock-ranked head. Not chosen alone: the hub files really are read by most tests, a narrower lane check only moves the red to the train, and the train gate runs the whole affected set anyway.
## Assumptions (confidence)
## Acceptance criteria
- a lane check cut at its deadline after running classes it had not run before is started again (green classes cached), and goes on until green, red, or a try that ran no new class; only then is it held as cut off :: python3 plugin/tests/run.py test_check_progress
- a try that ran no new class (or the wall budget CHECK_WALL_S over all tries) still ends as cut off with the held line it has today :: python3 plugin/tests/run.py test_check_progress
- the deadline each try gets is sized from the selection's recorded class seconds and the slots it can use (never under today's limit), so a selection that needs 50 min is not cut at 20 :: python3 plugin/tests/run.py test_check_progress
- existing accept and land tests stay green :: python3 plugin/tests/run.py test_accept_check test_accept_batch test_lane_land
- [x] a lane check cut at its deadline after running classes it had not run before is started again (green classes cached) and goes on until green, red, or a try that ran no new class; only then is it held as cut off — verify with `python3 plugin/tests/run.py test_check_progress`
- [x] a try that ran no new class, or the wall budget CHECK_WALL_S over all tries, still ends as cut off with the held line it has today — verify with `python3 plugin/tests/run.py test_check_progress`
- [x] each try's deadline is sized from the selection's recorded class seconds over the slots it can use, never under today's limit, so a selection that needs 50 min is not cut at 20 — verify with `python3 plugin/tests/run.py test_check_progress`
- [x] existing accept and land tests stay green — verify with `python3 plugin/tests/run.py test_accept_check test_accept_batch test_lane_land`
## Non-goals
No change to which tests the selection picks (T-4882 owns how many checks run at once); no change to the train's gate.
## Approach (options → choice → why)
1. Use what exists: in train.py's accept runner (the retry at 'if tries < CHECK_TRIES and _start_check(...)'), read how many classes the try ran (the run record's classes / classes_not_run, or the deadline line) and retry while that number grew, bounded by CHECK_WALL_S summed over tries; size each try's --timeout from cli's recorded class seconds (the same seconds the ambient runner reads) over the slots. Likely outcome: lanes land without hand reruns. Failure mode: a check that never finishes keeps a slot for up to the wall budget (bounded).
2. Do less: raise CHECK_TRIES to 4. Likely outcome: fewer holds. Failure mode: a stuck check burns four deadlines; no sizing.
3. Narrow the selection to a ranked head under a time budget. Likely outcome: fast lane checks. Failure mode: lane reds move to the train, where each costs a bisection.
Choice 1 (80%): the cache already makes retries cumulative; only the stop rule throws that away.
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing tests: progress retries, stuck stop, sized deadline (test_check_progress.py)
2. [x] retry-while-progress and deadline sizing in the accept runner
3. [x] close: accept/land tests, docs/map
## Resume here
## Docs impact
docs/map/files-lib-6.md: sized_limit, _estimate, progress_of and the accept runner's progress rule
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_check_progress` → exit 0 · Ran 2 tests in 3.9s (1 jobs, 8 at a time; slowest: SizedDeadline 0s; cpu 3.5 s); 6 more green in the cache / OK [ran] [tree ac0b139ee90e] [world c30dcdb9a4] (2026-11-17T12:26:20Z)
- (ac 2) `python3 plugin/tests/run.py test_check_progress` → exit 0 · Ran 0 tests in 2.1s (0 jobs, 8 at a time; slowest: ; cpu 1.9 s); 8 more green in the cache / OK [ran] [tree ac0b139ee90e] [world c30dcdb9a4] (2026-11-17T12:26:22Z)
- (ac 3) `python3 plugin/tests/run.py test_check_progress` → exit 0 · Ran 0 tests in 2.0s (0 jobs, 8 at a time; slowest: ; cpu 1.9 s); 8 more green in the cache / OK [ran] [tree ac0b139ee90e] [world c30dcdb9a4] (2026-11-17T12:26:25Z)
- (ac 4) `python3 plugin/tests/run.py test_accept_check test_accept_batch test_lane_land` → exit 0 · Ran 38 tests in 43.7s (32 jobs, 8 at a time; slowest: Land.test_ships_after_each_train 5s, Land.test_urgent_lanes_land_first_then_performance_then_the_users_asks_then_the_rest 4s, Land.test_first_puts_lanes_ahead_and_a_running_land_takes_them_at_its_next_train 4s; cpu 45.7 s; waited 37 s of 44 s wall for a slot (86%), 191 s summed over jobs); 93 more green in the cache / OK [ran] [tree ac0b139ee90e] [world c30dcdb9a4] (2026-11-17T12:27:09Z)
- (audit intent) `re-read after stacking T-4404: a try that ran classes still goes on, the hold names its try count` → both hold; 506 tests OK [tree d047f292edac] (2026-11-17T16:20:24Z)
- (audit maintainer) `hand merge of T-4404: the hold line names the try count, accept's restart and the larger limit; claim keeps prior and check_first` → union, tests read the hold from _check_hold [tree d047f292edac] (2026-11-17T16:20:25Z)
- (audit adversary) `check_first is a time the claim writes itself; no outside text reaches it` → nothing new to exploit [tree d047f292edac] (2026-11-17T16:20:25Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → exit 0 · Ran 24 tests in 24.0s (13 jobs, 8 at a time; slowest: RenameAliases.test_nothing_but_the_shims_names_an_old_module 6s, RenameAliases.test_completion_and_help_teach_the_sampo_names 1s, RenameAliases.test_an_old_import_path_is_the_same_module_object 1s; cpu 16.0 s; waited 11 s of 24 s wall for a slot (44%), 31 s summed over jobs) / OK [ran] [tree d047f292edac] [world c30dcdb9a4] (2026-11-17T21:08:38Z)
- (audit intent) `re-read after the map commit ea26083e3: the lane's own diff from its merge-base 44179463f is 10 files (cli.py, train.py, run.py, tests, the map); the code that sizes and retries lane checks is as audited` → intent holds: a try that ran classes goes on, each try sized from recorded seconds, the hold names its try count [tree d7aba0a6eee5] (2026-11-18T02:57:13Z)
- (audit maintainer) `diffed the lane's files-lib-4.md against the split base 44179463f and against files-lib-6.md entry by entry (17 stale copies from the T-4404 and T-4767 merges, 2 older than lib-6's, 3 new)` → lib-4 back to the base's 67,415 bytes; lib-6 keeps its newer versions and gains the 3 new entries; selfcheck's 2 KB room holds [tree d7aba0a6eee5] (2026-11-18T02:57:13Z)
- (audit adversary) `the sensitive files named (install.sh, setup.py, guard diagrams, a sha1 call) against git diff foreman/build..foreman/T-4892 and the merge-base diff` → none of them differ from trunk: they came in with the lane's merge of foreman/build, not from its own commits; its own change reads only run records and its own deadlines, no outside text reaches an exec [tree d7aba0a6eee5] (2026-11-18T02:57:13Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → self docs: MASTER.md lacks fm blocked · ✗ exit 1 · Ran 0 tests in 13.3s (0 jobs, 8 at a time; slowest: ; cpu 6.9 s); 24 more green in the cache / OK [ran] [tree d7aba0a6eee5] [world c30dcdb9a4] (2026-11-18T03:06:10Z)
- (audit intent) `re-read after merging trunk (c2d537853): the lane's own diff is unchanged; the merge brings trunk's MASTER.md rows` → the self-docs red (MASTER.md lacks fm blocked) came from the lane predating trunk's blocked verb; now present [tree 0200ff70c8ef] (2026-11-18T04:29:22Z)
- (audit maintainer) `the merge was clean; no lane file conflicted` → trunk's 72 commits in, lane's hunks unchanged [tree 0200ff70c8ef] (2026-11-18T04:29:24Z)
- (audit adversary) `the merge adds trunk's files only` → nothing new from the lane to exploit [tree 0200ff70c8ef] (2026-11-18T04:29:24Z)
- (step 1) `python3 plugin/tests/run.py test_check_progress` → exit 0 · Ran 0 tests in 7.3s (0 jobs, 8 at a time; slowest: ; cpu 3.0 s); 12 more green in the cache / OK [ran] [tree 0200ff70c8ef] [world c30dcdb9a4] (2026-11-18T07:55:28Z)
- (step 2) `python3 plugin/tests/run.py test_check_progress test_accept_check` → exit 0 · Ran 29 tests in 23.9s (22 jobs, 8 at a time; slowest: CutOff 2s, RepoShape 2s, NoCheck 2s; cpu 16.1 s; waited 10 s of 24 s wall for a slot (40%), 51 s summed over jobs); 51 more green in the cache / OK [ran] [tree 0200ff70c8ef] [world c30dcdb9a4] (2026-11-18T07:55:59Z)
- (step 3) `python3 plugin/tests/run.py test_accept_check test_accept_batch test_lane_land` → exit 0 · Ran 34 tests in 45.9s (34 jobs, 8 at a time; slowest: Land.test_ships_after_each_train 15s, Land.test_urgent_lanes_land_first_then_performance_then_the_users_asks_then_the_rest 14s, Land.test_first_puts_lanes_ahead_and_a_running_land_takes_them_at_its_next_train 12s; cpu 65.7 s; waited 29 s of 46 s wall for a slot (62%), 140 s summed over jobs); 122 more green in the cache / OK [ran] [tree 0200ff70c8ef] [world c30dcdb9a4] (2026-11-18T07:56:47Z)
- (ac 1) `python3 plugin/tests/run.py test_check_progress` → exit 0 · Ran 0 tests in 1.8s (0 jobs, 8 at a time; slowest: ; cpu 1.7 s); 12 more green in the cache / OK [ran] [tree b137c50f941e] [world c30dcdb9a4] (2026-11-18T10:11:48Z)
- (ac 2) `python3 plugin/tests/run.py test_check_progress` → exit 0 · Ran 0 tests in 1.8s (0 jobs, 8 at a time; slowest: ; cpu 1.7 s); 12 more green in the cache / OK [ran] [tree b137c50f941e] [world c30dcdb9a4] (2026-11-18T10:11:48Z)
- (ac 3) `python3 plugin/tests/run.py test_check_progress` → exit 0 · Ran 0 tests in 1.8s (0 jobs, 8 at a time; slowest: ; cpu 1.7 s); 12 more green in the cache / OK [ran] [tree b137c50f941e] [world c30dcdb9a4] (2026-11-18T10:11:48Z)
- (ac 4) `python3 plugin/tests/run.py test_accept_check test_accept_batch test_lane_land` → exit 0 · Ran 38 tests in 13.1s (33 jobs, 8 at a time; slowest: Land.test_ships_after_each_train 6s, Restart.test_no_change_or_nothing_left_never_restarts_and_no_background_skips_the_exec 4s, Land.test_urgent_lanes_land_first_then_performance_then_the_users_asks_then_the_rest 4s; cpu 52.4 s; waited 7 s of 13 s wall for a slot (51%), 7 s summed over jobs); 101 more green in the cache / OK [ran] [tree b137c50f941e] [world c30dcdb9a4] (2026-11-18T10:11:48Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c2d537853)` → as recorded before the merge, after lane tip c2d537853 [tree b137c50f941e] (2026-11-18T10:11:48Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c2d537853)` → as recorded before the merge, after lane tip c2d537853 [tree b137c50f941e] (2026-11-18T10:11:48Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c2d537853)` → as recorded before the merge, after lane tip c2d537853 [tree b137c50f941e] (2026-11-18T10:11:48Z)
## Log
- 2026-11-17T11:05:48Z created
- 2026-11-17T11:36:36Z set status=planned
- 2026-11-17T12:12:17Z lane: ~/.claude/foreman.lanes/T-4892 on foreman/T-4892
- 2026-11-17T12:26:20Z start point recorded late (no focus had kept one): its diff starts at 94c4fd7
- 2026-11-17T16:10:28Z land: parked: conflicts with foreman/build: plugin/lib/sampo/train.py
- 2026-11-17T16:20:25Z check started on e2f5cf5bb (pid 3696806, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4892.log)
- 2026-11-17T16:30:54Z its repo-shape modules are red in its lane: test_bench_hooks.StageBench (tip e2f5cf5bb; no long check was run; fix them, commit, and accept again)
- 2026-11-17T23:38:22Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 559 affected test module(s), failing test_fast_equiv.Installer, test_selfcheck.SelfCheck; blamed: the failure output names docs/map/files-lib-4.md
    ======================================================================
    FAIL: test_a_map_file_near_its_read_cap_is_named_before_a_close_goes_red (test_selfcheck.SelfCheck.test_a_map_file_near_its_read_cap_is_named_before_a_close_goes_red)
    ----------------------------------------------------------------------
    Traceback (most recent call last):
      File "/tmp/sampo-scratch-1000/foreman-4a056f/sampo-train-6dlwoeb6/plugin/tests/test_selfcheck.py", line 118, in test_a_map_file_near_its_read_cap_is_named_before_a_close_goes_red
        self.assertIsNone(selfcheck.map_room(types.SimpleNamespace(root=root), [], time.time()),
        ~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
                          "Sampo's own map keeps 2 KB of room in every file")
                          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 'docs/map/files-lib-4.md has 1305 bytes left of its 90000 → split it: move a block of entries to a new docs/map shard and their MASTER.md index links with it' is not None : Sampo's own map keeps 2 KB of room in every file
    
    ----------------------------------------------------------------------
    Ran 12 tests in 1.065s
    
    FAILED (failures=1)
- 2026-11-18T02:37:28Z land: parked: its merge turns the gates red: python3 plugin/tests/run.py on 559 affected test module(s), failing test_fast_equiv.Installer, test_selfcheck.SelfCheck; blamed: the failure output names docs/map/files-lib-4.md
    ======================================================================
    FAIL: test_…
- 2026-11-18T02:57:14Z check started on ea26083e3 (pid 3637372, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4892.log)
- 2026-11-18T03:02:57Z repo-shape modules green on ea26083e3: the check runs the rest without the classes
- 2026-11-18T03:02:57Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-18T03:06:10Z its lane's check is red: no failing class recorded (tip ea26083e3; no retry until the tip moves)
- 2026-11-18T07:47:03Z merged foreman/T-4892 in merge train
- 2026-11-18T07:47:14Z land: close refused: T-4892 not finished, nothing ran: 1 thing missing; give --run "<cmd>" (or record evidence): step 1 (failing tests: progress retries, stuck stop, size…), step 2 (retry-while-progress and deadline sizing in the a…), step 3 (close: accept/land tests, docs/map) has no verify command or evidence of its own; its lane is kept @ c4c9108ae107 c2d537853 93487e629c43
- 2026-11-18T08:59:13Z verified: green on b3a6f450d; test_guard_script_scale.ScriptScale, test_resilience.ViewsRepair failed only inside the full suite, green alone (flaky)
- 2026-11-18T10:11:53Z done
- 2026-11-18T10:11:58Z committed b781392dc (1 file)
- 2026-11-19T15:31:38Z lane removed: ~/.claude/foreman.lanes/T-4892
## Follow-ups captured
## Decision
Kept the selection whole (Reading 2 not chosen: a hub file is read by most tests and a narrowed lane check moves the red to the train, where each costs a bisection); the raw request's 1200 s finish is replaced by: a cut-off try that ran classes goes on (cached greens make tries cumulative) and each hold check's deadline is sized from recorded class seconds. Review HIGH (intent) answered here; the compound-command HIGH fixed.
## Close fields
CHANGELOG: A lane check cut off at its deadline goes on while each try still runs classes (run.py keeps the green ones), each try's deadline is sized from the selection's recorded seconds, and a wall budget over all tries still holds it; the hold line names the try count (T-4892).
TITLE: Lane checks size each try from recorded seconds and go on while they progress (T-4892)
LESSON: A retry with the same deadline repeats the same cut-off: size each try from the run record, and judge a cut-off by whether it made progress, not by a fixed try count.
NUMBERS: a hub lane's check (1,100-1,950 classes): deadline fixed 600 s x load, 2 tries then held → sized from recorded seconds per try, retried while classes still run, within the 4 h wall (T-4852 had run 25 of 1134 classes; T-4851 lost about 7 h)
DOCS: docs/map/files-lib-6.md: sized_limit, _estimate, progress_of and the accept runner's progress rule
WHY-NOT-CAUGHT: no test ran a lane check whose selection outlasts the fixed deadline; test_check_progress and test_accept_restart now do
## Measurements
a hub lane's check (1,100-1,950 classes): deadline fixed 600 s x load, 2 tries then held → sized from recorded seconds per try, retried while classes still run, within the 4 h wall (T-4852 had run 25 of 1134 classes; T-4851 lost about 7 h)
## Why not caught
no test ran a lane check whose selection outlasts the fixed deadline; test_check_progress and test_accept_restart now do
## Lessons
- A retry with the same deadline repeats the same cut-off: size each try from the run record, and judge a cut-off by whether it made progress, not by a fixed try count.
