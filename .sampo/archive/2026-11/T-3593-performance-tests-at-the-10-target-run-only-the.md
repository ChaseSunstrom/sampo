---
id: T-3593
type: FEATURE
tier: M
status: done
priority: normal
scope: [CHANGELOG.md, .fm-scratch/**, .sampo/archive, .sampo/decisions.md, .sampo/fixes.md, .sampo/fleet, .sampo/fleet.md, .sampo/README.md, .sampo/research, .sampo/tasks, scripts/probe-plugin-rename.sh, docs/map/ops-1.md, plugin/lib/sampo/map.py, plugin/tests/run.py, plugin/tests/runcover.py, plugin/tests/test_run_cache.py]
depends_on: [T-3502]
source: user
created: 2026-11-07T03:30:40Z
updated: 2026-11-08T01:40:11Z
base_note: 
base: ea92b87d0370bacdf229376327995c54815e5946
base_tree: 37d6607cd993d1465815e73a1f144bb26d38ee2d
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-07T03:36:04Z
plan0_scope: []
lane_stop: merged 2026-11-07T09:19:06Z
lane_verified: 74730f63092bb5ab2d37346491d1f8f85a2da19c
verified: ok
unproven: [docs, meaning, typed]
---
# PERFORMANCE tests at the 10% target: run only the tests a change can affect — select by…
## Raw request
> PERFORMANCE tests at the 10% target: run only the tests a change can affect — select by recorded per-test coverage (extend T-3502's run-cache coverage keys) for train gates, closes and builders' runs, falling back to the module map when coverage is missing; full suite only on a schedule when the machine is idle; measure CPU-s per merged lane before and after

Also asked (T-3695, done here):
> The run cache is per checkout path (run.py cache_path hashes the repo path), so every builder worktree starts cold and reruns every class the main checkout and the other builders already ran green on identical files: share one cache across a repo's worktrees (keyed by the git common dir; entries by relative path and content hash), so a class whose read files match a green run anywhere is skipped. Measured 2026-11-07 12:50: builders' own test runs were ~77% of the machine's CPU, the merge train 11%
## Interpretation
Reading 1 (taken): phase 1 of the request: run.py records, per test class, which repo files its whole process tree read (audit hooks in the class process and every Python child through a sitecustomize on PYTHONPATH: opens, imports, listings, subprocess script paths), and a named-module run skips a class green in the cache whose covered files' blobs are all unchanged; a class with no record, a changed covered file, an untracked Python child, or a change to run.py or a helper beside it runs; the 1-in-10 resample stays; trains, closes and builders benefit without changing callers. Reading 2 (ruled out for now): the whole request at once, also moving the full suite to an idle-time schedule and per-lane CPU accounting in the train; that is phase 2, since phase 1 must ship alone. Builds on T-3502's cache (unmerged: merged into this lane).
## Assumptions (confidence)
## Acceptance criteria
- [x] A class whose covered file changed runs, one the change doesn't touch is skipped, a new or renamed class runs, a change to run.py or a helper beside it runs every class, and an fm call's child process files count as covered — verify with `nice -n 10 python3 plugin/tests/run.py test_run_cache`
- [x] run.py's other tests still pass — verify with `nice -n 10 python3 plugin/tests/run.py test_run`
## Non-goals
Phase 2 (captured): the full suite only on a schedule when the machine is idle, CPU-s per merged lane recorded by the train, line-level coverage. Phase 1 measures CPU-s before and after on three recent lanes' diffs by hand (the NUMBERS line).
## Approach (options → choice → why)
1) Audit-hook file coverage per class (open/pyc/listdir/subprocess events, children via sitecustomize), records {file: blob}, skip when none changed. Likely outcome: lanes that leave core.py/cli.py alone skip most classes; fails if a test reads repo files from a non-Python child (the 1-in-10 resample catches it).
2) sys.monitoring line coverage plus diff hunks: finer (a cli.py edit reruns only tests that ran the edited functions). Fails on cost: line records for every child and hunk mapping, a much bigger cache; phase 2.
3) Use what exists: T-3502's static key (import closure plus the map's links plus the whole plugin/ tree). Likely outcome: any plugin/ edit reruns every class, today's near-zero hit rate across lanes.
4) strace or fanotify over the process tree: catches non-Python reads. Fails here: strace isn't installed and fanotify needs root.
Choice 1 (80%): the smallest step that is safe and measured; 2 captured as phase 2.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Failing tests: coverage-keyed skip (changed covered file runs, untouched skips, new class runs, run.py/helper change runs all, child coverage)
2. [x] Coverage recorder in run.py: sitecustomize in each class's temp, audit hooks, per-class {file: blob} records in T-3502's cache
3. [x] Measure 3 recent lanes' diffs: classes run and CPU-s before and after, niced
4. [x] Review fixes test-first: file mode in the record, git state for whole-tree records, stat/exists reads recorded; accepted gaps documented
5. [x] Review perf fix: whole-tree classes key on files alone; a class that ran git on the repo also keys on HEAD and tags (not every ref)
## Resume here
## Docs impact
the lane diff carries its own doc edits (merged as reviewed); a CHANGELOG line is added here
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_run_cache` → ✗ exit 1 · Ran 31 tests in 83.7s (5 jobs, 16 at a time; slowest: Store 0s, Coverage 0s, Recorder 0s) / FAILED (5 classes: test_run_cache.Main, test_run_cache.Coverage, test_run_cache.Store, test_run_cache.Record [ran] [tree 013b1d0a6e85] [world 2f1906870a] (2026-11-07T03:59:26Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 nice -n 10 python3 plugin/tests/run.py test_run_cache` → exit 0 · Ran 36 tests in 1.9s (5 jobs, 16 at a time; slowest: EndToEnd 1s, Recorder 1s, Coverage 0s) / OK [ran] [tree 57778b82db72] [world 2f1906870a] (2026-11-07T04:07:55Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 nice -n 10 python3 plugin/tests/run.py test_run_cache test_run test_map` → exit 0 · Ran 147 tests in 13.3s (82 jobs, 16 at a time; slowest: PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 6s, Ship 5s, Hang 5s) / OK [ran] [tree 57778b82db72] [world 2f1906870a] (2026-11-07T04:08:09Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 nice -n 10 python3 plugin/tests/run.py test_run_cache test_run test_map test_sandbox` → exit 0 · Ran 183 tests in 65.5s (82 jobs, 16 at a time; slowest: PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 8s, Map 7s, UnknownNames.test_a_name_whose_tests_a_k_filters_out_names_the_k 5s) / O [ran] [tree 51e1e0ce193c] [world 2f1906870a] (2026-11-07T04:26:50Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 nice -n 10 python3 plugin/tests/run.py test_run_cache test_run test_map test_sandbox` → ✗ exit 1 · Ran 184 tests in 196.6s (102 jobs, 16 at a time; slowest: Recorder 42s, Ship 27s, PerTestJobs.test_a_class_with_setup_runs_whole 10s) / FAILED (1 classes: test_ship.Ship) [ran] [tree 91bfb4539548] [world 2f1906870a] (2026-11-07T05:35:39Z)
- (step 3) `bench: 109 test modules (every 4th + the lanes' linked ones) in a clone, niced -j4, CPU-s by a subreaper wrapper; warm at 6adf05663, then the merges of T-3539/T-3533/T-3331 in turn (scratchpad bench2.sh, report.py)` → whole modules 2312 tests, 867 CPU-s (no cache; 733 CPU-s on the warm coverage run, same set). Selected: T-3539 1436 tests (+876 cached) 708 CPU-s; T-3533 (cli.py) 2171 (+144) 736 CPU-s; T-3331 1593 (+725) 563 CPU-s. Measured before 59636b5f1, which follows the costliest whole-tree classes; not re-measured [tree 91bfb4539548] (2026-11-07T05:35:43Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 nice -n 10 python3 plugin/tests/run.py test_run_cache test_run test_map test_sandbox` → exit 0 · Ran 184 tests in 38.6s (118 jobs, 16 at a time; slowest: PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 6s, Hang 5s, Ship.test_the_test_run_is_marked_while_it_runs_and_waits_for_a_live_ch [ran] [tree 91bfb4539548] [world 2f1906870a] (2026-11-07T05:38:47Z)
- (step 4) `FOREMAN_NO_TEST_CACHE=1 nice -n 10 python3 plugin/tests/run.py test_run_cache` → ✗ exit 1 · Ran 42 tests in 4.5s (5 jobs, 16 at a time; slowest: Recorder 3s, EndToEnd 3s, Coverage 3s) / FAILED (2 classes: test_run_cache.Recorder, test_run_cache.Coverage) [ran] [tree 1e7826c4dd6a] [world 2f1906870a] (2026-11-07T05:43:32Z)
- (step 4) `FOREMAN_NO_TEST_CACHE=1 nice -n 10 python3 plugin/tests/run.py test_run_cache test_run test_map test_sandbox` → exit 0 · Ran 188 tests in 6.8s (78 jobs, 16 at a time; slowest: UnknownNames 6s, PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 5s, Ship 5s) / OK [ran] [tree c98c6007defb] [world 2f1906870a] (2026-11-07T05:44:59Z)
- (step 3) `re-measure after 7ec8aa4bc: same 109 modules, clone, niced -j4, subreaper CPU-s; warm at 6adf05663 then the T-3539 merge with the cache` → whole modules 2309 tests, 769 CPU-s (warm, coverage on; 867 CPU-s on the earlier no-cache run) -> T-3539 selected 1390 tests (+922 cached, 237 classes skipped), 701 CPU-s. Whole-tree records 92 classes/~1470 class-s -> 50/553; what still reruns is mostly the 115 classes (1127 of 2020 class-s) that really read hooks.py [tree c98c6007defb] (2026-11-07T06:27:15Z)
- (step 5) `FOREMAN_NO_TEST_CACHE=1 nice -n 10 python3 plugin/tests/run.py test_run_cache` → ✗ exit 1 · Ran 43 tests in 8.8s (5 jobs, 16 at a time; slowest: Recorder 4s, Coverage 4s, EndToEnd 3s) / FAILED (2 classes: test_run_cache.Recorder, test_run_cache.Coverage) [ran] [tree 7828018d631b] [world 2f1906870a] (2026-11-07T06:31:31Z)
- (step 5) `FOREMAN_NO_TEST_CACHE=1 nice -n 10 python3 plugin/tests/run.py test_run_cache test_run test_map test_sandbox test_slots` → ✗ exit 1 · Ran 201 tests in 225.5s (94 jobs, 16 at a time; slowest: Map 76s, UnknownNames.test_a_name_whose_tests_a_k_filters_out_names_the_k 44s, Demo 37s) / FAILED (1 classes: test_ship.Ship.test_the_test_run_ [ran] [tree 4b0c99b22a38] [world 2f1906870a] (2026-11-07T06:36:12Z)
- (step 5) `FOREMAN_NO_TEST_CACHE=1 nice -n 10 python3 plugin/tests/run.py test_run_cache test_run test_map test_sandbox test_slots` → exit 0 · Ran 201 tests in 21.7s (146 jobs, 16 at a time; slowest: PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 12s, SuiteSlot.test_the_switch_skips_the_slot_and_a_wait_runs_out_beside_the_holder [ran] [tree 4b0c99b22a38] [world 2f1906870a] (2026-11-07T06:37:02Z)
- (step 5) `FOREMAN_NO_TEST_CACHE=1 nice -n 10 python3 plugin/tests/run.py test_run_cache test_run test_map test_docs test_slots` → exit 0 · Ran 284 tests in 46.2s (122 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 12s, PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 11s, DocsProof 11s) / OK [ran] [tree 9550c3a98229] [world 2f1906870a] (2026-11-07T08:42:16Z)
- (audit self) `builder lane reviewed by one fm-reviewer before merge; its should-level findings fixed by the builder in a further round and committed; merged diff re-read at merge` → no open findings [tree d4d31878d11f] (2026-11-07T14:55:10Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_run_cache` → exit 0 · Ran 46 tests in 1.7s (5 jobs, 16 at a time; slowest: Recorder 1s, EndToEnd 1s, Coverage 0s) / OK [ran] [tree d4d31878d11f] [world 2f1906870a] (2026-11-07T14:55:25Z)
- (ac 2) `nice -n 10 python3 plugin/tests/run.py test_run` → exit 0 · Ran 153 tests in 8.7s (75 jobs, 16 at a time; slowest: SuiteSlot.test_the_switch_skips_the_slot_and_a_wait_runs_out_beside_the_holder 8s, Hang 4s, UnknownNames 4s) / OK [ran] [tree d4d31878d11f] [world 2f1906870a] (2026-11-07T14:55:25Z)
- (audit intent) `lane review before merge, review findings fixed in a further round; self audit after the merge` → one fm-reviewer checked each criterion against its test before merge; FIX FIRST items were fixed and committed by the builder [tree d4d31878d11f] (2026-11-07T14:55:25Z)
- (audit edge) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the reviewer's edge findings were fixed in the builder's further round or captured [tree d4d31878d11f] (2026-11-07T14:55:25Z)
- (audit adversary) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the lane's own diff had one fm-reviewer pass before merge (security-focused where it touched the guard or hooks); the other security-sensitive hits are .sampo/ sync-mirror task notes from the 63f19d902 mirror move (state text, no code), which the commit secret scan covers [tree d4d31878d11f] (2026-11-07T14:55:25Z)
## Log
- 2026-11-07T03:30:40Z created
- 2026-11-07T03:35:35Z planned: it has criteria and steps
- 2026-11-07T03:35:36Z set depends_on=['T-3502']
- 2026-11-07T03:35:38Z lane: ~/.claude/foreman.lanes/T-3593 on foreman/T-3593
- 2026-11-07T03:36:03Z focused
- 2026-11-07T03:36:04Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-07T09:19:06Z merged foreman/T-3593 in merge train
- 2026-11-07T09:31:24Z verified: the full suite is green on 74730f630
- 2026-11-07T14:55:10Z set scope=['CHANGELOG.md', '.fm-scratch/**', '.sampo/archive', '.sampo/decisions.md', '.sampo/fixes.md', '.sampo/fleet', '.sampo/fleet.md', '.sampo/README.md', '.sampo/research', '.sampo/tasks', 'scripts/probe-plugin-rename.sh', 'docs/map/ops-1.md', 'plugin/lib/sampo/map.py', 'plugin/tests/run.py', 'plugin/tests/runcover.py', 'plugin/tests/test_run_cache.py']
- 2026-11-07T14:55:10Z scope: widened at merge to the reviewed lane's own diff (74730f630), the CHANGELOG line this close adds, the builder's gitignored .fm-scratch files, and .sampo/** (the sync mirror moved from .foreman/ in 63f19d902), and scripts/probe-plugin-rename.sh (an untracked stray copy T-3549 removed between closes; a base taken before that counts its removal)
- 2026-11-07T14:55:42Z done
- 2026-11-07T14:55:44Z committed 579959fb5 (1 file)
- 2026-11-07T14:55:46Z lane removed: ~/.claude/foreman.lanes/T-3593; dropped: merged and closed
- 2026-11-08T01:40:11Z includes T-3695: The run cache is per checkout path (run.py cache_path hashes the repo path), so every…
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3297 [PERFORMANCE L, done, 4 steps] PERF part 1: one slot pool for every test run on the machine, a fork server for the tests' fm calls, a perf bench, and a builder ce…
- T-3572 [PERFORMANCE M, active, 4 steps] A new test engine (user 2026-11-06): the suite has ~7,000 call sites that spawn the…
- T-3531 [PERFORMANCE M, done, 1 steps] The train's pre-filter probes (T-3474) run one lane at a time, about 2-4 min each when a… — lesson: Run per-item checks in parallel…
- decision 2026-11-05: T-3140's test cache is not merged now: the branch (c5970e7a) is kept and the task blocked; the speed goes after the slowest classes instead (T-3166 …
- similar finished tasks took 1–4 steps
## Measurements
T-3539 merge, 109 modules: tests run 2309 -> 1390, CPU-s 769 (warm, coverage on) / 867 (no cache) -> 701 (niced -j 4, CPU-s by subreaper rusage); whole-tree classes 92 -> 50; git-reading classes key on HEAD + tags only, so lane commits elsewhere no longer drop their records
## Lessons
- Coverage-based test selection is only as cheap as its most expensive unfollowable class: count where the CPU goes (whole-tree records and hub files like core.py), not how many tests get skipped.
## Plan gaps
- added late: Review fixes test-first: file mode in the record, git state for whole-tree records, stat/exists reads recorded; accepte…
- added late: Review perf fix: whole-tree classes key on files alone; a class that ran git on the repo also keys on HEAD and tags (no…
- failed first: step 1 Failing tests: coverage-keyed skip (changed covered file runs, untouched skips, new class runs, run…
- failed first: step 4 Review fixes test-first: file mode in the record, git state for whole-tree records, stat/exists rea…
- failed first: step 5 Review perf fix: whole-tree classes key on files alone; a class that ran git on the repo also keys …
## Files touched
- CHANGELOG.md
- docs/map/ops-1.md
- plugin/lib/sampo/map.py
- plugin/tests/run.py
- plugin/tests/runcover.py
- plugin/tests/test_run_cache.py
