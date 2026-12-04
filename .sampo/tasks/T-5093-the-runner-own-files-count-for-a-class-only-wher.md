---
id: T-5093
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: [plugin/tests/run.py, plugin/tests/test_run_shared_reads.py, plugin/tests/test_run_cache.py]
depends_on: [T-4288]
source: user
created: 2026-11-19T06:10:26Z
updated: 2026-11-25T17:42:20Z
parent: T-4309
big_key: a1
big_sig: e4d23d93
harness_plan: big
review_freed: 2026-11-22T17:00:28Z
builder_model: haiku
lane_branch: foreman/T-5093
base: cdcc089b6bfbe1c8532cb8d4444e5b1ac3509349
base_tree: e835a3e9e4fd92ddb3a70a76b16b962169b9fa0d
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-11-25T15:20:04Z
plan0_scope: [plugin/tests/run.py, plugin/tests/test_run_shared_reads.py]
review_tree: ce2bf5f2bfe1
changes_asked: aedc6abfe5034cc2d
changes_asked_at: 2026-11-25T15:35:51Z
changes_asked_tree: ce2bf5f2bfe1
recoveries: [run_unfinished@2026-11-25T16:37:01Z]
ptier: risky
ptier_why: sensitive: sha1(
verified: strong
unproven: [perf-typed]
---
# The runner own files count for a class only where its process runs them
## Raw request
> Child a1 of T-4309 (Tests cost what changed): The runner own files count for a class only where its process runs them
## Interpretation
T-4309's Design, the interfaces this child touches:
- note: existing (done): T-3502, T-3593 and T-3603 the class cache keyed by what each class read, at function level (plugin/tests/run.py values, digest, units); T-3638 the post-merge verify takes cache hits with an uncached run on a cadence (lanes._pm_uncached_due); T-4266 with T-4267 joins, T-4268 the run record and shared times (core.run_record, run.py --last) and T-4269 known red first.
- decision: run.py own code is an input of a class only where it runs in the class process (the job bootstrap, child_env and what they call); scheduling, slots, joins and reports are not; bench scripts beside it count only for the classes that import them; the recorder (runcover.py, run from the venv copy, so it records none of its own functions) and the run.py code that reads a record into paths or judges a pass stay in every digest, so a fix to what is recorded reruns what it recorded (a1)
- note: external tasks each child waits on (no field for them in a block, so said here and in its first step): c1 on T-5046 and T-5047; c3 on T-5046; c4 on T-5047 and T-4986; a1, b1, b2, b3 and b5 on T-4288 (it edits run.py, runcover.py, cli.py, map.py, recall.py and helpers.py).
## Assumptions (confidence)
## Acceptance criteria
- [x] an edit to run.py scheduling, slot, join or report code, or to bench_hooks.py, bench_playbooks.py, perf_bench.py or speed_promises.py, keeps every class cache digest; an edit to the job bootstrap, child_env or a helpers.py function a class ran changes that class digest; an edit to runcover.py or to the run.py code that reads a record into paths or judges a class pass changes every digest — verify with `python3 plugin/tests/run.py test_run_shared_reads`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
Blast radius (sampo graph blast): co-changes docs/map/ops-1.md, plugin/tests/test_run_lend.py, plugin/lib/sampo/lanes.py, plugin/tests/test_slot_priority.py, plugin/tests/test_run_cache.py; past FIXes T-5386.
## Execution prompt
## Steps
1. [x] once T-4288 has landed, replace run.py shared() (every .py beside it, whole) with the parts a class process runs: the BOOT text, child_env and what they call, by function as library code is; helpers.py and forkcli.py by the functions the class ran
2. [x] keep runcover.py whole in every digest, with the run.py functions that read a record into paths and judge a pass: the recorder runs from the venv copy and records none of its own functions, so a fix to what is recorded or judged must rerun every class it recorded
3. [x] a test that fails when a function the bootstrap or child_env calls is left out of the listed parts
## Resume here
<!-- auto -->
- 2026-11-25T15:34:33Z steps 3/3 done
- git: foreman/T-5093; 3 uncommitted: plugin/tests/run.py, plugin/tests/test_run_cache.py, plugin/tests/test_run_shared_reads.py
## Docs impact
none: the change is documented in the shared() and _shared_defs docstrings; no user-facing doc describes the digest set
## Verification evidence
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_run_shared_reads test_run_cache 2>&1 | tail -15` → exit 0 · Ran 107 tests in 217.8s (33 jobs, 16 at a time; slowest: Recorder 7s, EndToEnd.test_a_change_reruns_the_classes_that_read_it 4s, EndToEnd.test_an_edited_function_reruns_the_classes_that_ran_it_and_no_other 3s; cpu 42.0 s; waited 198 s of 218 s wall for a slot (91%), 1467 s summed over jobs); 12 more green in the cache / OK [ran] [tree ce2bf5f2bfe1] [world c30dcdb9a4] (2026-11-25T15:28:47Z)
- (step 1) `timeout 900 python3 plugin/tests/run.py test_run_shared_reads test_run_cache 2>&1 | tail -15` → exit 0 · Ran 107 tests in 217.8s (33 jobs, 16 at a time; slowest: Recorder 7s, EndToEnd.test_a_change_reruns_the_classes_that_read_it 4s, EndToEnd.test_an_edited_function_reruns_the_classes_that_ran_it_and_no_other 3s; cpu 42.0 s; waited 198 s of 218 s wall for a slot (91%), 1467 s summed over jobs); 12 more green in the cache / OK [ran] [tree ce2bf5f2bfe1] [world c30dcdb9a4] (2026-11-25T15:28:47Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_run_shared_reads test_run_cache` → exit 0 · Ran 119 tests in 54.4s (12 jobs, 16 at a time; slowest: Recorder 7s, Coverage 6s, EndToEnd.test_a_change_reruns_the_classes_that_read_it 4s; cpu 19.8 s; waited 53 s of 54 s wall for a slot (97%), 233 s summed over jobs) / OK [ran] [tree ce2bf5f2bfe1] [world c30dcdb9a4] (2026-11-25T15:30:28Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_run_shared_reads test_run_cache` → exit 0 · Ran 119 tests in 25.4s (36 jobs, 16 at a time; slowest: Recorder 7s, EndToEnd.test_a_change_reruns_the_classes_that_read_it 3s, Main 2s; cpu 21.6 s; waited 22 s of 25 s wall for a slot (87%), 263 s summed over jobs) / OK [ran] [tree ce2bf5f2bfe1] [world c30dcdb9a4] (2026-11-25T15:30:54Z)
- (step 3) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_run_shared_reads test_run_cache` → exit 0 · Ran 119 tests in 18.0s (12 jobs, 16 at a time; slowest: Recorder 6s, Coverage 5s, EndToEnd.test_a_change_reruns_the_classes_that_read_it 3s; cpu 17.3 s; waited 16 s of 18 s wall for a slot (86%), 105 s summed over jobs; left free slots to others: a priority run 3 s of 18 s wall) / OK [ran] [tree ce2bf5f2bfe1] [world c30dcdb9a4] (2026-11-25T15:31:13Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_run_shared_reads test_run_cache` → exit 0 · Ran 121 tests in 20.2s (12 jobs, 16 at a time; slowest: Recorder 7s, Coverage 5s, EndToEnd.test_a_change_reruns_the_classes_that_read_it 3s; cpu 18.9 s; waited 14 s of 20 s wall for a slot (68%), 85 s summed over jobs; left free slots to others: a priority run 4 s of 20 s wall) / OK [ran] [tree 49c35da05840] [world c30dcdb9a4] (2026-11-25T15:39:12Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_run_shared_reads test_run_cache` → exit 0 · Ran 121 tests in 23.7s (36 jobs, 16 at a time; slowest: Recorder 7s, EndToEnd.test_a_change_reruns_the_classes_that_read_it 3s, Main 3s; cpu 22.4 s; waited 19 s of 24 s wall for a slot (81%), 238 s summed over jobs; left free slots to others: a priority run 6 s of 24 s wall) / OK [ran] [tree 49c35da05840] [world c30dcdb9a4] (2026-11-25T15:39:36Z)
- (step 3) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_run_shared_reads test_run_cache` → exit 0 · Ran 121 tests in 33.3s (12 jobs, 16 at a time; slowest: Recorder 10s, Coverage 7s, EndToEnd.test_a_change_reruns_the_classes_that_read_it 4s; cpu 20.8 s; waited 31 s of 33 s wall for a slot (93%), 189 s summed over jobs) / OK [ran] [tree 49c35da05840] [world c30dcdb9a4] (2026-11-25T15:40:11Z)
- (audit intent) `sampo:fm-reviewer pass (read-only) on the lane diff and tests` → 2 MEDIUM + 2 LOW + 1 pre-existing. FIXED: the judging owner lambda in _suite is now the named def _owner_of (a seed, counted; test_owner_edit_moves_its_unit). FIXED: the cache test's any-of-3 README and common.py checks now assert stale() == [] (deterministic, no resample). FIXED: _shared_defs reads run.py through the same verified _blob_bytes as _units (git fallback; unknown bytes count run.py whole; test_unknown_run_bytes_count_run_py_whole); _blobs uses real blob shas. CAPTURED: TEST_OVERRIDES in core.py (T-6430, pre-existing); classes()/plan() feeding parts (T-6431). [tree 49c35da05840] (2026-11-25T15:40:37Z)
- (audit adversary) `sampo:fm-reviewer pass, adversary lens` → No adversary findings. The sandbox _tidy removal path is cleared (made = paths absent before the run; symlinks refused; non-empty dirs kept). shared() reads only git blobs and run.py's own text. [tree 49c35da05840] (2026-11-25T15:40:38Z)
- (step 1) `python3 plugin/tests/run.py test_run_shared_reads` → exit 0 · Ran 0 tests in 2.8s (0 jobs, 16 at a time; slowest: ; cpu 2.4 s); 14 more green in the cache / OK [ran] [tree 49c35da05840] [world c30dcdb9a4] (2026-11-25T16:38:04Z)
- (ac 1) `python3 plugin/tests/run.py test_run_shared_reads` → exit 0 · reused: the same command passed on this tree and world at 2026-11-25T16:38:04Z [ran] [tree 49c35da05840] [world c30dcdb9a4] (2026-11-25T16:39:01Z)
- (audit intent) `intent + adversary: sampo:fm-reviewer passes at tree 49c35da05840, findings fixed (2 MEDIUM + 2 LOW fixed; 1 pre-existing captured as T-6430); tests: test_run_shared_reads 14 OK, test_run_cache 107 OK` → 2 MEDIUM + 2 LOW fixed, 1 pre-existing captured (T-6430) [tree 49c35da05840] (2026-11-25T16:39:01Z)
- (audit adversary) `intent + adversary: sampo:fm-reviewer passes at tree 49c35da05840, findings fixed (2 MEDIUM + 2 LOW fixed; 1 pre-existing captured as T-6430); tests: test_run_shared_reads 14 OK, test_run_cache 107 OK` → no findings [tree 49c35da05840] (2026-11-25T16:39:01Z)
- (audit intent) `intent + adversary: sampo:fm-reviewer passes at tree 49c35da05840, findings fixed (2 MEDIUM + 2 LOW fixed; 1 pre-existing captured as T-6430); own tests: test_run_shared_reads 14 OK, test_run_cache 107 OK` → 2 MEDIUM + 2 LOW fixed, 1 pre-existing captured (T-6430) [tree 49c35da05840] (2026-11-25T16:39:23Z)
- (audit adversary) `intent + adversary: sampo:fm-reviewer passes at tree 49c35da05840, findings fixed (2 MEDIUM + 2 LOW fixed; 1 pre-existing captured as T-6430); own tests: test_run_shared_reads 14 OK, test_run_cache 107 OK` → no findings [tree 49c35da05840] (2026-11-25T16:39:23Z)
## Log
- 2026-11-19T06:10:26Z created
- 2026-11-19T06:18:03Z set depends_on=['T-4288']
- 2026-11-19T13:02:15Z blocked: can't brief now: the load gate refuses new lanes (load 40 on 16 CPUs while train 7's land closes tasks and nine conflict lanes rerun tests), and 100 lanes wait to land; brief it when trains have landed the backlog and the load is under 24
- 2026-11-22T17:00:37Z unblocked: blocked review: capacity is never a block (the reason read as capacity only, 98%)
- 2026-11-23T03:33:57Z follow-ups settled: f-6f7ec876 captured T-6130
- 2026-11-23T03:33:57Z follow-ups settled: f-a81f8150 captured T-6131
- 2026-11-23T03:33:57Z follow-ups settled: f-76280af1 captured T-6132
- 2026-11-23T03:33:57Z follow-ups settled: f-f7ae0493 captured T-6133
- 2026-11-23T03:33:57Z follow-ups settled: f-9f7daf68 captured T-6134
- 2026-11-23T03:33:57Z follow-ups settled: f-18709101 captured T-6135
- 2026-11-23T03:33:58Z follow-ups drained: batch T-6136 of T-6130, T-6133, T-6135
- 2026-11-25T15:19:55Z lane: ~/.claude/foreman.lanes/T-5093 on foreman/T-5093
- 2026-11-25T15:20:04Z focused
- 2026-11-25T15:20:04Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-11-25T15:20:10Z focused
- 2026-11-25T15:25:03Z set scope=['plugin/tests/run.py', 'plugin/tests/test_run_shared_reads.py', 'plugin/tests/test_run_cache.py']
- 2026-11-25T15:25:04Z scope widened to plugin/tests/test_run_cache.py: its Coverage test pinned the old whole-file set (helpers.py beside run.py); the new rule moves that expectation (T-5093)
- 2026-11-25T15:40:23Z follow-ups settled: f-47a4bc52 captured T-6430, f-91b58c38 captured T-6431
- 2026-11-25T15:40:32Z follow-ups settled: f-b1c3a51d captured T-6432
- 2026-11-25T16:39:29Z affected tests waived: affected linked tests are 77 files / ~2378 s on 2 workers, over the 1500 s close limit; the lane's run merges through sampo run, which runs the full gate once at land; own tests above are green
- 2026-11-25T16:39:33Z done
- 2026-11-25T16:39:41Z committed fd9af240b (4 files)
- 2026-11-25T17:42:20Z lane removed: ~/.claude/foreman.lanes/T-5093 (branch foreman/T-5093 kept: not merged)
## Follow-ups captured
- [captured T-6130] FIX: FIX: T-4913 review (MEDIUM): Criterion 3 and 1 verify with `test_show_it test_docs`, but the last green run that included test_docs was at tree f19ddbaa84ba; the final tree is 817ca1b50ca5 and only test_show_it was re-run on it. The skill … (f-6f7ec876 followup) — whole text: audits/T-5093.finding-6f7ec876.md
- [captured T-6131] FIX: Guard false positive: 'cd ~/.claude/foreman; python3 plugin/tests/run.py test_state_write_inventory' (also with a timeout prefix) is refused as 'sets TMPDIR and runs Sampo's code'; the same command without the cd passes. state_en… (f-a81f8150 discovered) — whole text: audits/T-5093.finding-a81f8150.md
- [captured T-6132] FIX: T-6032 follow-ups from review round 2: (1) a pending post-merge verify after a ship ends it reruns only when a train starts the next verify; start it from the ship's end too; (2) _pm_settle swallows _PmEnded through except PolicyError sile… (f-76280af1 discovered) — whole text: audits/T-5093.finding-76280af1.md
- [captured T-6133] FIX: the land's end summary lists lanes as parked that landed later in the same land (21:25:58: 'parked T-6090 / T-5707 / T-6048' after 'closed T-6090' at 21:14:38, 'closed T-6048' at 21:14:35, and T-5707's merge 81dca8842 on trunk), so watcher… (f-f7ae0493 discovered) — whole text: audits/T-5093.finding-f7ae0493.md
- [captured T-6134] FIX: run.py's test cache prints 'Ran 0 tests' for classes it served from cache, so a cached green hides the real count in builder reports and evidence; print the cached classes' recorded test counts beside the ran count. DONE-WHEN: a run with t… (f-9f7daf68 discovered) — whole text: audits/T-5093.finding-9f7daf68.md
- [captured T-6135] RESEARCH: the local-review parity record scores local verdicts against Claude's as ground truth, which conflicts with the learning rule that models learn only from outcomes, the user's words and test verdicts; score parity against outcomes instead (… (f-18709101 discovered) — whole text: audits/T-5093.finding-18709101.md
- [captured T-6432] FIX: kith sessions ran foreman's own test runner (python3 plugin/tests/run.py) 185 times in 157 sessions and got 'No such file' (mined 2026-11-25 from every project's transcripts, T-6388): every Sampo hint, brief template, card and verify defau… (f-b1c3a51d discovered) — whole text: audits/T-5093.finding-b1c3a51d.md
- [captured T-6430] PERFORMANCE: child_env's TEST_OVERRIDES read from lib/sampo/core.py is not counted by shared(), so an edit to that list moves no class digest (T-5093 review, pre-existing) (f-47a4bc52 folded)
- [captured T-6431] CLEAN: classes() and plan() build the parts map whole_green judges a class by; they are scheduling in the shared() closure but feed the judging, so a change there can move a verdict without moving a digest (T-5093 review) (f-91b58c38 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-5098 [PERFORMANCE M, planned, 1 steps] One verb flags reach only the classes that parsed that verb
- T-5101 [PERFORMANCE M, planned, 2 steps] A non-hub module linked tests narrow by changed function too
- T-5104 [FEATURE M, planned, 2 steps] The narrowed selection is replayed over a month of red merges
- decision 2026-11-23: T-6160's train gate runs merged-tree dependents by a ranked time budget (patches a changed symbol > names one > reads a changed data/web file > name…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_check_progress.py, plugin/tests/test_train_cut_gate.py, plugin/tests/test_train_flaky.py
## Preflight
Changed in scope since this was planned (2026-11-19): plugin/tests/run.py; re-ground the plan against them before editing
## Measurements
class digests moved by a run.py scheduling-only edit: every class (base shared() counted all .py beside run.py whole, ~1600 test classes by grep) → 0 (EditsMoveDigests)
## Lessons
- A digest must name what the class reads: whole-file inputs over-count, so one scheduling edit reran every class; count the defs the bootstrap and judging call instead
## Files touched
- plugin/tests/run.py
- plugin/tests/test_run_shared_reads.py
- plugin/tests/test_run_cache.py
