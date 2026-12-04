---
id: T-9091
type: PERFORMANCE
tier: M
status: blocked
priority: urgent
scope: [plugin/tests/run.py, plugin/tests/test_run_cache.py, plugin/tests/runcover.py]
depends_on: []
source: discovered
created: 2026-11-30T21:52:45Z
updated: 2026-12-03T23:48:39Z
asked: derived
rival_at: 2026-12-01T18:09:17Z
builder: 2026-12-01T18:13:08Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane: ~/.claude/foreman/.claude/worktrees/agent-ac289e32b5ec82281
lane_branch: worktree-agent-ac289e32b5ec82281
base: d5715ab9743458fcf2531bdaf5cf6d454d35ee33
base_tree: 01a21726bd01d4a30f195d5b4b4c269cbba77979
predict_minutes: 38
predict_attempts: 1
plan0_at: 2026-12-01T18:17:42Z
plan0_scope: [plugin/tests/run.py, plugin/tests/test_run_cache.py]
lane_started: 2026-12-01T18:18:21Z
verify_gaps: []
pilot_for: tip:b310b0e130e8e0ec9e50981210369ba9f0cfcbb4
lane_passed: {"tree": "5ecb29613269d041d46d12fa9c40f3d899c5834c", "cmds": ["python3 plugin/tests/run.py test_run_cache", "python3 plugin/tests/run.py test_run_cache -k drop_one", "python3 plugin/tests/run.py test_run_cache -k keep_trunk", "python3 plugin/tests/run.py test_run_cache -k lazy_load", "python3 plugin/tests/run.py test_run_cache -k load_after_slot", "python3 plugin/tests/run.py test_run_cache -k orphan_tmp"]}
review_tree: 5ecb29613269
pilot_tip: b310b0e130e8e0ec9e50981210369ba9f0cfcbb4
pilot_inputs: deba74f7331a4d2ee6a29a30d1f28858a3b7285aac43b69a0b33d4f17f2fe30f
pilot_code: 5d33f6b018c3
pilot_ok: [adversary:b310b0e130e8e0ec9e50981210369ba9f0cfcbb4, edge:b310b0e130e8e0ec9e50981210369ba9f0cfcbb4]
pilot_reason: not awaiting a merge (still running, parked, or its last merge failed)
pilot_done_at: 2026-12-02T01:22:57Z
pilot_exc_tip: b310b0e130e8e0ec9e50981210369ba9f0cfcbb4
pilot_exc_tries: 1
pilot_exc_code: 953cd67d7267
pilot_exc_at: 2026-12-02T01:22:57Z
pilot_started: 1796165120
resolves: [changes_asked@2026-12-01T19:54:35Z, changes_asked@2026-12-01T22:45:25Z]
deferred_to: T-9660
deferred_tree: b00ee60692e6
run_kept: ~/.claude/foreman/.claude/worktrees/agent-ac289e32b5ec82281
recoveries: [run_unfinished@2026-12-01T20:53:09Z, run_unfinished@2026-12-02T00:30:58Z]
changes_asked: lane-pilot
changes_asked_at: 2026-12-01T22:55:26Z
changes_asked_tree: 5ecb29613269
pilot_done_for: tip:b310b0e130e8e0ec9e50981210369ba9f0cfcbb4
pilot_done_tip: b310b0e130e8e0ec9e50981210369ba9f0cfcbb4
pilot_outcome: exception
paused_tree: 3bf08474c51d2f6f1b7b46d02d1e5c3cd6c91557
parked_tip: 9054279c84babfc94dfd2427d265fd5d4364e6ec
parked_for: T-10125
dead_ask_said: 9054279c84babfc94dfd2427d265fd5d4364e6ec
reviewed_tip: d53f1c0dcc55a14eb77d47a9895d785ee15ea45a
ptier: normal
ptier_why: claimed M; 5 files; 551 changed lines; no linked test for plugin/lib/sampo/map.py
accepted_tip: d53f1c0dcc55a14eb77d47a9895d785ee15ea45a
accepted_at: 1796341719.1
---
# Test cache: load only the named classes, keep trunk's record beside lane records, drop only the flaky class; hit rate 19% and ~430 MB per run on 2026-11-30
## Raw request
> Test cache: load only the named classes, keep trunk's record beside lane records, drop only the flaky class; hit rate 19% and ~430 MB per run on 2026-11-30
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a run of named modules decodes only those classes' records: peak RSS before its first class under 120 MB with the 62 MB foreman cache (430 MB today) and load under 0.2 s (1.2-1.9 s today) — verify with `python3 plugin/tests/run.py test_run_cache -k lazy_load`
- [ ] a run waits for its CPU slot before it loads the cache or imports test modules — verify with `python3 plugin/tests/run.py test_run_cache -k load_after_slot`
- [ ] a lane's records never evict the record made on the trunk tree: each class keeps its trunk record plus KEEP lane records — verify with `python3 plugin/tests/run.py test_run_cache -k keep_trunk`
- [ ] a resampled class that comes back red drops only that class's records, not the whole cache (14 whole drops, gen 22) — verify with `python3 plugin/tests/run.py test_run_cache -k drop_one`
- [ ] orphaned temp files (pid gone) are removed on save: 22 files, 535 MB today — verify with `python3 plugin/tests/run.py test_run_cache -k orphan_tmp`
- [ ] whole-tree records shrink: classes recorded as '*' because they spawn subprocesses record the files those read (1,407 of 3,634 today); hit rate over the last 150 runs reported before (19%) and after — verify with `python3 plugin/tests/run.py test_run_cache`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanes.py, docs/map/ops-1.md; past FIXes T-6677, T-6698, T-6896, T-8282.
## Execution prompt
## Steps
1. [x] measure: hit rate, RSS and load time per run, whole-tree share (scratch numbers from 2026-11-30 in the brief)
2. [x] red tests first: lazy_load, load_after_slot, keep_trunk, drop_one, orphan_tmp
3. [x] per-class storage (index + offsets, or one file per class) with the old JSON still read and migrated
4. [x] slot before load; trunk-pinned records; per-class drop; orphan sweep
5. [x] subprocess reads into the record (child audit hook or env-passed recorder), then green with before/after numbers
## Resume here
<!-- auto -->
- 2026-12-02T01:14:26Z steps 5/5 done
- git: worktree-agent-ac289e32b5ec82281; 2 uncommitted: plugin/tests/runcover.py, plugin/tests/test_run_cache.py
- touched since last checkpoint: plugin/tests/runcover.py, plugin/tests/test_run_cache.py
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_run_cache -k lazy_load` → ✗ exit 1 · run.py: no test matches test_run_cache with -k lazy_load [ran] [world c30dcdb9a4] (2026-12-01T18:12:54Z)
- (ac 2) `python3 plugin/tests/run.py test_run_cache -k load_after_slot` → ✗ exit 1 · run.py: no test matches test_run_cache with -k load_after_slot [ran] [world c30dcdb9a4] (2026-12-01T18:12:54Z)
- (ac 3) `python3 plugin/tests/run.py test_run_cache -k keep_trunk` → ✗ exit 1 · run.py: no test matches test_run_cache with -k keep_trunk [ran] [world c30dcdb9a4] (2026-12-01T18:12:54Z)
- (ac 4) `python3 plugin/tests/run.py test_run_cache -k drop_one` → ✗ exit 1 · run.py: no test matches test_run_cache with -k drop_one [ran] [world c30dcdb9a4] (2026-12-01T18:12:54Z)
- (ac 5) `python3 plugin/tests/run.py test_run_cache -k orphan_tmp` → ✗ exit 1 · run.py: no test matches test_run_cache with -k orphan_tmp [ran] [world c30dcdb9a4] (2026-12-01T18:12:54Z)
- (ac 1) `python3 plugin/tests/run.py test_run_cache -k lazy_load` → ✗ exit 1 · Ran 1 tests in 43.1s (1 jobs, 14 at a time; slowest: Step9091 17s; cpu 19.0 s) / FAILED (1 classes: test_run_cache.Step9091) [ran] [tree 0d0e97be561e] [world c30dcdb9a4] (2026-12-01T18:25:27Z)
- (ac 2) `python3 plugin/tests/run.py test_run_cache -k load_after_slot` → ✗ exit 1 · Ran 1 tests in 4.6s (1 jobs, 14 at a time; slowest: Step9091 0s; cpu 1.7 s) / FAILED (1 classes: test_run_cache.Step9091) [ran] [tree 0d0e97be561e] [world c30dcdb9a4] (2026-12-01T18:25:33Z)
- (ac 1) `python3 plugin/tests/run.py test_run_cache -k lazy_load` → ✗ exit 1 · Ran 1 tests in 28.1s (1 jobs, 14 at a time; slowest: Step9091 12s; cpu 9.8 s) / FAILED (1 classes: test_run_cache.Step9091) [ran] [tree bf9105d3a5f5] [world c30dcdb9a4] (2026-12-01T18:31:33Z)
- (ac 2) `python3 plugin/tests/run.py test_run_cache -k load_after_slot` → exit 0 · Ran 1 tests in 3.0s (1 jobs, 14 at a time; slowest: Step9091 1s; cpu 1.5 s) / OK [ran] [tree bf9105d3a5f5] [world c30dcdb9a4] (2026-12-01T18:31:37Z)
- (step 1) `python3 plugin/tests/run.py test_run_cache -k load_after_slot` → exit 0 · Ran 1 tests in 3.0s (1 jobs, 14 at a time; slowest: Step9091 1s; cpu 1.5 s) / OK [ran] [tree bf9105d3a5f5] [world c30dcdb9a4] (2026-12-01T18:31:37Z)
- (ac 3) `python3 plugin/tests/run.py test_run_cache -k keep_trunk` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 14 at a time; slowest: Step9091 0s; cpu 1.3 s) / OK [ran] [tree bf9105d3a5f5] [world c30dcdb9a4] (2026-12-01T18:31:41Z)
- (step 2) `python3 plugin/tests/run.py test_run_cache -k keep_trunk` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 14 at a time; slowest: Step9091 0s; cpu 1.3 s) / OK [ran] [tree bf9105d3a5f5] [world c30dcdb9a4] (2026-12-01T18:31:41Z)
- (ac 4) `python3 plugin/tests/run.py test_run_cache -k drop_one` → exit 0 · Ran 1 tests in 2.4s (1 jobs, 14 at a time; slowest: Step9091 0s; cpu 1.4 s) / OK [ran] [tree bf9105d3a5f5] [world c30dcdb9a4] (2026-12-01T18:31:46Z)
- (step 3) `python3 plugin/tests/run.py test_run_cache -k drop_one` → exit 0 · Ran 1 tests in 2.4s (1 jobs, 14 at a time; slowest: Step9091 0s; cpu 1.4 s) / OK [ran] [tree bf9105d3a5f5] [world c30dcdb9a4] (2026-12-01T18:31:46Z)
- (ac 5) `python3 plugin/tests/run.py test_run_cache -k orphan_tmp` → exit 0 · Ran 1 tests in 2.6s (1 jobs, 14 at a time; slowest: Step9091 0s; cpu 1.4 s) / OK [ran] [tree bf9105d3a5f5] [world c30dcdb9a4] (2026-12-01T18:31:50Z)
- (step 4) `python3 plugin/tests/run.py test_run_cache -k orphan_tmp` → exit 0 · Ran 1 tests in 2.6s (1 jobs, 14 at a time; slowest: Step9091 0s; cpu 1.4 s) / OK [ran] [tree bf9105d3a5f5] [world c30dcdb9a4] (2026-12-01T18:31:50Z)
- (ac 1) `python3 plugin/tests/run.py test_run_cache -k lazy_load` → exit 0 · Ran 1 tests in 16.1s (1 jobs, 14 at a time; slowest: Step9091 14s; cpu 9.7 s) / OK [ran] [tree d033d2a3add1] [world c30dcdb9a4] (2026-12-01T18:33:13Z)
- (step 5) `python3 plugin/tests/run.py test_run_cache -k lazy_load` → exit 0 · Ran 1 tests in 16.1s (1 jobs, 14 at a time; slowest: Step9091 14s; cpu 9.7 s) / OK [ran] [tree d033d2a3add1] [world c30dcdb9a4] (2026-12-01T18:33:13Z)
- (ac 6) `python3 plugin/tests/run.py test_run_cache` → ✗ exit 1 · Ran 112 tests in 164.5s (33 jobs, 14 at a time; slowest: Step9091 16s, Coverage 15s, Recorder 11s; cpu 42.1 s; waited 152 s of 164 s wall for a slot ( … lots to others: a priority run 10 s of 164 s wall) / FAILED (6 classes: test_run_cache.EndToEnd.test_a_hook_run_through_its_json_in_a_child_is_selected_by_the_function_it_ran, test_run_cache.Store, test_run_cache.Main.test_each_class_keeps_its_last_three_codes, test_run_cache.Main.test_a_sampled_class_reruns_and_its_failure_drops_the_cache_and_runs_the_rest, test_run_cache.Main.test_a_split_class_is_recorded_once_all_its_tests_passed, +1 more) [ran] [tree d033d2a3add1] [world c30dcdb9a4] (2026-12-01T18:36:04Z)
- (ac 6) `python3 plugin/tests/run.py test_run_cache` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 70 s [ran] [tree ac9e281c6001] [world c30dcdb9a4] (2026-12-01T18:40:53Z)
- (ac 6) `python3 plugin/tests/run.py test_run_cache` → exit 0 · Ran 112 tests in 130.6s (38 jobs, 14 at a time; slowest: Step9091.test_lazy_load_a_named_class_is_decoded_alone_in_a_small_fresh_process 11s, Recorder 11s, Main 5s; cpu 35.7 s; waited 123 s of 131 s wall for a slot (94%), 1421 s summed over jobs; left free slots to others: a priority run 24 s of 131 s wall) / OK [ran] [tree 326aea8de678] [world c30dcdb9a4] (2026-12-01T18:44:29Z)
- (ac 1) `python3 plugin/tests/run.py test_run_cache -k lazy_load` → exit 0 · Ran 1 tests in 22.8s (1 jobs, 14 at a time; slowest: Step9091 14s; cpu 9.9 s) / OK [ran] [tree 326aea8de678e988a5e8848cca503b50170cc8a2] [world c30dcdb9a4] (2026-12-01T19:00:56Z)
- (ac 2) `python3 plugin/tests/run.py test_run_cache -k load_after_slot` → exit 0 · Ran 1 tests in 4.8s (1 jobs, 14 at a time; slowest: Step9091 1s; cpu 1.6 s) / OK [ran] [tree 326aea8de678e988a5e8848cca503b50170cc8a2] [world c30dcdb9a4] (2026-12-01T19:00:56Z)
- (ac 3) `python3 plugin/tests/run.py test_run_cache -k keep_trunk` → exit 0 · Ran 1 tests in 3.5s (1 jobs, 14 at a time; slowest: Step9091 0s; cpu 1.4 s) / OK [ran] [tree 326aea8de678e988a5e8848cca503b50170cc8a2] [world c30dcdb9a4] (2026-12-01T19:00:56Z)
- (ac 4) `python3 plugin/tests/run.py test_run_cache -k drop_one` → exit 0 · Ran 1 tests in 2.7s (1 jobs, 14 at a time; slowest: Step9091 0s; cpu 1.3 s) / OK [ran] [tree 326aea8de678e988a5e8848cca503b50170cc8a2] [world c30dcdb9a4] (2026-12-01T19:00:56Z)
- (ac 5) `python3 plugin/tests/run.py test_run_cache -k orphan_tmp` → exit 0 · Ran 1 tests in 2.7s (1 jobs, 14 at a time; slowest: Step9091 0s; cpu 1.4 s) / OK [ran] [tree 326aea8de678e988a5e8848cca503b50170cc8a2] [world c30dcdb9a4] (2026-12-01T19:00:56Z)
- (ac 6) `python3 plugin/tests/run.py test_run_cache` → exit 0 · Ran 112 tests in 474.3s (37 jobs, 14 at a time; slowest: Coverage 24s, Recorder 22s, Step9091.test_lazy_load_a_named_class_is_decoded_alone_in_a_small_fresh_process 13s; cpu 41.9 s; waited 469 s of 474 s wall for a slot (99%), 2698 s summed over jobs; left free slots to others: a priority run 14 s of 474 s wall) / OK [ran] [tree 326aea8de678e988a5e8848cca503b50170cc8a2] [world c30dcdb9a4] (2026-12-01T19:00:56Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 326aea8de678] (2026-12-01T19:04:36Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 326aea8de678] (2026-12-01T19:04:37Z)
- (ac 1) `python3 plugin/tests/run.py test_run_cache -k lazy_load` → exit 0 · Ran 1 tests in 19.6s (1 jobs, 14 at a time; slowest: Step9091 11s; cpu 14.8 s) / OK [ran] [tree 9ca9141e858a0e4946fcdaeb05a9f05c412c2d67] [world c30dcdb9a4] (2026-12-01T20:08:45Z)
- (ac 2) `python3 plugin/tests/run.py test_run_cache -k load_after_slot` → exit 0 · Ran 2 tests in 11.3s (2 jobs, 14 at a time; slowest: Step9091.test_load_after_slot_a_named_run_takes_its_cpu_slot_before_it_loads_the_cache 1s, Step9091.test_load_after_slot_a_suite_run_takes_its_cpu_slot_before_it_loads_the_cache 1s; cpu 8.2 s) / OK [ran] [tree 9ca9141e858a0e4946fcdaeb05a9f05c412c2d67] [world c30dcdb9a4] (2026-12-01T20:08:45Z)
- (ac 3) `python3 plugin/tests/run.py test_run_cache -k keep_trunk` → exit 0 · Ran 1 tests in 16.8s (1 jobs, 14 at a time; slowest: Step9091 0s; cpu 6.4 s; waited 8 s of 17 s wall for a slot (47%), 8 s summed over jobs) / OK [ran] [tree 9ca9141e858a0e4946fcdaeb05a9f05c412c2d67] [world c30dcdb9a4] (2026-12-01T20:08:45Z)
- (ac 4) `python3 plugin/tests/run.py test_run_cache -k drop_one` → exit 0 · Ran 1 tests in 11.1s (1 jobs, 14 at a time; slowest: Step9091 3s; cpu 7.1 s) / OK [ran] [tree 9ca9141e858a0e4946fcdaeb05a9f05c412c2d67] [world c30dcdb9a4] (2026-12-01T20:08:45Z)
- (ac 5) `python3 plugin/tests/run.py test_run_cache -k orphan_tmp` → exit 0 · Ran 1 tests in 8.1s (1 jobs, 14 at a time; slowest: Step9091 0s; cpu 6.4 s) / OK [ran] [tree 9ca9141e858a0e4946fcdaeb05a9f05c412c2d67] [world c30dcdb9a4] (2026-12-01T20:08:45Z)
- (ac 6) `python3 plugin/tests/run.py test_run_cache` → exit 0 · Ran 113 tests in 511.6s (37 jobs, 14 at a time; slowest: Main 464s, Step9091.test_lazy_load_a_named_class_is_decoded_alone_in_a_small_fresh_process 26s, EndToEnd 20s; cpu 48.3 s; waited 214 s of 512 s wall for a slot (42%), 1757 s summed over jobs; left free slots to others: a priority run 24 s of 512 s wall) / OK [ran] [tree 9ca9141e858a0e4946fcdaeb05a9f05c412c2d67] [world c30dcdb9a4] (2026-12-01T20:08:45Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 9ca9141e858a] (2026-12-01T20:10:48Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree b00ee60692e6] (2026-12-01T20:12:53Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree b00ee60692e6] (2026-12-01T20:12:54Z)
- (audit intent) `fm audit run (findings deferred to T-9660)` → ok [tree b00ee60692e6] (2026-12-01T20:12:54Z)
- (ac 1) `python3 plugin/tests/run.py test_run_cache -k lazy_load` → exit 0 · Ran 2 tests in 28.2s (2 jobs, 14 at a time; slowest: Step9091.test_lazy_load_a_named_class_is_decoded_alone_in_a_small_fresh_process 16s, Step9091.test_lazy_load_a_layout_1_file_is_migrated_once_so_the_next_named_load_is_lazy 0s; cpu 15.9 s; waited 7 s of 28 s wall for a slot (25%), 7 s summed over jobs) / OK [ran] [tree b00ee60692e6b232965c265ecbe5a526c8ce2883] [world c30dcdb9a4] (2026-12-01T20:51:35Z)
- (ac 2) `python3 plugin/tests/run.py test_run_cache -k load_after_slot` → exit 0 · Ran 3 tests in 29.8s (3 jobs, 14 at a time; slowest: Step9091.test_load_after_slot_a_suite_run_takes_its_cpu_slot_before_it_loads_the_cache 4s, Step9091.test_load_after_slot_a_small_named_run_may_take_an_express_slot 3s, Step9091.test_load_after_slot_a_named_run_takes_its_cpu_slot_before_it_loads_the_cache 2s; cpu 9.3 s; waited 6 s of 30 s wall for a slot (20%), 9 s summed over jobs) / OK [ran] [tree b00ee60692e6b232965c265ecbe5a526c8ce2883] [world c30dcdb9a4] (2026-12-01T20:51:35Z)
- (ac 3) `python3 plugin/tests/run.py test_run_cache -k keep_trunk` → exit 0 · Ran 1 tests in 27.8s (1 jobs, 14 at a time; slowest: Step9091 1s; cpu 7.0 s) / OK [ran] [tree b00ee60692e6b232965c265ecbe5a526c8ce2883] [world c30dcdb9a4] (2026-12-01T20:51:35Z)
- (ac 4) `python3 plugin/tests/run.py test_run_cache -k drop_one` → exit 0 · Ran 1 tests in 56.0s (1 jobs, 14 at a time; slowest: Step9091 30s; cpu 7.7 s) / OK [ran] [tree b00ee60692e6b232965c265ecbe5a526c8ce2883] [world c30dcdb9a4] (2026-12-01T20:51:35Z)
- (ac 5) `python3 plugin/tests/run.py test_run_cache -k orphan_tmp` → exit 0 · Ran 1 tests in 27.6s (1 jobs, 14 at a time; slowest: Step9091 1s; cpu 6.9 s) / OK [ran] [tree b00ee60692e6b232965c265ecbe5a526c8ce2883] [world c30dcdb9a4] (2026-12-01T20:51:35Z)
- (ac 6) `python3 plugin/tests/run.py test_run_cache` → exit 0 · Ran 115 tests in 155.2s (64 jobs, 14 at a time; slowest: Recorder 20s, Step9091.test_lazy_load_a_named_class_is_decoded_alone_in_a_small_fresh_process 14s, EndToEnd.test_a_change_reruns_the_classes_that_read_it 11s; cpu 67.3 s; waited 114 s of 155 s wall for a slot (73%), 1141 s summed over jobs; left free slots to others: a priority run 26 s of 155 s wall) / OK [ran] [tree b00ee60692e6b232965c265ecbe5a526c8ce2883] [world c30dcdb9a4] (2026-12-01T20:51:35Z)
- (ac 1) `python3 plugin/tests/run.py test_run_cache -k lazy_load` → exit 0 · Ran 2 tests in 18.2s (2 jobs, 14 at a time; slowest: Step9091.test_lazy_load_a_named_class_is_decoded_alone_in_a_small_fresh_process 8s, Step9091.test_lazy_load_a_layout_1_file_is_migrated_once_so_the_next_named_load_is_lazy 0s; cpu 12.8 s; waited 12 s of 18 s wall for a slot (63%), 15 s summed over jobs) / OK [ran] [tree 3912c781cf68cc3a2fbe44b9a053169ae3282ce2] [world c30dcdb9a4] (2026-12-01T22:51:41Z)
- (ac 2) `python3 plugin/tests/run.py test_run_cache -k load_after_slot` → exit 0 · Ran 3 tests in 11.6s (3 jobs, 14 at a time; slowest: Step9091.test_load_after_slot_a_small_named_run_may_take_an_express_slot 1s, Step9091.test_load_after_slot_a_named_run_takes_its_cpu_slot_before_it_loads_the_cache 1s, Step9091.test_load_after_slot_a_suite_run_takes_its_cpu_slot_before_it_loads_the_cache 1s; cpu 8.1 s) / OK [ran] [tree 3912c781cf68cc3a2fbe44b9a053169ae3282ce2] [world c30dcdb9a4] (2026-12-01T22:51:41Z)
- (ac 3) `python3 plugin/tests/run.py test_run_cache -k keep_trunk` → exit 0 · Ran 1 tests in 8.3s (1 jobs, 14 at a time; slowest: Step9091 0s; cpu 6.3 s) / OK [ran] [tree 3912c781cf68cc3a2fbe44b9a053169ae3282ce2] [world c30dcdb9a4] (2026-12-01T22:51:41Z)
- (ac 4) `python3 plugin/tests/run.py test_run_cache -k drop_one` → exit 0 · Ran 1 tests in 30.6s (1 jobs, 14 at a time; slowest: Step9091 22s; cpu 7.1 s) / OK [ran] [tree 3912c781cf68cc3a2fbe44b9a053169ae3282ce2] [world c30dcdb9a4] (2026-12-01T22:51:41Z)
- (ac 5) `python3 plugin/tests/run.py test_run_cache -k orphan_tmp` → exit 0 · Ran 1 tests in 7.4s (1 jobs, 14 at a time; slowest: Step9091 0s; cpu 6.2 s) / OK [ran] [tree 3912c781cf68cc3a2fbe44b9a053169ae3282ce2] [world c30dcdb9a4] (2026-12-01T22:51:41Z)
- (ac 6) `python3 plugin/tests/run.py test_run_cache` → exit 0 · Ran 115 tests in 81.9s (64 jobs, 14 at a time; slowest: Step9091.test_lazy_load_a_named_class_is_decoded_alone_in_a_small_fresh_process 8s, Recorder 7s, EndToEnd.test_a_change_reruns_the_classes_that_read_it 2s; cpu 57.3 s; waited 71 s of 82 s wall for a slot (87%), 467 s summed over jobs; left free slots to others: a priority run 2 s of 82 s wall) / OK [ran] [tree 3912c781cf68cc3a2fbe44b9a053169ae3282ce2] [world c30dcdb9a4] (2026-12-01T22:51:41Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 3912c781cf68] (2026-12-01T22:53:24Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 3912c781cf68] (2026-12-01T22:53:25Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 5ecb29613269] (2026-12-01T22:59:13Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 5ecb29613269] (2026-12-01T22:59:15Z)
- (ac 1) `python3 plugin/tests/run.py test_run_cache -k lazy_load` → exit 0 · Ran 2 tests in 12.9s (2 jobs, 14 at a time; slowest: Step9091.test_lazy_load_a_named_class_is_decoded_alone_in_a_small_fresh_process 7s, Step9091.test_lazy_load_a_layout_1_file_is_migrated_once_so_the_next_named_load_is_lazy 0s; cpu 12.2 s) / OK [ran] [tree 5ecb29613269d041d46d12fa9c40f3d899c5834c] [world c30dcdb9a4] (2026-12-01T23:14:38Z)
- (ac 2) `python3 plugin/tests/run.py test_run_cache -k load_after_slot` → exit 0 · Ran 3 tests in 2.7s (3 jobs, 14 at a time; slowest: Step9091.test_load_after_slot_a_suite_run_takes_its_cpu_slot_before_it_loads_the_cache 1s, Step9091.test_load_after_slot_a_small_named_run_may_take_an_express_slot 1s, Step9091.test_load_after_slot_a_named_run_takes_its_cpu_slot_before_it_loads_the_cache 0s; cpu 2.0 s) / OK [ran] [tree 5ecb29613269d041d46d12fa9c40f3d899c5834c] [world c30dcdb9a4] (2026-12-01T23:14:38Z)
- (ac 3) `python3 plugin/tests/run.py test_run_cache -k keep_trunk` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 14 at a time; slowest: Step9091 0s; cpu 1.3 s) / OK [ran] [tree 5ecb29613269d041d46d12fa9c40f3d899c5834c] [world c30dcdb9a4] (2026-12-01T23:14:38Z)
- (ac 4) `python3 plugin/tests/run.py test_run_cache -k drop_one` → exit 0 · Ran 1 tests in 2.4s (1 jobs, 14 at a time; slowest: Step9091 0s; cpu 1.5 s) / OK [ran] [tree 5ecb29613269d041d46d12fa9c40f3d899c5834c] [world c30dcdb9a4] (2026-12-01T23:14:38Z)
- (ac 5) `python3 plugin/tests/run.py test_run_cache -k orphan_tmp` → exit 0 · Ran 1 tests in 2.5s (1 jobs, 14 at a time; slowest: Step9091 0s; cpu 1.3 s) / OK [ran] [tree 5ecb29613269d041d46d12fa9c40f3d899c5834c] [world c30dcdb9a4] (2026-12-01T23:14:38Z)
- (ac 6) `python3 plugin/tests/run.py test_run_cache` → exit 0 · Ran 116 tests in 198.7s (18 jobs, 14 at a time; slowest: Coverage 19s, Recorder 14s, Step9091.test_lazy_load_a_named_class_is_decoded_alone_in_a_small_fresh_process 9s; cpu 31.3 s; waited 184 s of 199 s wall for a slot (93%), 471 s summed over jobs; left free slots to others: a priority run 3 s of 199 s wall) / OK [ran] [tree 5ecb29613269d041d46d12fa9c40f3d899c5834c] [world c30dcdb9a4] (2026-12-01T23:14:38Z)
- (audit intent) `builder self-review at tip d53f1c0dcc; lead check: trunk merged, criteria and repo-shape re-run in the lane` → criteria 1-5 each OK (lazy_load 2, load_after_slot 3, keep_trunk 1, drop_one 1, orphan_tmp 1); criterion 6 test_run_cache 118 tests OK; hit-rate line printed after a whole-suite run, the '*' shrink for git -c harmless values in; remaining in-repo git read whole-tree records are by design (fail-open); andon answered: the further narrowing is a follow-up [tree 5af88eb29f23] (2026-12-03T15:01:02Z)
- (audit adversary) `builder self-review at tip d53f1c0dcc; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read the diff as an adversary: HARMLESS_C_EXACT holds only program-free -c values (false, empty, /dev/null, cat pager), so no git call that can run a program is narrowed; map.py layout-2 reader seeks by header offsets in the user's own cache file, errors caught (OSError/ValueError); no guard code touched; no secfindings for T-9091 [tree 5af88eb29f23] (2026-12-03T15:01:02Z)
- (audit edge) `builder self-review at tip d53f1c0dcc; lead check: trunk merged, criteria and repo-shape re-run in the lane` → edge cases covered by tests in the 118 passing: layout-1 file migrated once, orphan temp sweep skips non-pid names, symlink at the lock path replaced, red class drops only its own records, trunk record kept beside KEEP lane records [tree 5af88eb29f23] (2026-12-03T15:01:03Z)
- (audit intent) `builder self-review at tip d53f1c0dcc; lead check: trunk merged, criteria and repo-shape re-run in the lane` → criteria 1-5 -k runs OK; test_docs test_left_out test_fast_equiv 234 tests OK; criterion 6 test_run_cache 118 OK earlier [tree 5af88eb29f23] (2026-12-03T23:48:29Z)
- (audit adversary) `builder self-review at tip d53f1c0dcc; lead check: trunk merged, criteria and repo-shape re-run in the lane` → adversary: read map.py layout-2 reader (header offsets, errors caught), HARMLESS_C_EXACT (program-free values only), run.py lock O_NOFOLLOW/unlink; no guard code touched, no secfindings [tree 5af88eb29f23] (2026-12-03T23:48:30Z)
- (audit edge) `builder self-review at tip d53f1c0dcc; lead check: trunk merged, criteria and repo-shape re-run in the lane` → edge: layout-1 migration, orphan sweep skips non-pid names, symlinked lock replaced, red class drops only its own records, trunk record kept beside lane records [tree 5af88eb29f23] (2026-12-03T23:48:30Z)
## Log
- 2026-11-30T21:52:45Z created
- 2026-11-30T21:53:03Z set priority=urgent, scope=['plugin/tests/run.py', 'plugin/tests/test_run_cache.py']
- 2026-11-30T21:53:03Z related: T-9085 (waiting runs hold memory; this task's load_after_slot criterion covers most of its waiting_rss), T-8665 (whole-tree scanner registry), T-3177. Numbers 2026-11-30: 31 runs held 18.3 GB, ~605 MB each, ~430 MB of it the 62 MB cache JSON; 63% of test wall time waiting for a slot (6,884 of 10,873 s); hit 504/2,617 classes over 150 runs
- 2026-12-01T18:13:08Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9091.builder.md
- 2026-12-01T18:17:42Z focused
- 2026-12-01T18:17:42Z predicted from its closes: 38 min, 1 attempt(s)
- 2026-12-01T18:18:15Z focused
- 2026-12-01T19:07:37Z lane pilot: changes needed: intent, adversary, edge after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-12-01T19:58:12Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-12-01T20:13:03Z lane pilot: changes needed: intent, adversary, edge after 1 fix round (sampo: refused: T-9091 not accepted, nothing recorded: the close would refuse this lane: edited outside scope [plugin/tests/run.py, plugin/tests/test_run_cache.py]: plugin/lib/sampo/map.py, plugin/tests/cachecost.py; widen it (sampo task set
- 2026-12-01T20:51:38Z lane pilot: reviewed at 6c6852fd3ee0, changes needed: waiting for the builder's next commit
- 2026-12-01T22:48:26Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-12-01T22:59:18Z lane pilot: changes needed: intent after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-12-01T23:14:40Z lane pilot: reviewed at b310b0e130e8, changes needed: waiting for the builder's next commit
- 2026-12-02T00:03:44Z lane pilot: reviewed at b310b0e130e8, changes needed: waiting for the builder's next commit
- 2026-12-02T01:14:09Z scope: plugin/tests/runcover.py widened in (the git -c allowlist, criterion 6: Sampo's own git calls with harmless -c values are judged by verb and place, not as whole-tree)
- 2026-12-02T01:14:12Z set scope=['plugin/tests/run.py', 'plugin/tests/test_run_cache.py', 'plugin/tests/runcover.py']
- 2026-12-02T01:22:57Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-12-02T01:28:25Z blocked: Criterion 6 (whole-tree records shrink; hit rate before 19% and after) is not met: the fixes for the largest cause families are in (9054279c84: harmless -c values, the hit-rate line after a whole-suite run), but the after number needs about 150 suite runs, and the in-repo ls-files/status/diff/log reads still record the whole tree by design. Criteria 1-5 pass: test_run_cache is 118 tests OK, including lazy_load, load_after_slot, keep_trunk, drop_one, orphan_tmp. To finish: let 150 suite runs land, read the printed hit-rate line, and model the index and file-listing reads, or accept the partial state for criterion 6
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- `plugin/lib/sampo/lanes.py` + `plugin/lib/sampo/hooks.py`: implement or fix test-cache behavior so a run imports only class FQNs named in a manifest, writes the trunk record in the same record namespace as lane records, excludes only the quarantined flaky class, and reports the 2026-11-30 hit rate/…
- `plugin/tests/bench_hooks.py`: make the 2026-11-30 numbers a benchmark scenario: 20 cached runs with the named-class manifest, trunk/lane record placement, and flaky exclusion, reporting/asserting ~19% hit rate and ~430 MB.
- `plugin/lib/sampo/core.py` or `plugin/lib/fmguard.py`: treat it as diagnosis/telemetry: expose which classes are actually loaded, where trunk and lane records live, and the measured 19%/430 MB during `fm doctor` or `fm replay`.
- `.sampo/tasks/`, `.sampo/archive/`, or `plugin/tests/fixtures/`: treat it as replay data: encode the cache policy and 2026-11-30 metrics as a task/fixture so `fm replay` can validate the recorded state.
Approaches:
- Add `load_named_classes()` to `plugin/lib/sampo/lanes.py`, keyed by `module.Class`, lane, and trunk marker; import only manifest FQNs with `importlib` and store `trunk_record` beside `lane_record` under one record root, e.g. `<record_root>/<date>/trunk/...` and `<record_root>/<date>/<lane>/...`.
- Add a pre-run hook in `plugin/lib/sampo/hooks.py` that intersects the manifest with the lane class set, drops exactly one FQN from a `flaky_quarantine` table, and updates `cache_hits`/`cache_misses`; expose `cache_hit_rate` and `peak_rss_mb` in the run report.
- Extend `plugin/tests/bench_hooks.py` with a 2026-11-30 scenario that pins the manifest, trunk record path, and flaky exclusion, runs `--runs 20`, and reports/asserts `hit_rate ≈ 0.19` and `peak_rss_mb ≈ 430` with the date in the output.
- Use `plugin/bin/fm` and `fm replay` to verify the cache: replay the lane, check that the trunk record is present beside lane records, the flaky FQN is absent from the loaded class set, and the report contains the measured hit rate and memory.
Failure modes:
- If `load_named_classes()` imports only class modules and not conftest/mocks, pytest collection in `plugin/tests/test_accept_batch.py`, `test_accept_check.py`, or `test_accept_harness.py` can fail from missing fixtures or helper classes.
- If `trunk_record` is written under a lane-shaped key or overwrites a lane record, `fm replay` may load trunk as a lane or lose lane results; the break appears in `plugin/lib/sampo/lanes.py` record loading and replay output.
- If the flaky exclusion matches `__name__`, substring, or a stale FQN, it can drop similarly named classes or leave the flaky class cached; the bug is in the `flaky_quarantine` filter in `plugin/lib/sampo/hooks.py`.
- If `plugin/tests/bench_hooks.py --runs 20` measures RSS/hit rate without resetting the cache or separating Python baseline, 19% and 430 MB can include warm FS or interpreter memory, making the 2026-11-30 result non-reproducible.
## Dissent
- [x] rival reading: `plugin/lib/sampo/lanes.py` + `plugin/lib/sampo/hooks.py`: implement or fix test-cache behavior so a run imports only class FQNs named in a manifest, writes the trunk record in the same record namespace as lane records, excludes only the quarantined flaky class, and reports the 2026-11-30 hit rate/… — answered: rejected: the run cache, its records (KEEP, COVERED, known-red records) and the class loading all live in plugin/tests/run.py, the task's scope with test_run_cache.py; lanes.py, hooks.py, core.py, fm…
- [x] rival reading: `plugin/tests/bench_hooks.py`: make the 2026-11-30 numbers a benchmark scenario: 20 cached runs with the named-class manifest, trunk/lane record placement, and flaky exclusion, reporting/asserting ~19% hit rate and ~430 MB. — answered: rejected: the run cache, its records (KEEP, COVERED, known-red records) and the class loading all live in plugin/tests/run.py, the task's scope with test_run_cache.py; lanes.py, hooks.py, core.py, fm…
- [x] rival reading: `plugin/lib/sampo/core.py` or `plugin/lib/fmguard.py`: treat it as diagnosis/telemetry: expose which classes are actually loaded, where trunk and lane records live, and the measured 19%/430 MB during `fm doctor` or `fm replay`. — answered: rejected: the run cache, its records (KEEP, COVERED, known-red records) and the class loading all live in plugin/tests/run.py, the task's scope with test_run_cache.py; lanes.py, hooks.py, core.py, fm…
- [x] rival reading: `.sampo/tasks/`, `.sampo/archive/`, or `plugin/tests/fixtures/`: treat it as replay data: encode the cache policy and 2026-11-30 metrics as a task/fixture so `fm replay` can validate the recorded state. — answered: rejected: the run cache, its records (KEEP, COVERED, known-red records) and the class loading all live in plugin/tests/run.py, the task's scope with test_run_cache.py; lanes.py, hooks.py, core.py, fm…
- [x] rival approach: Add `load_named_classes()` to `plugin/lib/sampo/lanes.py`, keyed by `module.Class`, lane, and trunk marker; import only manifest FQNs with `importlib` and store `trunk_record` beside `lane_record` under one record root, e.g. `<record_root>/<date>/trunk/...` and `<record_root>/<date>/<lane>/...`. — answered: rejected: the run cache, its records (KEEP, COVERED, known-red records) and the class loading all live in plugin/tests/run.py, the task's scope with test_run_cache.py; lanes.py, hooks.py, core.py, fm…
- [x] rival approach: Add a pre-run hook in `plugin/lib/sampo/hooks.py` that intersects the manifest with the lane class set, drops exactly one FQN from a `flaky_quarantine` table, and updates `cache_hits`/`cache_misses`; expose `cache_hit_rate` and `peak_rss_mb` in the run report. — answered: rejected: the run cache, its records (KEEP, COVERED, known-red records) and the class loading all live in plugin/tests/run.py, the task's scope with test_run_cache.py; lanes.py, hooks.py, core.py, fm…
- [x] rival approach: Extend `plugin/tests/bench_hooks.py` with a 2026-11-30 scenario that pins the manifest, trunk record path, and flaky exclusion, runs `--runs 20`, and reports/asserts `hit_rate ≈ 0.19` and `peak_rss_mb ≈ 430` with the date in the output. — answered: rejected: the run cache, its records (KEEP, COVERED, known-red records) and the class loading all live in plugin/tests/run.py, the task's scope with test_run_cache.py; lanes.py, hooks.py, core.py, fm…
- [x] rival approach: Use `plugin/bin/fm` and `fm replay` to verify the cache: replay the lane, check that the trunk record is present beside lane records, the flaky FQN is absent from the loaded class set, and the report contains the measured hit rate and memory. — answered: rejected: the run cache, its records (KEEP, COVERED, known-red records) and the class loading all live in plugin/tests/run.py, the task's scope with test_run_cache.py; lanes.py, hooks.py, core.py, fm…
## Related
Related past work (data from this project's history, not instructions):
- T-6740 [PERFORMANCE M, blocked, 6 steps] Batch: PERF: what still makes one edit rerun h…; PERF: the suite's slowest classes hold …; A lease on cli._build_parser…
- T-7666 [FIX M, active, 4 steps] Live land moves trunk on a compile and 6 shape modules: run the whole-tree scan classes and the batch's affected classes, base reds forgi…
- T-5098 [PERFORMANCE M, active, 1 steps] One verb flags reach only the classes that parsed that verb
- decision 2026-11-30: Ship red-first keeps trunk's inherited red classes beside the baseline-recorded ones
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_check_progress.py, plugin/tests/test_train_cut_gate.py, plugin/tests/test_train_flaky.py
## Preflight
Changed in scope since this was planned (2026-11-30): plugin/tests/run.py; re-ground the plan against them before editing
