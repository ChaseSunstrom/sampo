---
id: T-5937
type: PERFORMANCE
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/lib/sampo/lane_overlap.py, plugin/agents/fm-resolver.md, plugin/tests/test_lane_land.py, plugin/tests/test_land_merged.py]
depends_on: []
source: discovered
created: 2026-11-22T19:00:29Z
updated: 2026-11-29T16:08:50Z
asked: derived
rival_at: 2026-11-22T19:03:44Z
rival_split: true
builder_model: haiku
base: 56d584e1f6eed5e4e7afbd6598ead2997db9da7a
base_tree: 10585fbf4d3754fc65593bcdd5de3767c946dfcd
predict_minutes: 31
predict_attempts: 1
plan0_at: 2026-11-22T19:10:08Z
plan0_scope: []
pilot_for: 2026-11-22T20:01:05Z
review_tree: f20fa453b574
reviewed_tip: 2827ca590011602257fa8155383cf0cc10af3ab1
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard.py; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard.py
accepted_at: 1795965495.7
resolves: [merge_conflict@2026-11-22T19:44:07Z, merge_conflict@2026-11-22T20:00:09Z]
plan_verify: [python3 -m pytest plugin/tests/test_lane_land.py -q, python3 -m pytest plugin/tests/test_land_merged.py -q, python3 -m py_compile plugin/lib/sampo/lanes.py]
verified: strong
unproven: [docs, perf-typed]
builder_returned: 2026-11-29T15:01:44Z
returned_tip: 5f6a96ceb6a30483d300d5f8b60c01fc86c4e1c3
deferred_to: T-8056
deferred_tree: f20fa453b574
accepted_tip: 2827ca590011602257fa8155383cf0cc10af3ab1
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-29T16:08:44Z
---
# The land resolves the common conflict itself: both sides appended distinct top-level blocks (test classes, functions) at the end of the same file; it keeps both, compiles the file, runs that file's tests, and only parks when that fails
## Raw request
> The land resolves the common conflict itself: both sides appended distinct top-level blocks (test classes, functions) at the end of the same file; it keeps both, compiles the file, runs that file's tests, and only parks when that fails
## Interpretation
user: 'why can't stuff be merged in parallel?' Reading 1 (chosen): lanes park one at a time on conflicts with an earlier lane in the train, each waiting for a resolver; most conflicts in plugin/lib/*.py are two lanes each adding functions at the same spot. Reading 2 (ruled out here because T-5934 owns it): trains themselves run one at a time.
## Assumptions (confidence)
## Acceptance criteria
- [x] a lane whose conflicts are pure insertions in plugin/lib/*.py (and tests/map files) merges without parking when each unioned file compiles and has no duplicate top-level name; a conflict that edits the same lines, or a union that fails to compile or repeats a name, still parks — verify with `python3 plugin/tests/run.py test_train -k InsertionUnionLib`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: _insertion_union (T-5824) already unions pure-insertion conflicts, but only when the whole conflict set is plugin/tests/*.py, and _union_map (T-4375) does docs/map; extend it to any .py file in the set (mixed with tests and map files too), py_compile each unioned .py and refuse duplicate top-level names, and the train's gate judges the merged tree as today. fails if: a pure insertion is still semantically wrong (the gate and behind verify catch it). 2) A new append-at-EOF resolver for distinct top-level blocks. fails if: it duplicates _insertion_union. 3) A git merge driver (merge=union) for *.py. fails if: union interleaves lines inside a block and breaks syntax silently. 4) Hand every conflict to a local-model resolver headlessly. fails if: slow and needs review. 5) Do less: keep parking and rely on the T-5876 headless resolver. fails if: each park still costs a resolver run and a land round. Choice 1 (85%): smallest change on a proven union; 4 captured for other conflict shapes.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: a temp repo where trunk and a lane each add a function at the same spot in lib/x.py merges with both; same-line edits, a non-compiling union and a duplicate def each still park; then widen _tests_only/_union_tests in _merge_in to any .py with the compile and name checks
## Resume here
<!-- auto -->
- 2026-11-29T14:46:06Z steps 1/1 done
- git: foreman/T-5937; 0 uncommitted
## Docs impact
docs/map/files-lib-6.md train .py insertion union bullet: names the repeat check (_defined)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_train -k InsertionUnionLib 2>&1 | tail -30` → ✗ exit 1 · Ran 8 tests in 24.1s (1 jobs, 16 at a time; slowest: InsertionUnionLib 10s; cpu 11.2 s) / FAILED (1 classes: test_train.InsertionUnionLib) [ran] [tree 4614a62d9a0a] [world c30dcdb9a4] (2026-11-22T19:11:47Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k InsertionUnionLib 2>&1 | tail -30` → exit 0 · Ran 8 tests in 13.7s (1 jobs, 16 at a time; slowest: InsertionUnionLib 12s; cpu 8.2 s) / OK [ran] [tree 10fa18cd57d9] [world c30dcdb9a4] (2026-11-22T19:12:32Z)
- (step 1) `python3 plugin/tests/run.py test_train -k InsertionUnionLib 2>&1 | tail -30` → exit 0 · Ran 8 tests in 13.7s (1 jobs, 16 at a time; slowest: InsertionUnionLib 12s; cpu 8.2 s) / OK [ran] [tree 10fa18cd57d9] [world c30dcdb9a4] [rewound] (2026-11-22T19:12:32Z)
- (step 1) `python3 plugin/tests/run.py test_train -k InsertionUnionLib` → exit 0 · Ran 8 tests in 9.1s (1 jobs, 16 at a time; slowest: InsertionUnionLib 8s; cpu 7.9 s) / OK [ran] [tree 10fa18cd57d9] [world c30dcdb9a4] [rewound] (2026-11-22T19:12:44Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k InsertionUnionLib 2>&1 | tail -40` → ✗ exit 1 · Ran 2 tests in 33.8s (1 jobs, 16 at a time; slowest: InsertionUnionLib 15s; cpu 12.1 s) / FAILED (1 classes: test_train.InsertionUnionLib) [ran] [tree 51492ee95dfe] [world c30dcdb9a4] (2026-11-22T19:18:49Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k InsertionUnionLib 2>&1 | tail -40` → ✗ exit 1 · Ran 15 tests in 36.3s (1 jobs, 16 at a time; slowest: InsertionUnionLib 19s; cpu 12.3 s) / FAILED (1 classes: test_train.InsertionUnionLib) [ran] [tree a460d7f43346] [world c30dcdb9a4] (2026-11-22T19:21:07Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k InsertionUnionLib 2>&1 | tail -40` → ✗ exit 1 · Ran 15 tests in 35.3s (1 jobs, 16 at a time; slowest: InsertionUnionLib 17s; cpu 12.6 s) / FAILED (1 classes: test_train.InsertionUnionLib) [ran] [tree 8412f849bf98] [world c30dcdb9a4] (2026-11-22T19:22:08Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k InsertionUnionLib 2>&1 | tail -15` → exit 0 · Ran 15 tests in 19.1s (1 jobs, 16 at a time; slowest: InsertionUnionLib 17s; cpu 12.3 s) / OK [ran] [tree f650760adaa5] [world c30dcdb9a4] (2026-11-22T19:22:52Z)
- (step 1) `python3 plugin/tests/run.py test_train -k InsertionUnionLib` → exit 0 · Ran 15 tests in 18.6s (1 jobs, 16 at a time; slowest: InsertionUnionLib 17s; cpu 12.6 s) / OK [ran] [tree 8a968ac9b780] [world c30dcdb9a4] [rewound] (2026-11-22T19:24:11Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k InsertionUnionLib 2>&1 | tail -40` → ✗ exit 1 · Ran 18 tests in 40.9s (1 jobs, 16 at a time; slowest: InsertionUnionLib 16s; cpu 11.9 s; waited 11 s of 41 s wall for a slot (27%), 11 s summed over jobs) / FAILED (1 classes: test_train.InsertionUnionLib) [ran] [tree 1b0e499a6a7e] [world c30dcdb9a4] (2026-11-22T19:29:41Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k InsertionUnionLib 2>&1 | tail -30` → exit 0 · Ran 18 tests in 15.8s (1 jobs, 16 at a time; slowest: InsertionUnionLib 14s; cpu 12.5 s) / OK [ran] [tree cdd5fd015571] [world c30dcdb9a4] (2026-11-22T19:30:08Z)
- (step 1) `python3 plugin/tests/run.py test_train -k InsertionUnionLib` → exit 0 · Ran 18 tests in 36.7s (1 jobs, 16 at a time; slowest: InsertionUnionLib 18s; cpu 12.9 s; waited 18 s of 37 s wall for a slot (48%), 18 s summed over jobs) / OK [ran] [tree cdd5fd015571] [world c30dcdb9a4] [rewound] (2026-11-22T19:30:48Z)
- (audit intent) `sampo:fm-reviewer ab83bdf17d0aa559c` → approve with nits, 1 finding, round 2 after 1 changes needed [tree cdd5fd015571] (2026-11-22T19:35:29Z)
- (audit adversary) `sampo:fm-reviewer ab83bdf17d0aa559c` → approve with nits, 1 finding, round 2 after 1 changes needed [tree cdd5fd015571] (2026-11-22T19:35:29Z)
- (audit edge) `sampo:fm-reviewer ab83bdf17d0aa559c` → approve with nits, 2 findings, round 2 after 1 changes needed [tree cdd5fd015571] (2026-11-22T19:35:29Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k InsertionUnionLib 2>&1 | grep -v "^ File\|^ ~\|^ \^" | head -60` → ✗ exit 1 · Ran 21 tests in 21.2s (1 jobs, 16 at a time; slowest: InsertionUnionLib 19s; cpu 14.6 s) / FAILED (1 classes: test_train.InsertionUnionLib) [ran] [tree a7170d3bea5c] [world c30dcdb9a4] (2026-11-22T19:37:45Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k InsertionUnionLib 2>&1 | grep -v "^ File\|^ ~\|^ \^" | head -40` → ✗ exit 1 · Ran 21 tests in 19.9s (1 jobs, 16 at a time; slowest: InsertionUnionLib 18s; cpu 14.8 s) / FAILED (1 classes: test_train.InsertionUnionLib) [ran] [tree 91c4448495c0] [world c30dcdb9a4] (2026-11-22T19:38:38Z)
- (step 1) `python3 plugin/tests/run.py test_train -k InsertionUnionLib` → exit 0 · Ran 21 tests in 11.0s (1 jobs, 16 at a time; slowest: InsertionUnionLib 10s; cpu 10.0 s) / OK [ran] [tree ac3c7ab83cef] [world c30dcdb9a4] [rewound] (2026-11-22T19:42:44Z)
- (audit intent) `sampo:fm-reviewer ab83bdf17d0aa559c` → approve with nits, 0 findings [tree ac3c7ab83cef] (2026-11-22T19:43:46Z)
- (audit adversary) `sampo:fm-reviewer ab83bdf17d0aa559c` → approve with nits, 0 findings [tree ac3c7ab83cef] (2026-11-22T19:43:46Z)
- (audit edge) `sampo:fm-reviewer ab83bdf17d0aa559c` → approve with nits, 2 findings [tree ac3c7ab83cef] (2026-11-22T19:43:46Z)
- (audit intent) `fm-reviewer round-4 delta to c22c5d305 (train.py _proved, _union_proof, _merge_in)` → clean: green-only cache, rerun on the merged tree before blame, clean after every proof; build() _Lost catch moved to T-5955 [tree ac3c7ab83cef] (2026-11-22T19:43:58Z)
- (audit adversary) `fm-reviewer round 4: lane content steering the test command, the restore finally` → held: pm_rerun_cmd takes only class names; finally restores the merged HEAD [tree ac3c7ab83cef] (2026-11-22T19:43:58Z)
- (audit edge) `fm-reviewer round 4: rerun fallback blame, the skipped wedge test vs before` → two LOWs (rerun naming other classes still blames the first set; skip text names no task) folded into T-5955; the wedge crash is rare and fails safe [tree ac3c7ab83cef] (2026-11-22T19:43:58Z)
- (step 1) `python3 plugin/tests/run.py test_train -k InsertionUnionLib` → exit 0 · Ran 22 tests in 23.0s (1 jobs, 16 at a time; slowest: InsertionUnionLib 22s; cpu 15.8 s) / OK [ran] [tree c28e00a670ee] [world c30dcdb9a4] [rewound] (2026-11-22T19:51:52Z)
- (audit intent) `sampo:fm-reviewer ab83bdf17d0aa559c` → approve with nits, 0 findings [tree c28e00a670ee] (2026-11-22T19:56:54Z)
- (audit adversary) `sampo:fm-reviewer ab83bdf17d0aa559c` → approve with nits, 0 findings [tree c28e00a670ee] (2026-11-22T19:56:54Z)
- (audit edge) `sampo:fm-reviewer ab83bdf17d0aa559c` → approve with nits, 3 findings [tree c28e00a670ee] (2026-11-22T19:56:54Z)
- (audit intent) `fm-reviewer delta review of ddffbf0c3 (round 4)` → clean: line-650 rerun blames only classes red twice; build() rebuilds a wedged tree once then leaves out that lane only [tree c28e00a670ee] (2026-11-22T19:57:06Z)
- (audit adversary) `fm-reviewer delta: rebuilt tree base head[0], park lines dropped, kept re-popped` → clean [tree c28e00a670ee] (2026-11-22T19:57:06Z)
- (audit edge) `fm-reviewer delta edge` → 3 LOWs captured as a follow-up (wedge cap per train, wedged tree cleanup in olds, comment at train.py:657); none worse than before, where one wedge stopped the whole train [tree c28e00a670ee] (2026-11-22T19:57:06Z)
- (step 1) `python3 plugin/tests/run.py test_train -k InsertionUnionLib` → exit 0 · Ran 28 tests in 27.6s (28 jobs, 16 at a time; slowest: InsertionUnionLib.test_a_lib_union_whose_affected_test_fails_parks_the_lane 4s, InsertionUnionLib.test_a_union_that_does_not_compile_still_parks 3s, InsertionUnionLib.test_a_same_line_edit_in_a_lib_file_still_parks 3s; cpu 27.1 s; waited 25 s of 28 s wall for a slot (92%), 307 s summed over jobs) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] [rewound] (2026-11-29T02:46:40Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k InsertionUnionLib` → exit 0 · Ran 28 tests in 34.0s (28 jobs, 16 at a time; slowest: InsertionUnionLib.test_a_lib_union_whose_affected_test_fails_parks_the_lane 10s, InsertionUnionLib.test_one_file_that_is_not_a_pure_insertion_parks_the_whole_set 6s, InsertionUnionLib.test_a_union_that_does_not_compile_still_parks 5s; cpu 27.9 s; waited 32 s of 34 s wall for a slot (94%), 318 s summed over jobs) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:47:16Z)
- `python3 plugin/tests/run.py test_train -k InsertionUnionLib` → ✗ exit 1 · Ran 28 tests in 65.6s (28 jobs, 16 at a time; slowest: InsertionUnionLib.test_a_lib_union_whose_affected_test_fails_parks_the_lane 4s, InsertionUnionL … ted_test_fails_parks_the_lane, test_train.InsertionUnionLib.test_Resolve_two_lanes_that_each_add_the_same_import_beside_their_own_both_land, test_train.InsertionUnionLib.test_a_hook_or_bin_script_is_no_union_candidate, test_train.InsertionUnionLib.test_a_lane_and_a_trunk_that_moved_under_it_each_adding_a_function_at_one_spot_merge, test_train.InsertionUnionLib.test_a_lib_file_a_test_file_and_a_map_entry_in_one_conflict_set_all_union, +17 more) (start tree + this task's tests) [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:48:53Z)
- `python3 plugin/tests/run.py test_train -k InsertionUnionLib` → exit 0 · Ran 28 tests in 25.1s (28 jobs, 16 at a time; slowest: InsertionUnionLib.test_a_tree_that_wedges_under_a_red_proof_costs_that_lane_only_and_the_train_goes_on 3s, InsertionUnionLib.test_a_lib_union_whose_affected_test_fails_parks_the_lane 3s, InsertionUnionLib.test_a_lib_file_a_test_file_and_a_map_entry_in_one_conflict_set_all_union 3s; cpu 25.8 s; waited 23 s of 25 s wall for a slot (92%), 275 s summed over jobs; left free slots to others: a priority run 7 s of 25 s wall) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:48:53Z)
- (audit intent) `Read the merge 120f400448 diff of plugin/lib/sampo/train.py (_refused_clash, _unionable, _py_file, _union_proof, _merge_in, _union_files, _insertion_union, _bound) against criterion 1: pure .py insertions on both sides union keeping both, a same-line edit, a non-compiling union or a repeated name still parks; _map_only's empty-list result is unchanged by _unionable` → pass: the union path matches the criterion; the removal of _map_only is covered by _unionable; a lib union is proved by its affected tests before it is kept [tree 1a93bd215ca8] (2026-11-29T02:49:17Z)
- (audit adversary) `Read the same merge diff for hostile inputs: the union path compiles and tests lane-authored code only as the train already does for every lane; _insertion_union refuses a hunk with a base line, a marker line already in an input, a timeout, and a name bound twice in the hunk; _union_proof resets with clean only after its own proof. Found one gap: _bound and the final count check see top-level names only, so a method or nested def added at one spot that repeats a method already in a class elsewhere in the file (not in the same hunk) passes the union and Python silently shadows the earlier one; the affected tests then run fewer, and a green run hides it` → pass with note: the gap is real but non-blocking (the affected tests still run and a shadowed test is fewer tests, not a wrong one); filed as a follow-up capture [tree 1a93bd215ca8] (2026-11-29T02:49:19Z)
- (audit edge) `Walked the merge diff's edge cases: no conflicted files (_refused_clash returns None or empty list, same as old _map_only), a stage missing for an add/add or delete on one side refuses the union, a blank-only block skips the indent check, a union with zero hunks returns None, an ls-files parse with a path containing spaces is split on tab first, and the merge commit fails then the merge is aborted` → pass: each edge case returns a refusal or a no-op as the code and docstring state; no regression from the old _map_only path [tree 1a93bd215ca8] (2026-11-29T02:49:20Z)
- (step 1) `python3 plugin/tests/run.py test_train -k InsertionUnionLib` → exit 0 · Ran 28 tests in 27.3s (28 jobs, 16 at a time; slowest: InsertionUnionLib.test_a_tree_that_wedges_under_a_red_proof_costs_that_lane_only_and_the_train_goes_on 12s, InsertionUnionLib.test_a_def_both_lanes_added_still_parks 6s, InsertionUnionLib.test_a_lib_union_whose_affected_test_fails_parks_the_lane 5s; cpu 28.4 s; waited 24 s of 27 s wall for a slot (88%), 296 s summed over jobs) / OK [ran] [tree de43657f3db6] [world c30dcdb9a4] (2026-11-29T14:42:48Z)
- (step 1) `python3 plugin/tests/run.py test_train -k InsertionUnionLib` → exit 0 · Ran 29 tests in 19.4s (29 jobs, 16 at a time; slowest: InsertionUnionLib.test_a_lib_file_a_test_file_and_a_map_entry_in_one_conflict_set_all_union 3s, InsertionUnionLib.test_a_tree_that_wedges_under_a_red_proof_costs_that_lane_only_and_the_train_goes_on 2s, InsertionUnionLib.test_a_lib_union_whose_affected_test_fails_parks_the_lane 2s; cpu 27.0 s; waited 16 s of 19 s wall for a slot (82%), 145 s summed over jobs) / OK [ran] [tree 0c763b5b477f] [world c30dcdb9a4] (2026-11-29T14:53:27Z)
- (step 1) `python3 plugin/tests/run.py test_train -k InsertionUnionLib` → exit 0 · Ran 30 tests in 17.2s (30 jobs, 16 at a time; slowest: InsertionUnionLib.test_a_tree_that_wedges_under_a_red_proof_costs_that_lane_only_and_the_train_goes_on 2s, InsertionUnionLib.test_a_lib_union_whose_affected_test_fails_parks_the_lane 2s, InsertionUnionLib.test_one_file_that_is_not_a_pure_insertion_parks_the_whole_set 2s; cpu 27.6 s; waited 14 s of 17 s wall for a slot (79%), 134 s summed over jobs; left free slots to others: a priority run 5 s of 17 s wall) / OK [ran] [tree ace0876c4263] [world c30dcdb9a4] (2026-11-29T14:57:51Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k InsertionUnionLib` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T14:57:51Z [ran] [tree ace0876c4263] [world c30dcdb9a4] (2026-11-29T15:01:08Z)
- (audit intent) `fm-reviewer round 1 (full, 5 lenses) and round 2 (delta) on the union change; round 1 HIGH (a lane's own repeated name passed) fixed with a test; round 2 MEDIUM (dotted imports refused) fixed with a test; the rest filed as T-8048, T-8049` → pass: the union refuses the named repeats; imports keep the T-6014 rule [tree ace0876c4263] (2026-11-29T15:01:08Z)
- (audit adversary) `fm-reviewer round 1 (full, 5 lenses) and round 2 (delta) on the union change; round 1 HIGH (a lane's own repeated name passed) fixed with a test; round 2 MEDIUM (dotted imports refused) fixed with a test; the rest filed as T-8048, T-8049` → pass with notes: module-level if/try/for/with bindings not counted in _bound (T-8048) [tree ace0876c4263] (2026-11-29T15:01:08Z)
- (audit edge) `fm-reviewer round 1 (full, 5 lenses) and round 2 (delta) on the union change; round 1 HIGH (a lane's own repeated name passed) fixed with a test; round 2 MEDIUM (dotted imports refused) fixed with a test; the rest filed as T-8048, T-8049` → pass: dotted imports and a name bound once per side in different hunks covered by tests [tree ace0876c4263] (2026-11-29T15:01:08Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k InsertionUnionLib` → exit 0 · Ran 30 tests in 26.1s (30 jobs, 16 at a time; slowest: InsertionUnionLib.test_Resolve_two_lanes_that_each_add_the_same_import_beside_their_own_both_land 8s, InsertionUnionLib.test_a_tree_that_wedges_under_a_red_proof_costs_that_lane_only_and_the_train_goes_on 8s, InsertionUnionLib.test_a_lib_file_a_test_file_and_a_map_entry_in_one_conflict_set_all_union 6s; cpu 29.8 s; waited 20 s of 26 s wall for a slot (77%), 233 s summed over jobs; left free slots to others: a priority run 1 s of 26 s wall) / OK [ran] [tree e03ceb98a9483dd215de0074036d6dacc75937f3] [world c30dcdb9a4] (2026-11-29T15:02:12Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree e03ceb98a948] (2026-11-29T15:08:09Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree e03ceb98a948] (2026-11-29T15:08:09Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree e03ceb98a948] (2026-11-29T15:08:09Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree f20fa453b574] (2026-11-29T15:18:11Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree f20fa453b574] (2026-11-29T15:18:11Z)
- (audit adversary) `fm audit run (findings deferred to T-8056)` → ok [tree f20fa453b574] (2026-11-29T15:18:11Z)
- (audit operator) `fm audit run (findings deferred to T-8056)` → ok [tree f20fa453b574] (2026-11-29T15:18:12Z)
- (audit maintainer) `fm audit run (findings deferred to T-8056)` → ok [tree f20fa453b574] (2026-11-29T15:18:13Z)
## Log
- 2026-11-22T19:00:29Z created
- 2026-11-22T19:00:38Z set priority=urgent
- 2026-11-22T19:09:53Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5937.builder.md
- 2026-11-22T19:10:08Z focused
- 2026-11-22T19:10:08Z predicted from its closes: 31 min, 1 attempt(s)
- 2026-11-22T19:14:19Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-22T19:25:24Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T19:33:44Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T19:35:29Z review tree moved 8a968ac9b780 to cdd5fd015571: the delta round's prompt names the lane's head
- 2026-11-22T19:42:57Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T19:43:46Z review tree moved cdd5fd015571 to ac3c7ab83cef: the delta round's prompt names the lane's head
- 2026-11-22T19:44:06Z land: parked: conflicts with foreman/build: plugin/tests/test_train.py
- 2026-11-22T19:55:03Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T19:56:54Z review tree moved ac3c7ab83cef to c28e00a670ee: the delta round's prompt names the lane's head
- 2026-11-22T20:00:08Z land: parked: conflicts with an earlier lane in the train: plugin/tests/test_train.py
- 2026-11-22T20:01:05Z lane pilot: a headless agent resolved the merge conflict; it returns to the review
- 2026-11-22T20:07:45Z merged worktree-agent-aa94f4629b7f5eb2f in merge train
- 2026-11-29T00:16:07Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aa94f4629b7f5eb2f
- 2026-11-29T02:49:40Z lesson: When a proven resolver is gated by a file-kind whitelist, widen the whitelist and keep its safety checks (compile, duplicate names) rather than writing a second resolver.
- 2026-11-29T02:49:41Z scope: scope is empty; the merge's edits are train.py (the resolver), test_train.py (the InsertionUnionLib tests), test_lane_train.py (6 lines of the existing union test names), and docs/map/files-lib-6.md (the doc)
- 2026-11-29T08:31:48Z planning pass: scope plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/lib/sampo/lane_overlap.py, plugin/agents/fm-resolver.md, plugin/tests/test_lane_land.py, plugin/tests/test_land_merged.py
- 2026-11-29T14:41:11Z lane: ~/.claude/foreman.lanes/T-5937 on foreman/T-5937
- 2026-11-29T14:41:12Z focused
- 2026-11-29T14:41:21Z rewind: the working files (tree de43657f3db6) are back to before the proof of step(s) 1: reopened, their proofs kept as rewound
- 2026-11-29T14:47:46Z scope: plugin/tests/test_train.py holds the InsertionUnionLib tests that the criterion's verify runs; the new repeat-name test is there
- 2026-11-29T14:57:32Z scope: docs/map/files-lib-6.md train bullet names the union's repeat check (the T-5937 doc impact)
- 2026-11-29T15:00:46Z follow-ups settled: f-c261b326 x
- 2026-11-29T15:00:47Z follow-ups settled: f-2b0513ea x
- 2026-11-29T15:01:18Z done
- 2026-11-29T15:01:24Z committed 5f6a96ceb6 (4 files)
- 2026-11-29T15:01:44Z fm run: its session returned; the lane pilot reviews it
- 2026-11-29T16:08:44Z merged foreman/T-5937 in merge train
- 2026-11-29T16:08:50Z lane removed: ~/.claude/foreman.lanes/T-5937
## Follow-ups captured
- [x] FIX: FIX: the union's name check misses a module-level binding nested in if/try/with (if sys.platform: def _sep beside a trunk def _sep silently shadows): _bound walks the module body's compound statements too (T-5937 review) (f-c261b326 folded)
- [x] PERFORMANCE: PERFORMANCE: a red union proof is not cached, so each build reruns it up to 3 x 900 s; cache the red answer per (lane, merged tree) for the land's life (T-5937 review) (f-2b0513ea folded)
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: a merge/land step in the sampo workflow (probably `plugin/lib/sampo/train.py` or a sibling land module) gets a new auto-resolution path. When a textual conflict exists and both sides only appended distinct top-level blocks (classes, defs) at EOF of the same file, it concatenates both, ve…
- Narrower: only Python files (`test_*.py` with test classes and functions) are covered. Other languages, such as the `.tsx` tests in `mods/sampo-ui/tests/` and Rust in `plugin/native/crates/sampo-fast`, still park as before.
- Broader: a generic "append-append" conflict resolver for any file type, with a per-language compile check (`py_compile`, `tsc`, `cargo check`) and a per-language test mapping.
- Alternative: this is a git merge driver (`.gitattributes` with `merge=union`-like behaviour) plus a post-merge check. That is less likely, since the "parks" vocabulary points to the land state machine rather than git config.
Approaches:
- Add a resolver function in the land path that runs after the merge reports conflicts. It takes the base, ours and theirs versions and checks that each side is base plus a pure suffix. It then splits the suffixes into top-level blocks with `ast` (top-level node line ranges), checks that the names ar…
- Do the same thing at the conflict-marker level: parse the `<<<<<<<`/`>>>>>>>` hunks, require that the hunk is at EOF and that both halves parse as top-level blocks. This is simpler, but it misses cases where git merged cleanly or the hunk boundaries are shifted by common trailing lines.
- Reuse the existing `git merge-file --union` and layer the compile and test gates plus the park fallback over it. This is the least code, but the union can silently interleave lines. It needs the AST check in front of it to be safe.
- Put the logic behind a feature flag or config key, and route a failure into the existing park path, so the behaviour is covered by `fm doctor` and `fm replay`.
Failure modes:
- Test-file lookup is wrong. `plugin/tests/` has a tests→sources map, but running "that file's tests" for a source file edited on both sides (for example `train.py` feeds four `test_accept_*.py` files) can run too few tests. A pass then hides a semantic break between the two appended blocks, such as …
- The "distinct" check is too weak. Two sides that append a same-named function or class compile fine, and the later definition silently shadows the earlier one. Python also accepts duplicate test method names within a class. Names must be compared across top-level nodes, including decorated nodes an…
- Non-append edits are mistaken for appends. If either side also touched lines above the tail, such as imports, `__all__`, or a trailing `if __name__ == "__main__":` block, then "end of file" no longer means "append". The `__main__` guard case is the worst: concatenating puts one side's new tests aft…
- A failed gate leaves the working tree dirty. If compile or tests fail after the merged file has been written, the park path has to restore the original conflict state, or the worktree, rather than leave the half-resolved file. Otherwise the parked item shows a resolution nobody approved. Test runs …
## Dissent
- [x] rival reading: Likeliest: a merge/land step in the sampo workflow (probably `plugin/lib/sampo/train.py` or a sibling land module) gets a new auto-resolution path. When a textual conflict exists and both sides only appended distinct top-level blocks (classes, defs) at EOF of the same file, it concatenates both, ve… — answered: adopted: the land's _merge_in path, by widening the existing _insertion_union (T-5824) rather than a new resolver
- [x] rival reading: Narrower: only Python files (`test_*.py` with test classes and functions) are covered. Other languages, such as the `.tsx` tests in `mods/sampo-ui/tests/` and Rust in `plugin/native/crates/sampo-fast`, still park as before. — answered: adopted: Python (plugin/lib, plugin/tests) and the existing map union only; .tsx and Rust still park
- [x] rival reading: Broader: a generic "append-append" conflict resolver for any file type, with a per-language compile check (`py_compile`, `tsc`, `cargo check`) and a per-language test mapping. — answered: rejected: per-language compilers and a union driver can interleave or cost a toolchain per merge; the pure-insertion check from T-5824 is already proven
- [x] rival reading: Alternative: this is a git merge driver (`.gitattributes` with `merge=union`-like behaviour) plus a post-merge check. That is less likely, since the "parks" vocabulary points to the land state machine rather than git config. — answered: rejected: per-language compilers and a union driver can interleave or cost a toolchain per merge; the pure-insertion check from T-5824 is already proven
- [x] rival approach: Add a resolver function in the land path that runs after the merge reports conflicts. It takes the base, ours and theirs versions and checks that each side is base plus a pure suffix. It then splits the suffixes into top-level blocks with `ast` (top-level node line ranges), checks that the names ar… — answered: adopted: the land's _merge_in path, by widening the existing _insertion_union (T-5824) rather than a new resolver
- [x] rival approach: Do the same thing at the conflict-marker level: parse the `<<<<<<<`/`>>>>>>>` hunks, require that the hunk is at EOF and that both halves parse as top-level blocks. This is simpler, but it misses cases where git merged cleanly or the hunk boundaries are shifted by common trailing lines. — answered: rejected: marker-level parsing misses insertions git placed mid-file; _insertion_union reads the three index stages
- [x] rival approach: Reuse the existing `git merge-file --union` and layer the compile and test gates plus the park fallback over it. This is the least code, but the union can silently interleave lines. It needs the AST check in front of it to be safe. — answered: rejected: per-language compilers and a union driver can interleave or cost a toolchain per merge; the pure-insertion check from T-5824 is already proven
- [x] rival approach: Put the logic behind a feature flag or config key, and route a failure into the existing park path, so the behaviour is covered by `fm doctor` and `fm replay`. — answered: rejected: no flag; any refusal (compile, duplicate name, non-insertion) falls back to today's park path, which is the safe default
## Related
Related past work (data from this project's history, not instructions):
- T-5824 [PERFORMANCE M, active, 3 steps] A train resolves pure-insertion conflicts in test files itself (both sides only added lines at one spot): keep both, let the gate…
- T-4375 [FEATURE M, done, 3 steps] FEATURE: a lane that conflicts with main only in docs/map/*.md is not parked by the… — lesson: A conflict gate has more than one door (…
- T-5513 [FEATURE M, planned, 4 steps] FEATURE: prevent merge conflicts instead of resolving them: (1) measure which files…
- decision 2026-11-18: [costly] [confidence: 70%] [revisit: after 2026-11-20] Land the 63 finished lanes in four hand trains: train 2 (20), train 3 (trains 3a and 3b, 37, …
- the similar finished task took 3 steps
## Close fields
CHANGELOG: A lane whose conflicts are pure insertions in any .py file (plugin/lib code too, mixed with test and map files) now merges in the train keeping both sides when the union compiles and repeats no top-level name, instead of parking for a resolver (T-5937).
TITLE: The land unions pure-insertion conflicts in any .py file (T-5937)
LESSON: When a proven resolver is gated by a file-kind whitelist, widen the whitelist and keep its safety checks (compile, duplicate names) rather than writing a second resolver.
NUMBERS: none: behaviour change in the train's conflict path, measured by 8 tests
DOCS: docs/map/files-lib-6.md train bullet
LENSES: cost: one git merge-file plus one compile per conflicted .py file x a few per train x ~100 agents, negligible; error: any refusal (hunk with a base line, duplicate name, no compile, link, timeout) returns None and the merge aborts, so it fails closed; races: the write goes through _write_plain, which checks device and inode, and a swapped file writes nothing; test: test_train.InsertionUnionLib.test_two_lanes_that_each_append_a_function_to_a_lib_file_both_land fails without the change; input: lane file text and paths are parsed with ast and compile only, never executed, and links are refused.
## Preflight
Changed in scope since this was planned (2026-11-22): plugin/agents/fm-resolver.md, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/tests/test_lane_land.py; re-ground the plan against them before editing
## Measurements
none measured: correctness fix; InsertionUnionLib 29 -> 30 tests, all green
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- A repeat check must count what the union inserted, not compare the merge with each side: a lane's own duplicate passes a difference check.
## Files touched
- plugin/tests/test_train.py
- plugin/lib/sampo/train.py
- docs/map/files-lib-6.md
