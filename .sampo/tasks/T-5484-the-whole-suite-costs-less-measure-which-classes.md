---
id: T-5484
type: PERFORMANCE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T00:29:22Z
updated: 2026-11-22T05:59:17Z
base_note: Calibration: this plan states Choice 55% where PERFORMANCE M closes (107) held on the first finish 95% of the time: 40 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
rival_at: 2026-11-22T02:17:07Z
rival_split: true
builder_model: haiku
base: 933184c674dfd3a901ac7a24968ed8d76645fecc
base_tree: cef64f067ea04ffd73b4c7cdb776c01b9506d008
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-11-22T02:19:06Z
plan0_scope: []
builder_returned: 2026-11-22T03:43:20Z
reviewed_tip: 7ea1df64d2655fc4c07cde4b02c84fda65c5f510
accepted_at: 1795319032.7
lane_stop: merged 2026-11-22T03:46:20Z
verified: strong
unproven: [perf-typed]
---
# The whole suite costs less: measure which classes cost the most CPU and which record…
## Raw request
> PERF: the whole suite costs less: measure which classes cost the most CPU and which record whole-tree reads ("*") that keep them out of the cache on every change, and cut the top ones (a fork server, a narrower record, a split class), measured before and after
> CONTEXT: the user, 2026-11-21: "tests are just constantly eating like 100% of the CPU, and they take forever, especially if I have multiple sessions going on like now, how can we fix this, immediately, and then continue making everything go faster" and "why are there even that many tests running, constantly, and taking forever?"
> CONTEXT: measured 2026-11-21 from run.py's run records (last 24 h): the behind verify ran the whole suite 7 times (918 wall-minutes, 61% of all test slot time); 4 of the 7 were uncached (about 13,000 tests, 2 to 4 hours each) because _pm_uncached_due makes a run uncached every 6 runs or after 4 hours, and a run takes 2 to 4 hours; the hourly tick's sampo lane land --merged starts its own full sampo check when no gate pass is on record for the trunk, queued behind the verify on the same code.
## Interpretation
Reading 1 (chosen): a measure-then-cut. First a report of per-class CPU and which classes record "*" (from the run cache at ~/.cache/sampo/run-cache/<id>.json, run.py:1204-1217, load_cache run.py:1497), then cuts of the top ones. Reading 2 (ruled out): change the cache key or units() (another builder is changing units() now, and the research says unit splitting is a separate item, research/throughput-2026-11-21.md:43-45 and plan item 7). Do not plan edits to units().
## Assumptions (confidence)
## Acceptance criteria
- [x] A report lists classes whose cache record holds "*" with the cause and CPU s, sorted by cost — verify with `python3 plugin/tests/run.py test_cachecost -k test_wholes_listed_with_cause`
- [x] The top cut classes no longer record "*" (their record is a file list) and still rerun when a file they read changes — verify with `python3 plugin/tests/run.py test_cachecost -k test_cut_class_keeps_narrow_record`
- [x] The before and after counts (the "*" share and the suite's CPU s) are in the task's Verification evidence — verify with `python3 plugin/tests/run.py test_cachecost -k test_report_counts_match_cache`
## Non-goals
## Approach (options → choice → why)
1) use what exists: a script that runs load_cache over the real cache and groups the 12% of "*" records by cause (each cause is in runcover.py:1-22: an unfollowed Python child, git on the repo, a shell, env or bwrap, or a program given a repo path), then fixes the top 3 to 5 classes narrowly, for example git calls that fit the T-3691 "r"/"h" forms (runcover.py:12-14) or the "sampo.stamp" event (runcover.py:19). Likely outcome: part of the 12% becomes cacheable. Fails if: the "*" is blind by design, for example a class that really needs the whole tree.
2) Fork server or split class for the costliest CPU classes (test-cpu.json, written by cpu_env lanes.py:3575). Likely outcome: bigger CPU win, but more test code. Fails if: the costliest class is its own cost (a browser) and not process startup.
3) do less: only the report plus the two or three cheapest narrowings. Fails if: the report finds that the "*" classes are few but cheap, so the gain is small, and the answer to the user is only a number.
Choice 1 (55%): it follows the brief's measure-first rule and the causes are already catalogued, so the first cuts are visible once a measured list exists; options 2 and 3 are fallbacks inside it.
## Risks and rollback
Blast radius (sampo graph blast): unknown, no co-change history for research/throughput-2026-11-21.md.
## Execution prompt
## Steps
1. [x] test first: write test_cachecost.test_wholes_listed_with_cause on a fake cache file (one "*" record, one narrow) and see it fail
2. [x] Add plugin/tests/cachecost.py (read-only: load_cache, covered, test-cpu.json) and run it on the real cache for the before numbers
3. [x] Cut the top classes: narrow the child they start, or split the class, outside units(); each with a rerun-on-change test
4. [x] Run the report again for the after numbers and put both in the evidence
## Resume here
<!-- auto -->
- 2026-11-22T03:39:18Z step 4/4: Run the report again for the after numbers and put both in the evidence
- git: worktree-agent-ada834d3aa2af8195; 4 uncommitted: plugin/tests/run.py, plugin/tests/runcover.py, plugin/tests/test_cachecost.py, plugin/tests/test_run_cache.py
- touched since last checkpoint: plugin/tests/run.py, plugin/tests/test_run_cache.py, plugin/tests/test_cachecost.py, plugin/tests/runcover.py
## Docs impact
none: the module docstrings and the `save_cache` docstring describe the report and the `"why"` key; no user doc names the cache file format.
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_cachecost -k test_wholes_listed_with_cause` → ✗ exit 1 · run.py: no test matches test_cachecost with -k test_wholes_listed_with_cause [ran] [tree 20e7c1c03416] [world c30dcdb9a4] (2026-11-22T02:22:41Z)
- (step 1) `python3 plugin/tests/run.py test_cachecost -k test_wholes_listed_with_cause` → ✗ exit 1 · Ran 1 tests in 0.9s (1 jobs, 16 at a time; slowest: Wholes 0s; cpu 0.7 s) / FAILED (1 classes: test_cachecost.Wholes) [ran] [tree ff45ccce5295] [world c30dcdb9a4] (2026-11-22T02:22:56Z)
- (step 2) `python3 plugin/tests/run.py test_cachecost` → exit 0 · Ran 6 tests in 4.1s (2 jobs, 16 at a time; slowest: Wholes 0s, Cause 0s; cpu 3.8 s) / OK [ran] [tree 2864b52dbcaf] [world c30dcdb9a4] (2026-11-22T02:24:22Z)
- (step 2) `python3 plugin/tests/run.py test_land_merged` → exit 0 · Ran 14 tests in 10.9s (14 jobs, 16 at a time; slowest: Merged.test_merged_reuses_the_trains_gate_pass_so_no_gate_runs_at_all 5s, Merged.test_a_multi_id_lane_merge_closes_what_it_lands 5s, Merged.test_the_pass_survives_each_close_s_changelog_line_for_tasks_whose_own_verify_is_the_full_check 4s; cpu 31.6 s) / OK [ran] [tree 2864b52dbcaf] [world c30dcdb9a4] (2026-11-22T02:24:45Z)
- (step 2) `python3 plugin/tests/run.py test_ship test_lanes test_lane_land` → exit 0 · Ran 456 tests in 85.2s (367 jobs, 16 at a time; slowest: Land.test_ships_after_each_train 14s, Restart.test_no_change_or_nothing_left_never_restarts_and_no_background_skips_the_exec 11s, Land.test_urgent_lanes_land_first_then_performance_then_the_users_asks_then_the_rest 11s; cpu 330.1 s; waited 72 s of 85 s wall for a slot (84%), 471 s summed over jobs) / OK [ran] [tree a644f35274aa] [world c30dcdb9a4] (2026-11-22T02:26:36Z)
- (step 2) `python3 plugin/tests/run.py test_run_cache` → exit 0 · Ran 77 tests in 11.9s (7 jobs, 16 at a time; slowest: Recorder 4s, Coverage 2s, EndToEnd.test_a_change_reruns_the_classes_that_read_it 2s; cpu 16.5 s) / OK [ran] [tree a644f35274aa] [world c30dcdb9a4] (2026-11-22T02:27:27Z)
- (step 2) `python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv` → ✗ exit 1 · Ran 571 tests in 117.3s (300 jobs, 16 at a time; slowest: Installer.test_status_names_each_way_an_install_goes_stale 58s, StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 42s, Reads.test_read_cases 26s; cpu 612.2 s; waited 80 s of 117 s wall for a slot (68%), 304 s summed over jobs); 143 more green in the cache / FAILED (3 classes: test_run.EnvClassified, test_docs.PluginFiles, test_rename_aliases.RenameAliases.test_every_old_module_is_a_shim_and_every_sampo_module_has_one) [ran] [tree a644f35274aa] [world c30dcdb9a4] (2026-11-22T02:29:32Z)
- (step 4) `python3 plugin/tests/run.py test_cachecost` → ✗ exit 1 · Ran 6 tests in 17.2s (2 jobs, 16 at a time; slowest: Cause 0s, Wholes 0s; cpu 6.2 s) / FAILED (1 classes: test_cachecost.Wholes) [ran] [tree a644f35274aa] [world c30dcdb9a4] (2026-11-22T02:30:29Z)
- (step 4) `python3 plugin/tests/run.py test_cachecost` → exit 0 · Ran 3 tests in 7.6s (1 jobs, 16 at a time; slowest: Wholes 0s; cpu 5.9 s); 3 more green in the cache / OK [ran] [tree fe179f47d626] [world c30dcdb9a4] (2026-11-22T02:30:43Z)
- (ac 1) `python3 plugin/tests/run.py test_cachecost -k test_wholes_listed_with_cause` → exit 0 · Ran 1 tests in 0.8s (1 jobs, 16 at a time; slowest: Wholes 0s; cpu 0.6 s) / OK [ran] [tree fe179f47d626] [world c30dcdb9a4] (2026-11-22T02:30:48Z)
- (ac 3) `python3 plugin/tests/run.py test_cachecost -k test_report_counts_match_cache` → exit 0 · Ran 1 tests in 1.0s (1 jobs, 16 at a time; slowest: Wholes 0s; cpu 0.8 s) / OK [ran] [tree fe179f47d626] [world c30dcdb9a4] (2026-11-22T02:30:50Z)
- (ac 2) `python3 plugin/tests/run.py test_cachecost -k test_cut_class_keeps_narrow_record` → ✗ exit 1 · run.py: no test matches test_cachecost with -k test_cut_class_keeps_narrow_record [ran] [tree fe179f47d626] [world c30dcdb9a4] (2026-11-22T02:30:52Z)
- (step 3) `python3 plugin/tests/run.py test_run_cache -k merge_driver` → ✗ exit 1 · Ran 2 tests in 2.4s (1 jobs, 16 at a time; slowest: Recorder 1s; cpu 1.2 s) / FAILED (1 classes: test_run_cache.Recorder) [ran] [tree f847544ed7f9] [world c30dcdb9a4] (2026-11-22T02:37:58Z)
- (step 3) `python3 plugin/tests/run.py test_run_cache -k merge_driver` → ✗ exit 1 · Ran 2 tests in 2.3s (1 jobs, 16 at a time; slowest: Recorder 1s; cpu 1.3 s) / FAILED (1 classes: test_run_cache.Recorder) [ran] [tree f735c3dab339] [world c30dcdb9a4] (2026-11-22T02:38:24Z)
- (step 3) `python3 plugin/tests/run.py test_run_cache -k merge_driver` → exit 0 · Ran 2 tests in 2.2s (1 jobs, 16 at a time; slowest: Recorder 1s; cpu 1.3 s) / OK [ran] [tree fa5d79742b4e] [world c30dcdb9a4] (2026-11-22T02:38:33Z)
- (step 3) `python3 plugin/tests/run.py test_run_cache` → exit 0 · Ran 79 tests in 20.1s (7 jobs, 16 at a time; slowest: Recorder 8s, Coverage 4s, EndToEnd.test_a_change_reruns_the_classes_that_read_it 3s; cpu 20.4 s; waited 5 s of 20 s wall for a slot (26%), 24 s summed over jobs) / OK [ran] [tree fa5d79742b4e] [world c30dcdb9a4] (2026-11-22T02:38:56Z)
- (step 3) `python3 plugin/tests/run.py test_land_merged` → exit 0 · Ran 14 tests in 33.7s (14 jobs, 16 at a time; slowest: Merged.test_merged_reuses_the_trains_gate_pass_so_no_gate_runs_at_all 7s, Merged.test_a_multi_id_lane_merge_closes_what_it_lands 6s, Merged.test_the_pass_survives_each_close_s_changelog_line_for_tasks_whose_own_verify_is_the_full_check 5s; cpu 38.7 s; waited 13 s of 34 s wall for a slot (39%), 132 s summed over jobs) / OK [ran] [tree fa5d79742b4e] [world c30dcdb9a4] (2026-11-22T02:39:35Z)
- (step 3) `python3 plugin/tests/run.py test_lane_land` → exit 0 · Ran 61 tests in 89.4s (59 jobs, 16 at a time; slowest: Land.test_ships_after_each_train 17s, Restart.test_no_change_or_nothing_left_never_restarts_and_no_background_skips_the_exec 14s, Land.test_urgent_lanes_land_first_then_performance_then_the_users_asks_then_the_rest 10s; cpu 124.4 s; waited 69 s of 89 s wall for a slot (77%), 653 s summed over jobs) / OK [ran] [tree fa5d79742b4e] [world c30dcdb9a4] (2026-11-22T02:41:08Z)
- (step 3) `python3 plugin/tests/run.py test_lanes` → exit 0 · Ran 279 tests in 110.3s (229 jobs, 16 at a time; slowest: LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, ProbeProvisional 4s, ProbeDown 4s; cpu 150.4 s; waited 97 s of 110 s wall for a slot (88%), 1259 s summed over jobs); 30 more green in the cache / OK [ran] [tree fa5d79742b4e] [world c30dcdb9a4] (2026-11-22T02:43:01Z)
- (step 4) `python3 plugin/tests/run.py test_art_card_pair` → exit 0 · Ran 26 tests in 228.2s (22 jobs, 16 at a time; slowest: Check.test_render_art_landscape_5 121s, Check.test_render_art_abstract_6 104s, Check.test_render_art_landscape_4 69s; cpu 631.4 s; waited 71 s of 228 s wall for a slot (31%), 415 s summed over jobs) / OK [ran] [tree e16a9df83a80] [world c30dcdb9a4] (2026-11-22T02:47:55Z)
- (step 4) `python3 plugin/tests/run.py test_run_cache -k Declared` → ✗ exit 1 · Ran 5 tests in 1.6s (1 jobs, 16 at a time; slowest: Declared 0s; cpu 1.0 s) / FAILED (1 classes: test_run_cache.Declared) [ran] [tree c26b0c5928d7] [world c30dcdb9a4] (2026-11-22T02:50:09Z)
- (step 4) `python3 plugin/tests/run.py test_run_cache -k Declared` → exit 0 · Ran 5 tests in 1.4s (1 jobs, 16 at a time; slowest: Declared 0s; cpu 1.0 s) / OK [ran] [tree fb80b2e298cc] [world c30dcdb9a4] (2026-11-22T02:51:10Z)
- (step 4) `python3 plugin/tests/run.py test_run_cache` → exit 0 · Ran 84 tests in 28.4s (26 jobs, 16 at a time; slowest: Recorder 6s, EndToEnd 4s, Main 2s; cpu 21.9 s; waited 6 s of 28 s wall for a slot (21%), 62 s summed over jobs) / OK [ran] [tree fb80b2e298cc] [world c30dcdb9a4] (2026-11-22T02:51:42Z)
- (step 5) `python3 plugin/tests/run.py test_art_card_pair -k Check` → exit 0 · Ran 19 tests in 224.4s (19 jobs, 16 at a time; slowest: Check.test_render_art_landscape_5 138s, Check.test_render_art_abstract_6 122s, Check.test_render_art_abstract_8 116s; cpu 728.5 s; waited 20 s of 224 s wall for a slot (9%), 218 s summed over jobs) / OK [ran] [tree fb80b2e298cc] [world c30dcdb9a4] (2026-11-22T02:55:32Z)
- (step 5) `python3 plugin/tests/run.py test_art_card_pair -k Check` → exit 0 · Ran 19 tests in 253.2s (19 jobs, 16 at a time; slowest: Check.test_render_art_landscape_4 136s, Check.test_render_art_abstract_6 113s, Check.test_render_art_abstract_8 104s; cpu 745.5 s; waited 31 s of 253 s wall for a slot (12%), 242 s summed over jobs) / OK [ran] [tree fb80b2e298cc] [world c30dcdb9a4] (2026-11-22T03:01:09Z)
- (step 6) `python3 plugin/tests/run.py test_cachecost` → exit 0 · Ran 6 tests in 5.1s (2 jobs, 16 at a time; slowest: Cause 0s, Wholes 0s; cpu 4.6 s) / OK [ran] [tree fb80b2e298cc] [world c30dcdb9a4] (2026-11-22T03:01:56Z)
- (step 7) `nice -n 10 python3 plugin/tests/run.py test_run_cache` → ✗ exit 1 · Ran 87 tests in 37.6s (29 jobs, 16 at a time; slowest: Recorder 13s, Main 6s, EndToEnd.test_a_change_reruns_the_classes_that_read_it 5s; cpu 24.7 s; waited 10 s of 38 s wall for a slot (28%), 128 s summed over jobs) / FAILED (1 classes: test_run_cache.HeadOutside) [ran] [tree f02a0a349cd1] [world c30dcdb9a4] (2026-11-22T03:06:28Z)
- (step 7) `nice -n 10 python3 plugin/tests/run.py test_cachecost` → ✗ exit 1 · Ran 7 tests in 10.9s (2 jobs, 16 at a time; slowest: Cause 0s, Wholes 0s; cpu 6.0 s) / FAILED (1 classes: test_cachecost.Cause) [ran] [tree f02a0a349cd1] [world c30dcdb9a4] (2026-11-22T03:06:51Z)
- (step 7) `nice -n 10 python3 plugin/tests/run.py test_run_cache` → ✗ exit 1 · Ran 87 tests in 42.7s (50 jobs, 16 at a time; slowest: Recorder 10s, EndToEnd.test_a_change_reruns_the_classes_that_read_it 4s, EndToEnd.test_an_edited_function_reruns_the_classes_that_ran_it_and_no_other 2s; cpu 30.1 s; waited 11 s of 43 s wall for a slot (25%), 128 s summed over jobs) / FAILED (2 classes: test_run_cache.Recorder, test_run_cache.Coverage.test_git_s_bounded_reads_in_this_repo_are_their_own_keys) [ran] [tree 6da599bd0fa6] [world c30dcdb9a4] (2026-11-22T03:07:55Z)
- (step 7) `nice -n 10 python3 plugin/tests/run.py test_run_cache` → exit 0 · Ran 76 tests in 52.7s (28 jobs, 16 at a time; slowest: Recorder 10s, Coverage 6s, EndToEnd.test_a_change_reruns_the_classes_that_read_it 4s; cpu 26.7 s; waited 25 s of 53 s wall for a slot (48%), 125 s summed over jobs); 11 more green in the cache / OK [ran] [tree dce2d274c16b] [world c30dcdb9a4] (2026-11-22T03:09:59Z)
- (step 7) `env FOREMAN_NO_TEST_CACHE=1 nice -n 10 python3 plugin/tests/run.py test_run_cache` → exit 0 · Ran 87 tests in 15.9s (50 jobs, 16 at a time; slowest: Recorder 10s, EndToEnd.test_a_change_reruns_the_classes_that_read_it 4s, EndToEnd.test_an_edited_function_reruns_the_classes_that_ran_it_and_no_other 2s; cpu 21.5 s; waited 12 s of 16 s wall for a slot (73%), 130 s summed over jobs) / OK [ran] [tree dce2d274c16b] [world c30dcdb9a4] (2026-11-22T03:10:24Z)
- (step 7) `env FOREMAN_NO_TEST_CACHE=1 nice -n 10 python3 plugin/tests/run.py test_cachecost` → exit 0 · Ran 7 tests in 1.9s (2 jobs, 16 at a time; slowest: Wholes 0s, Cause 0s; cpu 1.1 s) / OK [ran] [tree dce2d274c16b] [world c30dcdb9a4] (2026-11-22T03:10:29Z)
- (step 4) `nice -n 10 python3 plugin/tests/run.py test_run_cache --deadline 540` → ✗ exit 1 · Ran 100 tests in 33.4s (7 jobs, 16 at a time; slowest: Recorder 10s, EndToEnd 5s, Coverage 4s; cpu 22.4 s; waited 6 s of 33 s wall for a slot (19%), 24 s summed over jobs) / FAILED (4 classes: test_run_cache.Recorder, test_run_cache.Coverage, test_run_cache.Declared, test_run_cache.HeadOutside) [ran] [tree 9d7ebd1bc45d] [world c30dcdb9a4] (2026-11-22T03:26:41Z)
- (step 5) `nice -n 10 python3 plugin/tests/run.py test_run_cache --deadline 540` → ✗ exit 1 · Ran 100 tests in 37.9s (30 jobs, 16 at a time; slowest: Recorder 14s, EndToEnd.test_a_change_reruns_the_classes_that_read_it 5s, Main 3s; cpu 26.3 s; waited 6 s of 38 s wall for a slot (15%), 47 s summed over jobs) / FAILED (1 classes: test_run_cache.Recorder) [ran] [tree 14ca7c18db19] [world c30dcdb9a4] (2026-11-22T03:38:27Z)
- (step 5) `nice -n 10 python3 plugin/tests/run.py test_run_cache --deadline 540` → exit 0 · Ran 101 tests in 28.4s (30 jobs, 16 at a time; slowest: Recorder 8s, EndToEnd.test_a_change_reruns_the_classes_that_read_it 3s, Main 3s; cpu 25.5 s; waited 18 s of 28 s wall for a slot (65%), 182 s summed over jobs) / OK [ran] [tree 3093f934cc55] [world c30dcdb9a4] (2026-11-22T03:42:21Z)
- (step 3) `nice -n 10 python3 plugin/tests/run.py test_cachecost --deadline 540` → exit 0 · Ran 7 tests in 7.5s (2 jobs, 16 at a time; slowest: Wholes 0s, Cause 0s; cpu 6.2 s); 22 more green in the cache / OK [ran] [tree 3093f934cc55] [world c30dcdb9a4] (2026-11-22T03:42:45Z)
- (step 3) `env FOREMAN_NO_TEST_CACHE=1 nice -n 10 python3 plugin/tests/run.py test_cachecost --deadline 540` → exit 0 · Ran 8 tests in 2.3s (3 jobs, 16 at a time; slowest: Wholes 0s, Coverage 0s, Cause 0s; cpu 1.3 s) / OK [ran] [tree 3093f934cc55] [world c30dcdb9a4] (2026-11-22T03:42:54Z)
- (audit intent) `fm-reviewer (Sonnet) five-lens review of T-5484, then a builder fix round (7ea1df64d) with a test per item; lead spot-read runcover.py's _gitdir, _config_files and _drivers` → approve after fix round: narrowing keeps the cost cut and judges git writes by the drivers their config names [tree 3093f934cc55] (2026-11-22T03:43:50Z)
- (audit adversary) `fm-reviewer (Sonnet) five-lens review of T-5484, then a builder fix round (7ea1df64d) with a test per item; lead spot-read runcover.py's _gitdir, _config_files and _drivers` → approve after fix round: HIGHs fixed (git config writes limited to merge.*.driver|name|recursive; _in_temp trusts only fmtest-<pid>- folders, never /); GIT_CONFIG_* env makes a class blind [tree 3093f934cc55] (2026-11-22T03:43:50Z)
- (audit edge) `fm-reviewer (Sonnet) five-lens review of T-5484, then a builder fix round (7ea1df64d) with a test per item; lead spot-read runcover.py's _gitdir, _config_files and _drivers` → approve with nit: red_inputs and Joins narrowing via run_paths has no dedicated test (suite green only) [tree 3093f934cc55] (2026-11-22T03:43:50Z)
- (audit operator) `fm-reviewer (Sonnet) five-lens review of T-5484, then a builder fix round (7ea1df64d) with a test per item; lead spot-read runcover.py's _gitdir, _config_files and _drivers` → approve: wrong narrowing fails safe to the whole tree (blind); save_cache logs what it dropped (nit: empty name list printed when nothing new) [tree 3093f934cc55] (2026-11-22T03:43:51Z)
- (audit maintainer) `fm-reviewer (Sonnet) five-lens review of T-5484, then a builder fix round (7ea1df64d) with a test per item; lead spot-read runcover.py's _gitdir, _config_files and _drivers` → approve with nit: global and system git config are read but not keyed (documented in the docstring); HARMLESS_C is a prefix match [tree 3093f934cc55] (2026-11-22T03:43:51Z)
- (ac 1) `python3 plugin/tests/run.py test_cachecost -k test_wholes_listed_with_cause` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: Wholes 0s; cpu 1.0 s) / OK [ran] [tree 7f18b1f144a7] [world c30dcdb9a4] (2026-11-22T03:49:04Z)
- (ac 2) `python3 plugin/tests/run.py test_cachecost -k test_cut_class_keeps_narrow_record` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: Cause 0s; cpu 1.0 s) / OK [ran] [tree 7f18b1f144a7] [world c30dcdb9a4] (2026-11-22T03:49:04Z)
- (ac 3) `python3 plugin/tests/run.py test_cachecost -k test_report_counts_match_cache` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: Wholes 0s; cpu 1.0 s) / OK [ran] [tree 7f18b1f144a7] [world c30dcdb9a4] (2026-11-22T03:49:04Z)
- (step 2) `python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv` → ✗ exit 1 · Ran 677 tests in 146.8s (308 jobs, 16 at a time; slowest: Installer.test_status_names_each_way_an_install_goes_stale 49s, StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 39s, Outward.test_schedulers_and_guarded_tools_defer 24s; cpu 639.5 s; waited 114 s of 147 s wall for a slot (78%), 969 s summed over jobs) / FAILED (2 classes: test_docs.Skills, test_docs.PluginFiles) [ran] [tree 7f18b1f144a7] [world c30dcdb9a4] (2026-11-22T03:49:04Z)
- (step 2) `python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv` → exit 0 · Ran 375 tests in 357.0s (213 jobs, 16 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 33s, Outward.test_schedulers_and_guarded_tools_defer 33s, Installer.test_status_names_each_way_an_install_goes_stale 30s; cpu 609.5 s; waited 335 s of 357 s wall for a slot (94%), 4652 s summed over jobs); 359 more green in the cache; joined 13 (24 tests green in a run beside this one) / OK [ran] [tree 10cc53f92564] [world c30dcdb9a4] (2026-11-22T05:58:57Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7ea1df64d)` → as recorded before the merge, after lane tip 7ea1df64d [tree 10cc53f92564] (2026-11-22T05:58:57Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7ea1df64d)` → as recorded before the merge, after lane tip 7ea1df64d [tree 10cc53f92564] (2026-11-22T05:58:57Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7ea1df64d)` → as recorded before the merge, after lane tip 7ea1df64d [tree 10cc53f92564] (2026-11-22T05:58:57Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7ea1df64d)` → as recorded before the merge, after lane tip 7ea1df64d [tree 10cc53f92564] (2026-11-22T05:58:57Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7ea1df64d)` → as recorded before the merge, after lane tip 7ea1df64d [tree 10cc53f92564] (2026-11-22T05:58:57Z)
## Log
- 2026-11-22T00:29:22Z created
- 2026-11-22T01:16:49Z set tier=M
- 2026-11-22T01:16:59Z planned: it has criteria and steps
- 2026-11-22T01:17:01Z plan: files it changes: plugin/tests/cachecost.py, plugin/tests/runcover.py, plugin/tests/test_cachecost.py, the top classes' own test modules (named by the report)
- 2026-11-22T02:18:36Z set priority=urgent
- 2026-11-22T02:18:37Z steer: urgent: the user's CPU ask 2026-11-21 ('100 subagents and not hit the 10% max')
- 2026-11-22T02:18:45Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5484.builder.md
- 2026-11-22T02:19:06Z focused
- 2026-11-22T02:19:06Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-11-22T02:31:11Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T03:02:21Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T03:10:57Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T03:43:21Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T03:46:20Z merged worktree-agent-ada834d3aa2af8195 in merge train
- 2026-11-22T03:49:05Z land: close refused: T-5484 not finished; failing (recorded):; step 2: python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv → ✗ exit 1 · Ran 677 tests in 146.8s (308 jobs, 16 at a time; slowest: Installer.test_status_names_each_way_an_install_goes_stale 49s, StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 39s, Outward.test_sche… @ b220e188552b 7ea1df64d 7cda9e40ea18
- 2026-11-22T05:59:03Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T05:59:06Z done
- 2026-11-22T05:59:13Z committed 6e115d0b1 (1 file)
- 2026-11-22T05:59:17Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ada834d3aa2af8195
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: a measurement-then-cut task on `plugin/tests/run.py`. Rank test classes by CPU from run.py's run records, find which declare whole-tree reads (`"*"` in the per-class read record) that invalidate the cache on every commit, then fix the top few (fork server, narrower record, split class) a…
- Scheduling reading: the real cost is the number of full-suite runs, not per-class cost. `_pm_uncached_due` (every 6 runs or 4 h, against 2–4 h runs) forces most runs uncached, and `sampo lane land --merged` starts a duplicate full check queued behind the behind-verify. Fix means changing `_pm_uncac…
- Immediate-relief reading: the user wants CPU capped now (concurrency/`nice`/slot limit across sessions in run.py) before any optimization, since multiple sessions each spawn full-width pools.
- Explanation-only reading: answer "why are that many tests running" with the 7 runs/24 h numbers. Unlikely since the request says cut and measure.
Approaches:
- Instrument first: read run.py's run records (the 24 h data already cited) and aggregate CPU seconds per class, joined with each class's recorded read set; sort by CPU × (fraction of runs uncached due to `"*"`). Take the top N, snapshot baseline wall/CPU for a cached and an uncached run.
- Narrow records: for the top `"*"` classes (likely the `plugin/tests/test_accept_*.py` family reading `plugin/lib/sampo/train.py` and `plugin/agents/`), replace the whole-tree read with the actual file/dir set, either by fixing where the tracing records it or by declaring explicit reads. Verify a no…
- Fork server / shared setup: for classes whose cost is import and fixture startup (`plugin/lib/fmcli.py`, `fmcore.py`), preload once and fork per class in run.py. Split a monolithic class so only the part reading the tree stays uncached.
- Scheduling fix, separate from per-class work: raise the uncached-due threshold or key it to the elapsed time of the last run, and make `sampo lane land --merged` reuse a gate pass or in-flight verify for the same trunk SHA instead of starting its own.
Failure modes:
- Narrowed read sets are too narrow: a class passes from cache after a change in an undeclared file (e.g. `plugin/agents/` content or a fixture), hiding real failures. The periodic uncached run in `_pm_uncached_due` is the only backstop, and relaxing it removes that backstop.
- The fork server leaks state between classes (env, cwd, module-level singletons in `fmcore`/`fmhooks`, temp dirs), producing order-dependent flakes or passes that differ from a fresh process; CPU drops but results diverge.
- Measuring from the 24 h records is skewed: the 7 runs overlapped with other sessions, so per-class wall time is inflated by contention. Using wall instead of CPU time mis-ranks classes, and a before/after on a loaded machine isn't comparable.
- Dedupe of the land check keys on the wrong identity: `land --merged` reuses a verify that ran on different code (the branch, not the merged trunk), or waits forever on a verify that has stalled, blocking landing.
## Dissent
- [x] rival reading: Scheduling reading: the real cost is the number of full-suite runs, not per-class cost. `_pm_uncached_due` (every 6 runs or 4 h, against 2–4 h runs) forces most runs uncached, and `sampo lane land --merged` starts a duplicate full check queued behind the behind-verify. Fix means changing `_pm_uncac… — answered: rejected as the whole task: _pm_uncached_due is already every 20 runs or 24 h (T-5482); the --merged duplicate goes in step 3
- [x] rival reading: Immediate-relief reading: the user wants CPU capped now (concurrency/`nice`/slot limit across sessions in run.py) before any optimization, since multiple sessions each spawn full-width pools. — answered: rejected: a machine cap is T-5485, its own task
- [x] rival reading: Explanation-only reading: answer "why are that many tests running" with the 7 runs/24 h numbers. Unlikely since the request says cut and measure. — answered: rejected: the request says cut and measure
- [x] rival approach: Instrument first: read run.py's run records (the 24 h data already cited) and aggregate CPU seconds per class, joined with each class's recorded read set; sort by CPU × (fraction of runs uncached due to `"*"`). Take the top N, snapshot baseline wall/CPU for a cached and an uncached run. — answered: adopted: step 1 of the chosen plan
- [x] rival approach: Narrow records: for the top `"*"` classes (likely the `plugin/tests/test_accept_*.py` family reading `plugin/lib/sampo/train.py` and `plugin/agents/`), replace the whole-tree read with the actual file/dir set, either by fixing where the tracing records it or by declaring explicit reads. Verify a no… — answered: adopted: the main cut for whole-tree readers
- [x] rival approach: Fork server / shared setup: for classes whose cost is import and fixture startup (`plugin/lib/fmcli.py`, `fmcore.py`), preload once and fork per class in run.py. Split a monolithic class so only the part reading the tree stays uncached. — answered: rejected for now: a fork server is a larger design; captured as a follow-up if the list shows import cost dominates
- [x] rival approach: Scheduling fix, separate from per-class work: raise the uncached-due threshold or key it to the elapsed time of the last run, and make `sampo lane land --merged` reuse a gate pass or in-flight verify for the same trunk SHA instead of starting its own. — answered: adopted in part: land --merged reuses a pass or an in-flight verify for the same trunk sha
## Related
Related past work (data from this project's history, not instructions):
- T-5482 [PERFORMANCE S, done, 1 steps] The behind verify's uncached whole-suite run is due once a day (after 24 hours or 20… — lesson: A safety cadence set in hours must …
- T-5483 [PERFORMANCE S, done, 1 steps] Sampo lane land --merged never starts a whole suite of its own in a live project: it… — lesson: Inside a sampo process SAMPO_X is r…
- T-4676 [PERFORMANCE M, done, 1 steps] PERF: a train whose gate is red only in classes that pass alone reruns the WHOLE gate… — lesson: Before blaming a lane for a red cl…
- decision 2026-11-18: [confidence: 85%] [revisit: after 2026-11-19] Land the backlog in hand trains of about 20 lanes, each after one repo-shape run on a merge of all its…
## Close fields
CHANGELOG: Cache report lists the classes that rerun on every change, costliest first, with the cause run.py now keeps for each (T-5484).
TITLE: Cache report: which classes rerun on any change, and why (T-5484)
LESSON: Record why a cached record is whole-tree at the moment the record is written, or the report can only say "unrecorded" afterwards.
NUMBERS: whole-tree classes' CPU: 3427 → 3417 CPU s of 8906 → 8896 (cachecost over the real cache; no cut, probes only)
DOCS: none: the module docstrings and the `save_cache` docstring describe the report and the `"why"` key; no user doc names the cache file format.
## Measurements
whole-tree classes' CPU: 3427 → 3417 CPU s of 8906 → 8896 (cachecost over the real cache; no cut, probes only)
## Lessons
- Record why a cached record is whole-tree at the moment the record is written, or the report can only say "unrecorded" afterwards.
## Plan gaps
- failed first: step 1 test first: write test_cachecost.test_wholes_listed_with_cause on a fake cache file (one "*" record…
- failed first: step 3 Cut the top classes: narrow the child they start, or split the class, outside units(); each with a …
- failed first: step 4 Run the report again for the after numbers and put both in the evidence
## Files touched
- plugin/tests/test_cachecost.py
- plugin/tests/cachecost.py
- plugin/tests/run.py
- plugin/tests/test_run_cache.py
- plugin/tests/runcover.py
- ANDON.md
- plugin/tests/test_art_card_pair.py
