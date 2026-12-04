---
id: T-5083
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_pm_behind_checks.py, plugin/lib/sampo/big.py, plugin/lib/sampo/train.py, plugin/tests/test_run.py]
depends_on: []
source: user
created: 2026-11-19T06:10:16Z
updated: 2026-12-03T13:40:15Z
parent: T-4308
big_key: c5
big_sig: 604ad3d7
harness_plan: big
builder_model: haiku
big_base: ce7825e6ef0e45d0ac7f477992906fa5c9797beb
predict_minutes: 66
predict_attempts: 1
plan0_at: 2026-11-19T14:03:11Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_pm_behind_checks.py]
base: 2b73589b7ccded85c4ea91da2528b7c7fd872afa
base_tree: 07c8d01cc3c5d2ca76849f8987e1eecd9c4ed7c3
resolves: [uncommitted@2026-11-25T18:37:35Z, uncommitted@2026-11-25T18:41:20Z]
pilot_for: 2026-12-01T16:52:30Z
review_tree: 91cee67290a2
pilot_tip: 60a0a8c345959309aedfd01d7c4ca31c755b2798
pilot_code: b7b3e25f864d
pilot_ok: [intent:60a0a8c345959309aedfd01d7c4ca31c755b2798, edge:60a0a8c345959309aedfd01d7c4ca31c755b2798]
changes_asked: lane-pilot
changes_asked_tree: 91cee67290a2
pilot_outcome: exception
pilot_done_for: 2026-12-01T16:52:30Z
pilot_done_tip: ac1f5098c54aacc7680a68c7ade8c93e4aede1c5
resolve_reported: cap
run_kept: ~/.claude/foreman/.claude/worktrees/agent-acf1f3f9dfe7938a7
parked_tip: 2d43fd6720685d07be20cbcf6da6f0760281810b
parked_for: T-9477
verify_gaps: []
deferred_to: T-9595
deferred_tree: 91cee67290a2
pilot_inputs: 78f9b55e64fc68e10ecd642a8ace75cd679d35a3d4a135e643341677ac6d1182
changes_asked_at: 2026-12-01T16:57:24Z
pilot_reason: changes needed: intent, adversary, edge after 1 fix round (sampo: refused: T-5083 not accepted, nothing recorded: the close would refuse this lane: edited outside scope [plugin/lib/sampo/lanes.py, plugin/tests/test_pm_behind_checks.py]: plugin/tests/test_run.py, plugin/lib/sampo/train.py, plugin/lib
pilot_done_at: 2026-12-01T16:59:05Z
pilot_exc_tip: ac1f5098c54aacc7680a68c7ade8c93e4aede1c5
pilot_exc_tries: 1
pilot_exc_code: b7b3e25f864d
pilot_exc_at: 2026-12-01T16:59:05Z
---
# The behind gate runs every check the front skipped
## Raw request
> Child c5 of T-4308 (Live at once, proved behind): The behind gate runs every check the front skipped
## Interpretation
T-4308's Design, the interfaces this child touches:
- none names its files: read T-4308's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] a merge recorded with behind checks is verified by the suite and then each behind check on its tree; a red behind check marks the merge red naming the check and it is reverted; a green run writes a pm_full_pass row whose checks names the suite and every behind check; a green HEAD covers pending merges only when their behind checks ran green there too — verify with `python3 plugin/tests/run.py test_pm_behind_checks`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/train.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, docs/map/files-lib-4.md; past FIXes T-3994, T-3995.
## Execution prompt
## Steps
1. [x] pm_record stores behind; pm_verify and _pm_green_at run those checks after the suite in the same worktree; pm_full_pass takes the checks that passed
## Resume here
<!-- auto -->
- 2026-12-02T00:35:21Z steps 1/1 done
- git: worktree-agent-acf1f3f9dfe7938a7; 0 uncommitted
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_pm_behind_checks 2>&1 | tail -40` → exit 0 · Ran 12 tests in 15.8s (1 jobs, 8 at a time; slowest: BehindChecks 3s; cpu 10.0 s) / OK [ran] [tree fe1047dcadfd] [world c30dcdb9a4] (2026-11-19T14:05:58Z)
- (step 1) `python3 plugin/tests/run.py test_pm_behind_checks 2>&1 | tail -40` → exit 0 · Ran 12 tests in 15.8s (1 jobs, 8 at a time; slowest: BehindChecks 3s; cpu 10.0 s) / OK [ran] [tree fe1047dcadfd] [world c30dcdb9a4] (2026-11-19T14:05:58Z)
- (step 1) `python3 plugin/tests/run.py test_pm_behind_checks test_pm_cover_once` → exit 0 · Ran 16 tests in 13.6s (2 jobs, 8 at a time; slowest: BehindChecks 3s, CoverOnce 1s; cpu 9.4 s) / OK [ran] [tree d9a31f0c22f1] [world c30dcdb9a4] (2026-11-19T14:06:22Z)
- (ac 1) `python3 plugin/tests/run.py test_pm_behind_checks` → ✗ exit 1 · Ran 19 tests in 16.3s (1 jobs, 8 at a time; slowest: BehindChecks 6s; cpu 5.8 s) / FAILED (1 classes: test_pm_behind_checks.BehindChecks) [ran] [tree 5124e346aa12] [world c30dcdb9a4] (2026-11-19T14:42:25Z)
- (ac 1) `python3 plugin/tests/run.py test_pm_behind_checks` → exit 0 · Ran 19 tests in 12.2s (19 jobs, 8 at a time; slowest: BehindChecks.test_a_red_behind_check_at_head_is_narrowed_by_the_check_alone_not_a_suite_per_merge 1s, BehindChecks.test_a_head_pass_narrowed_past_a_merge_does_not_cover_it_when_it_has_behind_checks 0s, BehindChecks.test_a_behind_check_that_fails_once_and_passes_again_is_flaky_not_red 0s; cpu 9.1 s; waited 6 s of 12 s wall for a slot (49%), 35 s summed over jobs) / OK [ran] [tree 327a37c11822] [world c30dcdb9a4] (2026-11-19T14:43:44Z)
- (step 1) `python3 plugin/tests/run.py test_pm_behind_checks` → exit 0 · Ran 0 tests in 5.3s (0 jobs, 8 at a time; slowest: ; cpu 2.9 s); 19 more green in the cache / OK [ran] [tree 327a37c11822] [world c30dcdb9a4] (2026-11-19T14:48:03Z)
- (ac 1) `python3 plugin/tests/run.py test_pm_behind_checks` → exit 0 · Ran 25 tests in 10.1s (1 jobs, 8 at a time; slowest: BehindChecks 5s; cpu 7.5 s) / OK [ran] [tree 2b22b79cb20a] [world c30dcdb9a4] (2026-11-19T15:05:37Z)
- (step 1) `python3 plugin/tests/run.py test_pm_behind_checks test_pm_cover_once test_lanes.PostMergeVerify test_lanes.VerifyTimeout` → exit 0 · Ran 0 tests in 3.2s (0 jobs, 8 at a time; slowest: ; cpu 2.5 s); 72 more green in the cache / OK [ran] [tree 2b22b79cb20a] [world c30dcdb9a4] (2026-11-19T15:06:00Z)
- (ac 1) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_pm_behind_checks` → ✗ exit 1 · Ran 28 tests in 18.1s (28 jobs, 8 at a time; slowest: BehindChecks.test_an_inherited_behind_check_does_not_hide_a_later_red_one 1s, BehindChecks.test_ … merge_with_another_behind_check_to_its_own_verify 1s; cpu 9.1 s; waited 14 s of 18 s wall for a slot (75%), 80 s summed over jobs) / FAILED (3 classes: test_pm_behind_checks.BehindChecks.test_a_red_check_that_prints_no_failure_line_is_the_merges_red_not_inherited, test_pm_behind_checks.BehindChecks.test_failure_lines_drop_colour_codes_and_timings, test_pm_behind_checks.BehindChecks.test_the_same_failure_with_other_durations_is_still_inherited) [ran] [tree 7dae7ac7661a] [world c30dcdb9a4] (2026-11-19T15:22:45Z)
- (step 1) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_pm_behind_checks test_pm_cover_once test_lanes.PostMergeVerify test_lanes.VerifyTimeout` → ✗ exit 1 · Ran 75 tests in 320.4s (69 jobs, 8 at a time; slowest: CoverOnce 1s, PostMergeVerify.test_the_real_detached_runner_verifies_a_landed_merge 1s, PostMer … s: a priority run 2 s of 320 s wall) / FAILED (4 classes: test_pm_behind_checks.BehindChecks.test_an_inherited_behind_check_does_not_hide_a_later_red_one, test_pm_behind_checks.BehindChecks.test_a_red_behind_check_marks_the_merge_red_naming_it_and_reverts_it, test_pm_behind_checks.BehindChecks.test_a_behind_check_that_times_out_on_the_parent_leaves_the_merge_pending, test_pm_behind_checks.BehindChecks.test_a_check_after_a_red_one_does_not_run) [ran] [tree 61f9655c1487] [world c30dcdb9a4] (2026-11-19T15:28:17Z)
- (ac 1) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_pm_behind_checks 2>&1 | tail -30` → exit 0 · Ran 28 tests in 5.6s (1 jobs, 8 at a time; slowest: BehindChecks 4s; cpu 4.0 s) / OK [ran] [tree e90d978c64d0] [world c30dcdb9a4] (2026-11-19T15:28:48Z)
- (step 1) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_pm_behind_checks test_pm_cover_once test_lanes.PostMergeVerify test_lanes.VerifyTimeout` → exit 0 · Ran 75 tests in 14.1s (4 jobs, 8 at a time; slowest: PostMergeVerify 6s, BehindChecks 5s, CoverOnce 1s; cpu 9.3 s; waited 12 s of 14 s wall for a slot (83%), 22 s summed over jobs) / OK [ran] [tree e90d978c64d0] [world c30dcdb9a4] (2026-11-19T15:29:04Z)
- (ac 1) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_pm_behind_checks 2>&1 | grep -E "^(FAIL|ERROR):|^Ran|^OK|^FAILED"` → ✗ exit 1 · Ran 35 tests in 6.2s (1 jobs, 8 at a time; slowest: BehindChecks 5s; cpu 4.6 s) / FAILED (1 classes: test_pm_behind_checks.BehindChecks) [ran] [tree 2cfaf335d43f] [world c30dcdb9a4] (2026-11-19T15:43:14Z)
- (ac 1) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_pm_behind_checks 2>&1 | grep -E -A12 "^(FAIL|ERROR):|^Ran|^OK|^FAILED"` → ✗ exit 1 · Ran 35 tests in 5.7s (1 jobs, 8 at a time; slowest: BehindChecks 5s; cpu 4.5 s) / FAILED (1 classes: test_pm_behind_checks.BehindChecks) [ran] [tree b83be99f9101] [world c30dcdb9a4] (2026-11-19T15:43:45Z)
- (ac 1) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_pm_behind_checks 2>&1 | grep -E -A12 "^(FAIL|ERROR):|^Ran|^OK|^FAILED"` → exit 0 · Ran 35 tests in 10.2s (1 jobs, 8 at a time; slowest: BehindChecks 9s; cpu 5.5 s) / OK [ran] [tree e485ae55ca75] [world c30dcdb9a4] (2026-11-19T15:44:25Z)
- (step 1) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_pm_behind_checks test_pm_cover_once test_lanes.PostMergeVerify test_lanes.VerifyTimeout` → exit 0 · Ran 82 tests in 363.5s (76 jobs, 8 at a time; slowest: CoverOnce 1s, BehindChecks.test_a_standing_red_check_is_not_run_on_the_parent_again_for_each_stacked_merge 1s, BehindChecks.test_a_head_pass_narrowed_past_a_merge_does_not_cover_it_when_it_has_behind_checks 1s; cpu 24.7 s; waited 362 s of 364 s wall for a slot (100%), 2262 s summed over jobs; left free slots to others: a priority run 1 s of 364 s wall) / OK [ran] [tree e485ae55ca75] [world c30dcdb9a4] (2026-11-19T15:50:40Z)
- (audit intent) `fm-reviewer 2026-11-19: four review rounds; the last read the whole diff, pm_verify, pm_run, _pm_green_at and _pm_cover and the test names; round-5 fixes f6903f7a2 checked against each finding` → met: a red behind check is doubted by one re-run, judged on the parent, compared by failure lines with non-failure counts dropped, and the later checks still run, including past an inherited suite red [tree e485ae55ca75] (2026-11-19T15:51:30Z)
- (audit adversary) `fm-reviewer 2026-11-19: traced _pm_fail_lines (ANSI, :N, timing, counts, cap) and the _PM_VERDICTS keys against ways a new failure could be excused as inherited` → holds: the cache is keyed by (main, check, commit) and bypassed for reverted merges; both resets are now checked (a failure is judged again, never excused); a capped or silent compare fails closed; only a new failure printing a line identical to a parent line is excused, as the log note says [tree e485ae55ca75] (2026-11-19T15:51:30Z)
- (audit edge) `fm-reviewer 2026-11-19: walked timeouts on the merge and the parent, a lost tree, a failed parent rebuild, the gone path, an empty theirs, cached and uncached verdicts, a failed reset` → met: a timeout is never retried or taken for a red, a lost tree goes to the caller, a failed reset returns the timeout verdict so the merge is judged again, and the tree returns to the merge before later checks [tree e485ae55ca75] (2026-11-19T15:51:31Z)
- (audit operator) `fm-reviewer 2026-11-19: multiplied out runs per red check and read the HEAD-probe path` → met: a red check costs at most 3 runs (merge, re-run, parent) and stacked merges reuse the cached parent verdict, cleared each pass [tree e485ae55ca75] (2026-11-19T15:51:31Z)
- (audit maintainer) `fm-reviewer 2026-11-19: read the helper docstrings, test names and the inherited/red branches` → met: helpers documented, each behaviour named by a test (82 pass, builder's run with FOREMAN_NO_TEST_CACHE=1); :N and timing substitutions can merge parametrised ids (accepted LOW) [tree e485ae55ca75] (2026-11-19T15:51:31Z)
- (step 1) `python3 plugin/tests/run.py test_pm_behind_checks` → ✗ exit 1 · Ran 9 tests in 40.9s (1 jobs, 16 at a time; slowest: BehindChecks 2s; cpu 8.5 s; waited 23 s of 41 s wall for a slot (57%), 23 s summed over jobs) / FAILED (1 classes: test_pm_behind_checks.BehindChecks) [ran] [tree 21d15cbba7ae] [world c30dcdb9a4] (2026-11-21T21:41:00Z)
- (step 1) `python3 plugin/tests/run.py test_pm_behind_checks` → exit 0 · Ran 9 tests in 33.0s (1 jobs, 16 at a time; slowest: BehindChecks 5s; cpu 8.6 s; waited 14 s of 33 s wall for a slot (41%), 14 s summed over jobs) / OK [ran] [tree 620efebbf61b] [world c30dcdb9a4] (2026-11-21T21:45:35Z)
- (step 2) `python3 plugin/tests/run.py test_pm_cover_once test_pm_behind_checks` → exit 0 · Ran 4 tests in 22.3s (1 jobs, 16 at a time; slowest: CoverOnce 2s; cpu 8.5 s); 9 more green in the cache / OK [ran] [tree 620efebbf61b] [world c30dcdb9a4] (2026-11-21T21:46:02Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_pm_behind_checks 2>&1 | tail -80` → ✗ exit 1 · Ran 35 tests in 20.8s (35 jobs, 16 at a time; slowest: BehindChecks.test_a_head_pass_narrowed_past_a_merge_does_not_cover_it_when_it_has_behind_checks … pm_behind_checks.BehindChecks.test_a_standing_red_check_is_not_run_on_the_parent_again_for_each_stacked_merge, test_pm_behind_checks.BehindChecks.test_a_green_head_runs_the_behind_checks_of_every_pending_merge_once, test_pm_behind_checks.BehindChecks.test_a_red_behind_check_at_head_is_narrowed_by_the_check_alone_not_a_suite_per_merge, test_pm_behind_checks.BehindChecks.test_a_flaky_green_head_does_not_cover_a_merge_with_behind_checks, +4 more) [ran] [tree 28c50fe921b7] [world c30dcdb9a4] (2026-11-25T18:38:51Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 534470872692] (2026-11-25T18:52:32Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree e8d1218018ce] (2026-11-25T19:04:20Z)
- (ac 1) `python3 plugin/tests/run.py test_pm_behind_checks` → exit 0 · Ran 36 tests in 79.5s (36 jobs, 14 at a time; slowest: BehindChecks.test_a_standing_red_check_is_not_run_on_the_parent_again_for_each_stacked_merge 2s, BehindChecks.test_a_head_pass_narrowed_past_a_merge_does_not_cover_it_when_it_has_behind_checks 1s, BehindChecks.test_a_narrowed_check_cover_leaves_a_merge_with_another_behind_check_to_its_own_verify 1s; cpu 40.8 s; waited 41 s of 80 s wall for a slot (51%), 487 s summed over jobs; left free slots to others: a priority run 2 s of 80 s wall) / OK [ran] [tree 292dab4b5c3d] [world c30dcdb9a4] (2026-12-01T16:15:33Z)
- (ac 1) `python3 plugin/tests/run.py test_pm_behind_checks` → exit 0 · Ran 0 tests in 17.5s (0 jobs, 14 at a time; slowest: ; cpu 13.0 s); 36 more green in the cache / OK [ran] [tree 292dab4b5c3d] [world c30dcdb9a4] (2026-12-01T16:17:21Z)
- (ac 1) `python3 plugin/tests/run.py test_pm_behind_checks` → ✗ exit 1 · Ran 26 tests in 37.9s (26 jobs, 14 at a time; slowest: BehindChecks.test_a_check_red_on_the_parent_with_the_same_failures_is_still_the_merges_red 2s, … hecks.test_a_red_check_that_prints_no_failure_line_is_the_merges_red_not_inherited 2s, BehindChecks.test_a_behind_check_red_once_is_the_merges_red_with_no_retry 1s; cpu 24.5 s; waited 20 s of 38 s wall for a slot (53%), 243 s summed over jobs) / FAILED (2 classes: test_pm_behind_checks.BehindChecks.test_a_red_behind_check_marks_the_merge_red_naming_it_and_reverts_it, test_pm_behind_checks.BehindChecks.test_a_check_after_a_red_one_does_not_run) [ran] [tree ae4db0810528] [world c30dcdb9a4] (2026-12-01T16:22:47Z)
- (ac 1) `python3 plugin/tests/run.py test_pm_behind_checks` → exit 0 · Ran 26 tests in 52.2s (26 jobs, 14 at a time; slowest: BehindChecks.test_a_head_pass_narrowed_past_a_merge_does_not_cover_it_when_it_has_behind_checks 2s, BehindChecks.test_a_red_behind_check_at_head_is_found_merge_by_merge 2s, BehindChecks.test_a_check_green_at_head_covers_a_merge_that_owes_only_it 2s; cpu 31.6 s; waited 20 s of 52 s wall for a slot (38%), 192 s summed over jobs; left free slots to others: a priority run 6 s of 52 s wall) / OK [ran] [tree fd2cae3dc05c] [world c30dcdb9a4] (2026-12-01T16:24:53Z)
- (ac 1) `python3 plugin/tests/run.py test_pm_behind_checks` → exit 0 · Ran 0 tests in 17.6s (0 jobs, 14 at a time; slowest: ; cpu 13.3 s); 26 more green in the cache / OK [ran] [tree 7e0ab8b41b41a4c65f7f8312183c8ebd849e93ed] [world c30dcdb9a4] (2026-12-01T16:52:51Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 7e0ab8b41b41] (2026-12-01T16:56:37Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 7e0ab8b41b41] (2026-12-01T16:56:38Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 91cee67290a2] (2026-12-01T16:58:50Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 91cee67290a2] (2026-12-01T16:58:51Z)
- (audit adversary) `fm audit run (findings deferred to T-9595)` → ok [tree 91cee67290a2] (2026-12-01T16:58:52Z)
- (ac 1) `python3 plugin/tests/run.py test_pm_behind_checks test_run.ClosureReuse` → exit 0 · Ran 38 tests in 166.3s (38 jobs, 14 at a time; slowest: ClosureReuse.test_only_the_land_skips_on_a_full_run_the_ship_and_the_verify_without_its_switch_run_every_class 7s, ClosureReuse.test_every_site_that_runs_the_suite_names_its_origin_or_is_listed_with_its_reason 7s, ClosureReuse.test_a_class_a_change_turned_red_fails_the_land_and_the_ship_whatever_the_cache_holds 4s; cpu 57.3 s; waited 128 s of 166 s wall for a slot (77%), 1402 s summed over jobs; left free slots to others: a priority run 29 s of 166 s wall) / OK [ran] [tree 91cee67290a2] [world c30dcdb9a4] (2026-12-01T18:01:32Z)
- (step 1) `python3 plugin/tests/run.py test_pm_behind_checks test_pm_cover_once test_lanes.PostMergeVerify` → exit 0 · Ran 48 tests in 59.0s (48 jobs, 14 at a time; slowest: PostMergeVerify.test_a_verify_a_ship_keeps_ending_never_reaches_unverified_and_is_never_red 2s, PostMergeVerify.test_a_cached_or_flaky_or_reverted_run_records_no_full_pass 2s, PostMergeVerify.test_a_docs_only_merge_that_breaks_a_test_reading_its_file_is_reverted 1s; cpu 44.7 s; waited 28 s of 59 s wall for a slot (47%), 298 s summed over jobs); 31 more green in the cache / OK [ran] [tree 91cee67290a2] [world c30dcdb9a4] (2026-12-01T18:02:36Z)
- (step 1) `python3 plugin/tests/run.py test_pm_behind_checks` → exit 0 · Ran 0 tests in 27.1s (0 jobs, 14 at a time; slowest: ; cpu 12.7 s); 27 more green in the cache / OK [ran] [tree 91cee67290a2] [world c30dcdb9a4] (2026-12-02T00:32:35Z)
- (audit intent) `sampo:fm-reviewer aa3d81392e81761b1` → approve with nits, 0 findings [tree 91cee67290a2] (2026-12-02T00:36:07Z)
- (audit adversary) `sampo:fm-reviewer aa3d81392e81761b1` → approve with nits, 1 finding [tree 91cee67290a2] (2026-12-02T00:36:07Z)
- (audit edge) `sampo:fm-reviewer aa3d81392e81761b1` → approve with nits, 0 findings [tree 91cee67290a2] (2026-12-02T00:36:07Z)
- (step 1) `python3 plugin/tests/run.py test_pm_behind_checks` → exit 0 · Ran 0 tests in 37.7s (0 jobs, 14 at a time; slowest: ; cpu 12.9 s); 32 more green in the cache / OK [ran] [tree a263d6a6fa0d] [world c30dcdb9a4] (2026-12-02T00:48:17Z)
## Log
- 2026-11-19T06:10:16Z created
- 2026-11-19T14:02:52Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5083.builder.md
- 2026-11-19T14:03:11Z focused
- 2026-11-19T14:03:11Z predicted from its closes: 66 min, 1 attempt(s)
- 2026-11-19T14:36:55Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-19T15:00:29Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-19T15:20:43Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-19T15:36:04Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-19T15:50:53Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-19T15:51:29Z review nit (LOW) agent-a829d85fe433225a8/plugin/lib/sampo/lanes.py:3804: the :N and timing substitutions merge parametrised ids such as test[a:1] and test[a:2], so a swapped failing case reads as inherited Fix: limit the substitutions to trailing file:line patterns if this shows up
- 2026-11-19T15:51:32Z check started on f6903f7a2 (pid 3112854, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5083.log)
- 2026-11-19T15:59:10Z repo-shape modules green on f6903f7a2: the check runs the rest without the classes
- 2026-11-19T15:59:11Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-20T07:53:43Z batch check of 4 lanes was red on f6903f7a2: each lane is checked alone in turn
- 2026-11-21T21:22:30Z land: parked: conflicts with foreman/build: plugin/lib/sampo/lanes.py
- 2026-11-21T21:35:20Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a829d85fe433225a8 removed, work kept on worktree-agent-a829d85fe433225a8 — recovery 1 of 2: merge conflict
- 2026-11-21T21:35:22Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5083.builder.md
- 2026-11-21T21:36:35Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a16b7434f19116b89: its start point is now this checkout's (was ce7825e6e); work done in the other is not in this diff
- 2026-11-21T21:36:35Z focused
- 2026-11-22T04:01:58Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a16b7434f19116b89 removed, work kept on worktree-agent-a16b7434f19116b89 — recovery 2 of 2: process ended with work uncommitted
- 2026-11-22T04:02:01Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5083.builder.md
- 2026-11-25T18:34:31Z lane: ~/.claude/foreman.lanes/T-5083 on foreman/T-5083
- 2026-11-25T18:34:41Z focused
- 2026-11-25T18:34:47Z focused
- 2026-11-25T18:47:59Z lane pilot: a headless agent resolved the stopped lane; it returns to the review
- 2026-11-25T18:55:13Z lane pilot: changes needed: intent, adversary after 1 fix round (the fix session left a git-ignored file (plugin/lib/sampo/__pycache__/__init__.cpython-314.pyc): never committed, but read by the review and the checks); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-25T18:56:44Z lane pilot: lane pilot resolve gave up on the stopped lane after 2 tries (causes: unknown, unknown): the lane waits for a person
- 2026-11-25T19:14:35Z blocked: Blocked on a guard: every Sampo test run here is refused ('sets TMPDIR … the user decides'), so the verify and gates cannot run. Edits are in: lanes.py _pm_behind_run origin=verify (lease held by eee27bf9 until it finished), test_run.py sites _pm_behind_run, test_train.py ALLOW _pm_behind_settle. Still unverified: test_pm_behind_checks, ClosureReuse, ExcuseSitesKnownRed. AncestorExitCodes (lanepilot.py:281) and RedFirst (test_lanes:8190) are identical on the trunk and not touched by this change. Resume: unblock the guard, run python3 plugin/tests/run.py test_pm_behind_checks test_run test_train test_pm_reopen test_lanes, then the audits and sampo task finish.
- 2026-11-30T04:00:13Z reopened: plugin/tests/run.py changed since it was blocked
- 2026-11-30T04:21:45Z blocked: the lane pilot gave up resolving its park; open findings: (intent): HIGH plugin/lib/sampo/lanes.py:7581 Nothing in the change computes the checks the front skipped or passes them to pm_record, so no merge ever gets a `behind` li / (intent): MEDIUM plugin/lib/sampo/lanes.py:8466 Acceptance criterion 2 says a red behind check marks the merge red and reverts it, but when the same check is already red (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-01T15:59:47Z builder stopped: lane ~/.claude/foreman.lanes/T-5083 removed, work kept on foreman/T-5083
- 2026-12-01T16:00:03Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5083.builder.md
- 2026-12-01T16:12:01Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-acf1f3f9dfe7938a7: its start point is now this checkout's (was 39f7aa73c); work done in the other is not in this diff
- 2026-12-01T16:12:01Z focused
- 2026-12-01T16:12:20Z focused
- 2026-12-01T16:59:05Z lane pilot: changes needed: intent, adversary, edge after 1 fix round (sampo: refused: T-5083 not accepted, nothing recorded: the close would refuse this lane: edited outside scope [plugin/lib/sampo/lanes.py, plugin/tests/test_pm_behind_checks.py]: plugin/tests/test_run.py, plugin/lib/sampo/train.py, plugin/lib
- 2026-12-01T17:00:04Z blocked: the lane pilot gave up resolving its park; open findings: +3 more findings (sampo task show T-5083); the pilot's findings: changes needed: intent, adversary, edge after 1 fix round (sampo: refused: T-5083 not accepted, nothing recorded: the close would refuse this lane: edited outside scope [plugin/lib/sampo/lanes.py, plugin/tests/test_pm_behind_checks.py]: plugin/tests/test_run.py, plugin/lib/sam (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-01T17:56:05Z unblocked: a fixer takes up the lane's open review findings now; no pilot runs for it
- 2026-12-01T17:58:16Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/tests/test_pm_behind_checks.py', 'plugin/lib/sampo/big.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_run.py']
- 2026-12-01T17:58:18Z steer: scope widened to big.py, train.py, test_run.py: the big close and the train are the two writers of pm_record and must pass behind=; test_run.py registers _pm_behind_run as a verify-phase runner
- 2026-12-01T17:58:31Z focused
- 2026-12-01T18:02:44Z scope: big.py (_record) and train.py (_run) are pm_record's two callers and must pass behind=; test_run.py lists the new _pm_behind_run runner
- 2026-12-02T11:12:00Z blocked: T-5083 stopped a third time (stalled 15+ min) after 2 recoveries: attempt 1 at 2026-12-01T17:57:40Z (?); attempt 2 at 2026-12-02T00:30:42Z (?)
- 2026-12-03T05:33:06Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-acf1f3f9dfe7938a7 (branch foreman/T-5083, worktree-agent-acf1f3f9dfe7938a7 kept: not merged)
- 2026-12-03T05:34:26Z unblocked
- 2026-12-03T05:38:22Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5083.builder.md
- 2026-12-03T07:11:59Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_26d65610-899-100: its start point is now this checkout's (was f2316e74e); work done in the other is not in this diff
- 2026-12-03T07:11:59Z focused
- 2026-12-03T07:12:42Z focused
- 2026-12-03T13:40:15Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_26d65610-899-100 (branch foreman/T-5083 kept: not merged)
## Follow-ups captured
- [ ] FEATURE: T-6221 follow-ups (it landed with these open): (1) MEDIUM intent: near the cap sampo next puts in-flight lanes first (cmd_next unchanged); (2) LOW edge lanes.py:5680: resume() with a missing branch passes resume_branch=None after removing … (f-2f292eb6 discovered) — whole text: audits/T-5083.finding-2f292eb6.md
- [ ] FEATURE: Edit hook enforces leases per file while lease pre-claim notes call function-level claims advisory: T-6354's builder (different function in lanes.py) was refused by T-6361's file lease and stopped. Enforce at the claimed granularity, or sa… (f-02050fa2 discovered) — whole text: audits/T-5083.finding-02050fa2.md
- [ ] FEATURE: T-5083 follow-up: no production caller passes pm_record(behind=) yet; the front-skip source (which checks the lane's pre-merge gate skipped) must feed it (train.py:2967, big.py:1500, lanes.py pm_record caller) (f-381d0255 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-5086 [FEATURE M, planned, 1 steps] A red behind run is pinned from recorded reach, with no bisection
- T-5084 [FEATURE M, planned, 1 steps] Livegate: what a live-mode train runs in front
- T-5088 [FEATURE M, planned, 2 steps] A guard or gate that raises on the live tree is answered by the green tree
- decision 2026-11-03: [cites: user steer: read SAMPO.md (RENAME, NOW)] [check: python3 plugin/tests/run.py test_rename_scan] Rename Foreman to Sampo per SAMPO.md: aliases…
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, plugin/tests/test_lane_overlap.py, …
## Close fields
CHANGELOG: The post-merge verify runs each behind check on a merge's tree after the suite and reverts a merge whose check is red, but a red check that is red on the merge's parent too and prints no new failure line is inherited, not reverted; the compare ignores colour codes, timings and non-failure counts, checks its resets, runs past an inherited suite red, and fails closed on a silent red or past 2000 failure lines (T-5083).
TITLE: The behind gate runs every check the front skipped and reverts only a merge's own red (T-5083)
LESSON: A green run that stands in for other merges must have run everything those merges are owed; and a compare that excuses a red must normalise every moving number and fail closed whenever it cannot compare.
NUMBERS: none: a gate behaviour change; no metric measured
DOCS: none: internal verify mechanics with no user-facing doc line; the behaviour is described in the code docstrings and T-4308's Design
WHY-NOT-CAUGHT: none: earlier rounds tested failure-count and silent-output variants only; passing-count noise and failing resets were found in review and are now tested.
## Preflight
Changed in scope since this was planned (2026-11-19): plugin/lib/sampo/big.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/tests/test_run.py; re-ground the plan against them before editing
