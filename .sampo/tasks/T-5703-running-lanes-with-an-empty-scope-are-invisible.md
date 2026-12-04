---
id: T-5703
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/lane_overlap.py, plugin/tests/test_lane_overlap.py]
depends_on: []
source: followup
created: 2026-11-22T06:20:58Z
updated: 2026-12-02T14:59:55Z
base: 9060bbf7f5d04f0af64d9ccab69dbfabacc4f519
base_tree: ccf71c3514cf2c810fcd308ed11cda1b755f2307
predict_minutes: 32
predict_attempts: 1
plan0_at: 2026-12-02T08:28:33Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lane_overlap.py]
builder_model: haiku
review_tree: 787fd00bafb9
changes_asked: a2734099fc32e2e95
changes_asked_at: 2026-12-02T09:39:05Z
changes_asked_tree: acad65f3f440
recoveries: [run_unfinished@2026-12-02T09:28:48Z]
ptier: normal
ptier_why: claimed M; 162 changed lines
verified: strong
unproven: [perf-typed]
builder_returned: 2026-12-02T09:56:10Z
returned_tip: f044a7a046a75a1df6381bbcbc6d1209905ff73f
reviewed_tip: b1a41e03b8a47333b972bc1219ce329b9dbfbf69
accepted_tip: b1a41e03b8a47333b972bc1219ce329b9dbfbf69
accepted_at: 1796206103.6
pilot_outcome: accepted
pilot_reason: 
deferred_to: T-9999
deferred_tree: 787fd00bafb9
lane_stop: merged 2026-12-02T14:59:46Z
lane_stop_tip: b1a41e03b8a47333b972bc1219ce329b9dbfbf69
---
# Running lanes with an empty scope are invisible to brief --ready's overlap hold…
## Raw request
> Running lanes with an empty scope are invisible to brief --ready's overlap hold (T-5479): fall back to lane_overlap.facts (the files the lane's branch already touched) for a working lane with no concrete scope
## Interpretation
Reading 1 (chosen): a working lane whose scope is empty is invisible to brief --ready's overlap hold (T-5479). In brief_ready's claim loop (plugin/lib/sampo/lanes.py, the for x in briefs loop over open_ids near line 6436), concrete(x) at lanes.py:6428 returns nothing for an empty scope, so claimed holds no path and a ready brief that touches the lane's branch files is released. Fix: fall back to the files the lane's branch already touched, from lane_overlap.facts (plugin/lib/sampo/lane_overlap.py:62). Reading 2 (ruled out): require scope at lane start. Ruled out: the task text says the scope is often unknown until the builder has run, so the requirement adds a turn and leaves the same gap.
## Assumptions (confidence)
## Acceptance criteria
- [x] a working lane with an empty scope holds a ready brief that touches a file its branch changed (class EmptyScopeHold, added to plugin/tests/test_lane_overlap.py) — verify with `python3 plugin/tests/run.py test_lane_overlap -k EmptyScopeHold`
- [x] a working lane with a set scope holds as before (existing class Lanes in plugin/tests/test_lanes.py) — verify with `python3 plugin/tests/run.py test_lanes -k Lanes`
## Non-goals
## Approach (options → choice → why)
1. use-what-exists: in the claim loop, for a lane in working (from _slots, lanes.py:6280, called in brief_ready) whose concrete(x) is empty and whose meta lane path is set, claim lane_overlap.facts(lane, base)['files'], where base is git rev-parse HEAD of p.root (the same base lane_overlap.scan uses, lane_overlap.py:137-139). Likely outcome: a working lane holds the files its commits and edits touch. Fails if: facts returns unscanned (lane_overlap.py:58, a diff over MAX_LINES), so nothing is held there, which is today's behaviour. 2. reuse scan: call lane_overlap.scan(p.root, rows) once per brief --ready run and claim each open lane's files. Likely outcome: the same hold with one git pass shared with lane list (lanes.py:1273). Fails if: it runs on every brief run, even when no lane has an empty scope, so it adds cost where option 1 adds none. 3. do-less: document that an empty-scope lane is invisible and ask builders to fill scope at start. Likely outcome: the overlap bug stays. Rejected. Choice 1 (80%): the fallback runs only for an empty-scope working lane, so the cost is paid only where the hold is blind.
## Risks and rollback
facts on a fresh branch returns nothing, so the hold matches today's behaviour there. Rollback: remove the fallback branch.
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/train.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, CHANGELOG.md; past FIXes T-5906, T-5907, T-6332, T-6548, T-6745.
## Execution prompt
## Steps
1. [x] Red first: in plugin/tests/test_lane_overlap.py add class EmptyScopeHold(Repo) (Repo is at line 72). Set up one working lane with a builder and an empty scope whose branch commits plugin/x.py, and one planned brief whose scope is plugin/x.py. Assert brief --ready refuses the brief and names the lane as the owner. It fails now because claimed ignores the lane.
2. [x] In plugin/lib/sampo/lanes.py claim loop (the for x in briefs loop over open_ids, near line 6436): for x in working with no concrete scope and a lane path, claim the files from lane_overlap.facts(lane, base)['files'], where base is the trunk HEAD of p.root. Do not change the path for lanes with a set scope.
3. [x] Edge: a lane with no commits yet, or an unscanned one, holds nothing, as today. Add a case to EmptyScopeHold that asserts this.
4. [x] Run test_lane_overlap -k EmptyScopeHold and test_lanes -k Lanes, then sampo check --affected on the touched files.
## Resume here
<!-- auto -->
- 2026-12-02T09:38:12Z steps 4/4 done
- git: foreman/T-5703; 3 uncommitted: plugin/lib/sampo/lane_overlap.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lane_overlap.py
- touched since last checkpoint: plugin/tests/test_lane_overlap.py, plugin/lib/sampo/lane_overlap.py
## Docs impact
none: an internal hold in brief --ready; no user-facing text or doc describes the claim loop; the --no-renames change shows in OVERLAP lines as the rename's old and new names, which no doc lists
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lane_overlap -k EmptyScopeHold 2>&1 | tail -20` → ✗ exit 1 · Ran 1 tests in 4.1s (1 jobs, 14 at a time; slowest: EmptyScopeHold 1s; cpu 1.9 s) / FAILED (1 classes: test_lane_overlap.EmptyScopeHold) [ran] [tree cb704eee8a20] [world c30dcdb9a4] (2026-12-02T08:30:14Z)
- (step 1) `python3 plugin/tests/run.py test_lane_overlap -k EmptyScopeHold` → ✗ exit 1 · Ran 1 tests in 4.4s (1 jobs, 14 at a time; slowest: EmptyScopeHold 1s; cpu 1.8 s) / FAILED (1 classes: test_lane_overlap.EmptyScopeHold) [ran] [tree cb704eee8a20] [world c30dcdb9a4] (2026-12-02T08:30:23Z)
- (step 2) `python3 plugin/tests/run.py test_lane_overlap -k EmptyScopeHold` → exit 0 · Ran 3 tests in 25.4s (1 jobs, 14 at a time; slowest: EmptyScopeHold 3s; cpu 2.7 s; waited 20 s of 25 s wall for a slot (79%), 20 s summed over jobs) / OK [ran] [tree 1e265e8807f6] [world c30dcdb9a4] (2026-12-02T08:51:58Z)
- (step 3) `python3 plugin/tests/run.py test_lane_overlap -k EmptyScopeHold` → exit 0 · Ran 3 tests in 4.9s (1 jobs, 14 at a time; slowest: EmptyScopeHold 2s; cpu 2.6 s) / OK [ran] [tree 1e265e8807f6] [world c30dcdb9a4] (2026-12-02T08:52:05Z)
- (step 4) `python3 plugin/tests/run.py test_lanes -k Lanes --deadline 500` → exit 0 · Ran 217 tests in 169.8s (2 jobs, 14 at a time; slowest: Lanes 168s, BoardLanes 3s; cpu 95.9 s; waited 20 s of 170 s wall for a slot (12%), 20 s summed over jobs) / OK [ran] [tree 1e265e8807f6] [world c30dcdb9a4] (2026-12-02T08:54:56Z)
- (step 2) `python3 plugin/tests/run.py test_lane_overlap -k EmptyScopeHold` → exit 0 · Ran 5 tests in 9.4s (1 jobs, 14 at a time; slowest: EmptyScopeHold 4s; cpu 3.4 s) / OK [ran] [tree 4459300e07ca] [world c30dcdb9a4] (2026-12-02T09:11:10Z)
- (step 3) `python3 plugin/tests/run.py test_lane_overlap -k EmptyScopeHold` → exit 0 · Ran 5 tests in 25.5s (1 jobs, 14 at a time; slowest: EmptyScopeHold 4s; cpu 3.4 s; waited 20 s of 25 s wall for a slot (78%), 20 s summed over jobs) / OK [ran] [tree 4459300e07ca] [world c30dcdb9a4] (2026-12-02T09:11:37Z)
- (step 4) `python3 plugin/tests/run.py test_lanes -k Lanes --deadline 500` → exit 0 · Ran 217 tests in 178.7s (2 jobs, 14 at a time; slowest: Lanes 174s, BoardLanes 3s; cpu 95.9 s; waited 20 s of 179 s wall for a slot (11%), 23 s summed over jobs) / OK [ran] [tree 4459300e07ca] [world c30dcdb9a4] (2026-12-02T09:14:38Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_overlap -k EmptyScopeHold` → exit 0 · Ran 5 tests in 12.0s (1 jobs, 14 at a time; slowest: EmptyScopeHold 3s; cpu 3.3 s; waited 7 s of 12 s wall for a slot (59%), 7 s summed over jobs) / OK [ran] [tree 4459300e07ca] [world c30dcdb9a4] (2026-12-02T09:14:51Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k Lanes --deadline 500` → exit 0 · Ran 217 tests in 142.3s (215 jobs, 14 at a time; slowest: Lanes.test_another_lanes_merge_of_a_proved_file_asks_no_proof 5s, Lanes.test_finish_after_two_other_merges_has_no_audit_gap 5s, Lanes.test_another_lanes_merge_is_not_this_tasks_scope_or_stale_audit 5s; cpu 152.6 s; waited 140 s of 142 s wall for a slot (98%), 1592 s summed over jobs; left free slots to others: a priority run 3 s of 142 s wall) / OK [ran] [tree 4459300e07ca] [world c30dcdb9a4] (2026-12-02T09:17:15Z)
- (step 2) `python3 plugin/tests/run.py test_lane_overlap -k EmptyScopeHold` → exit 0 · Ran 6 tests in 23.2s (6 jobs, 14 at a time; slowest: EmptyScopeHold.test_a_lane_that_only_changed_hub_files_holds_nothing 1s, EmptyScopeHold.test_a_working_lane_with_no_commits_holds_nothing_as_before 1s, EmptyScopeHold.test_a_lane_that_waits_on_its_merge_with_an_empty_scope_still_holds_the_files_it_changed 1s; cpu 4.8 s; waited 20 s of 23 s wall for a slot (87%), 114 s summed over jobs) / OK [ran] [tree 32b9857c4d0a] [world c30dcdb9a4] (2026-12-02T09:22:57Z)
- (step 3) `python3 plugin/tests/run.py test_lane_overlap -k EmptyScopeHold` → exit 0 · Ran 6 tests in 23.2s (6 jobs, 14 at a time; slowest: EmptyScopeHold.test_a_working_lane_with_no_commits_holds_nothing_as_before 1s, EmptyScopeHold.test_a_lane_that_only_changed_hub_files_holds_nothing 1s, EmptyScopeHold.test_a_lane_with_a_glob_only_scope_holds_what_its_branch_changed 1s; cpu 4.8 s; waited 20 s of 23 s wall for a slot (87%), 69 s summed over jobs) / OK [ran] [tree 32b9857c4d0a] [world c30dcdb9a4] (2026-12-02T09:23:22Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_overlap -k EmptyScopeHold` → exit 0 · Ran 6 tests in 23.3s (6 jobs, 14 at a time; slowest: EmptyScopeHold.test_a_lane_that_only_changed_hub_files_holds_nothing 1s, EmptyScopeHold.test_a_lane_with_a_glob_only_scope_holds_what_its_branch_changed 1s, EmptyScopeHold.test_a_lane_that_waits_on_its_merge_with_an_empty_scope_still_holds_the_files_it_changed 1s; cpu 4.9 s; waited 20 s of 23 s wall for a slot (86%), 78 s summed over jobs) / OK [ran] [tree 32b9857c4d0a] [world c30dcdb9a4] (2026-12-02T09:23:47Z)
- (step 4) `python3 plugin/tests/run.py test_lanes -k Lanes --deadline 500` → exit 0 · Ran 217 tests in 210.3s (2 jobs, 14 at a time; slowest: Lanes 188s, BoardLanes 3s; cpu 97.0 s; waited 20 s of 210 s wall for a slot (10%), 40 s summed over jobs) / OK [ran] [tree 32b9857c4d0a] [world c30dcdb9a4] (2026-12-02T09:27:19Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k Lanes --deadline 500` → exit 0 · Ran 217 tests in 180.7s (2 jobs, 14 at a time; slowest: Lanes 175s, BoardLanes 3s; cpu 96.6 s) / OK [ran] [tree e8f4044b9bc4] [world c30dcdb9a4] (2026-12-02T09:30:21Z)
- (step 1) `python3 plugin/tests/run.py test_lane_overlap -k EmptyScopeHold` → exit 0 · Ran 7 tests in 11.8s (1 jobs, 14 at a time; slowest: EmptyScopeHold 7s; cpu 4.3 s) / OK [ran] [tree acad65f3f440] [world c30dcdb9a4] (2026-12-02T09:34:11Z)
- (step 2) `python3 plugin/tests/run.py test_lane_overlap -k EmptyScopeHold` → exit 0 · Ran 7 tests in 7.9s (1 jobs, 14 at a time; slowest: EmptyScopeHold 6s; cpu 4.2 s) / OK [ran] [tree acad65f3f440] [world c30dcdb9a4] (2026-12-02T09:34:21Z)
- (step 3) `python3 plugin/tests/run.py test_lane_overlap -k EmptyScopeHold` → exit 0 · Ran 7 tests in 10.9s (1 jobs, 14 at a time; slowest: EmptyScopeHold 6s; cpu 4.2 s) / OK [ran] [tree acad65f3f440] [world c30dcdb9a4] (2026-12-02T09:34:34Z)
- (step 1) `python3 plugin/tests/run.py test_lane_overlap -k EmptyScopeHold` → exit 0 · Ran 8 tests in 23.7s (8 jobs, 14 at a time; slowest: EmptyScopeHold.test_a_lane_that_only_changed_hub_files_holds_nothing 1s, EmptyScopeHold.test_a_working_lane_with_no_commits_holds_nothing_as_before 1s, EmptyScopeHold.test_a_lane_that_renamed_a_file_still_holds_the_old_name 1s; cpu 6.1 s; waited 20 s of 24 s wall for a slot (85%), 143 s summed over jobs) / OK [ran] [tree 45d688f9b4f0] [world c30dcdb9a4] (2026-12-02T09:43:59Z)
- (step 2) `python3 plugin/tests/run.py test_lane_overlap -k EmptyScopeHold` → exit 0 · Ran 8 tests in 23.5s (8 jobs, 14 at a time; slowest: EmptyScopeHold.test_a_lane_that_only_changed_hub_files_holds_nothing 1s, EmptyScopeHold.test_a_lane_with_a_glob_only_scope_holds_nothing_as_before 1s, EmptyScopeHold.test_a_working_lane_with_an_empty_scope_holds_a_ready_brief_that_touches_a_file_its_branch_changed 1s; cpu 6.3 s; waited 20 s of 24 s wall for a slot (86%), 161 s summed over jobs; left free slots to others: a priority run 2 s of 24 s wall) / OK [ran] [tree 45d688f9b4f0] [world c30dcdb9a4] (2026-12-02T09:44:25Z)
- (step 3) `python3 plugin/tests/run.py test_lane_overlap -k EmptyScopeHold` → exit 0 · Ran 8 tests in 23.5s (8 jobs, 14 at a time; slowest: EmptyScopeHold.test_a_lane_that_only_changed_hub_files_holds_nothing 1s, EmptyScopeHold.test_a_working_lane_with_no_commits_holds_nothing_as_before 1s, EmptyScopeHold.test_a_lane_that_waits_on_its_merge_with_an_empty_scope_still_holds_the_files_it_changed 1s; cpu 6.2 s; waited 20 s of 24 s wall for a slot (86%), 138 s summed over jobs) / OK [ran] [tree 45d688f9b4f0] [world c30dcdb9a4] (2026-12-02T09:44:50Z)
- (step 4) `python3 plugin/tests/run.py test_lanes -k Lanes --deadline 500` → exit 0 · Ran 217 tests in 154.9s (215 jobs, 14 at a time; slowest: Lanes.test_two_lanes_keep_their_focus_through_each_others_focus_check_and_pause 6s, Lanes.test_another_lanes_merge_of_a_proved_file_asks_no_proof 5s, Lanes.test_rm_keeps_a_lane_whose_cargo_config_holds_anything_else 5s; cpu 154.3 s; waited 152 s of 155 s wall for a slot (98%), 1702 s summed over jobs; left free slots to others: a priority run 7 s of 155 s wall) / OK [ran] [tree 45d688f9b4f0] [world c30dcdb9a4] (2026-12-02T09:47:26Z)
- `python3 plugin/tests/run.py test_lane_overlap -k EmptyScopeHold` → exit 0 · Ran 8 tests in 23.5s (8 jobs, 14 at a time; slowest: EmptyScopeHold.test_a_lane_that_only_changed_hub_files_holds_nothing 1s, EmptyScopeHold.test_a_lane_with_a_glob_only_scope_holds_nothing_as_before 1s, EmptyScopeHold.test_a_working_lane_with_no_commits_holds_nothing_as_before 1s; cpu 6.2 s; waited 20 s of 24 s wall for a slot (86%), 134 s summed over jobs; left free slots to others: a priority run 3 s of 24 s wall) / OK [ran] [tree 45d688f9b4f0] [world c30dcdb9a4] (2026-12-02T09:47:52Z)
- `python3 plugin/tests/run.py test_lanes -k Lanes --deadline 500` → exit 0 · Ran 217 tests in 185.3s (215 jobs, 14 at a time; slowest: Lanes.test_two_lanes_keep_their_focus_through_each_others_focus_check_and_pause 6s, Lanes.test_finish_after_two_other_merges_has_no_audit_gap 6s, Lanes.test_another_lanes_merge_of_a_proved_file_asks_no_proof 6s; cpu 157.1 s; waited 182 s of 185 s wall for a slot (98%), 2196 s summed over jobs; left free slots to others: a priority run 9 s of 185 s wall) / OK [ran] [tree 45d688f9b4f0] [world c30dcdb9a4] (2026-12-02T09:50:58Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_overlap -k EmptyScopeHold` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T09:47:52Z [ran] [tree 45d688f9b4f0] [world c30dcdb9a4] (2026-12-02T09:54:54Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k Lanes` → exit 0 · Ran 217 tests in 154.9s (215 jobs, 14 at a time; slowest: Lanes.test_another_lanes_merge_of_a_proved_file_asks_no_proof 5s, Lanes.test_finish_after_two_other_merges_has_no_audit_gap 5s, Lanes.test_tidy_sweeps_stale_lanes 5s; cpu 154.4 s; waited 151 s of 155 s wall for a slot (97%), 1743 s summed over jobs; left free slots to others: a priority run 4 s of 155 s wall) / OK [ran] [tree 45d688f9b4f0] [world c30dcdb9a4] (2026-12-02T09:54:54Z)
- (audit intent) `reviewer pass (sampo:fm-reviewer, one round on the full diff); each finding checked against the code and the logged decisions; fixed ones test-first (red seen before each fix), the rest filed as T-9992 to T-9995; test runs: test_lane_overlap 31/31 OK, test_lanes -k Lanes 217/217 OK, cache off` → fixed: a glob-only scope now holds nothing, per the logged decision (08:58); EmptyScopeHold glob test flipped red then green; hub files excluded from holds (tested); waiting and stalled lanes hold, named and tested [tree 45d688f9b4f0] (2026-12-02T09:54:54Z)
- (audit adversary) `reviewer pass (sampo:fm-reviewer, one round on the full diff); each finding checked against the code and the logged decisions; fixed ones test-first (red seen before each fix), the rest filed as T-9992 to T-9995; test runs: test_lane_overlap 31/31 OK, test_lanes -k Lanes 217/217 OK, cache off` → fixed: lane_overlap git calls drop inherited GIT_* (red test with a bogus GIT_DIR, then green); no auth, crypto, secret or deserialization surface touched [tree 45d688f9b4f0] (2026-12-02T09:54:54Z)
- (audit edge) `reviewer pass (sampo:fm-reviewer, one round on the full diff); each finding checked against the code and the logged decisions; fixed ones test-first (red seen before each fix), the rest filed as T-9992 to T-9995; test runs: test_lane_overlap 31/31 OK, test_lanes -k Lanes 217/217 OK, cache off` → fixed: rename detection hid a.py, --no-renames now lists both names (red then green); no-commit, unscanned and hub-only lanes hold nothing (tested). Filed: over-5000-line lane holds nothing silently (T-9992, the brief's decided unscanned behaviour), quoted path names (T-9993), main_worktree None base (T-9994), _git duplication (T-9995) [tree 45d688f9b4f0] (2026-12-02T09:54:54Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_overlap -k EmptyScopeHold` → exit 0 · Ran 8 tests in 9.6s (8 jobs, 14 at a time; slowest: EmptyScopeHold.test_a_lane_with_a_glob_only_scope_holds_nothing_as_before 1s, EmptyScopeHold.test_a_lane_that_only_changed_hub_files_holds_nothing 1s, EmptyScopeHold.test_a_working_lane_with_no_commits_holds_nothing_as_before 1s; cpu 5.9 s; waited 6 s of 10 s wall for a slot (62%), 22 s summed over jobs) / OK [ran] [tree 09b965df9a5db2a5b77180d328f56c559de843b7] [world c30dcdb9a4] (2026-12-02T09:59:28Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k Lanes` → exit 0 · Ran 217 tests in 183.2s (215 jobs, 14 at a time; slowest: Lanes.test_two_lanes_keep_their_focus_through_each_others_focus_check_and_pause 6s, Lanes.test_rm_keeps_a_lane_whose_cargo_config_holds_anything_else 6s, Lanes.test_finish_after_two_other_merges_has_no_audit_gap 5s; cpu 155.7 s; waited 181 s of 183 s wall for a slot (99%), 2100 s summed over jobs; left free slots to others: a priority run 7 s of 183 s wall) / OK [ran] [tree 09b965df9a5db2a5b77180d328f56c559de843b7] [world c30dcdb9a4] (2026-12-02T09:59:28Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_overlap -k EmptyScopeHold` → exit 0 · reused: passed on this lane tree before (09b965df9) [ran] [tree 09b965df9a5db2a5b77180d328f56c559de843b7] [world c30dcdb9a4] (2026-12-02T10:02:11Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k Lanes` → exit 0 · Ran 217 tests in 269.8s (215 jobs, 14 at a time; slowest: Lanes.test_two_lanes_keep_their_focus_through_each_others_focus_check_and_pause 14s, Lanes.test_rm_keeps_a_lane_whose_cargo_config_holds_anything_else 14s, Lanes.test_tidy_sweeps_stale_lanes 13s; cpu 162.3 s; waited 265 s of 270 s wall for a slot (98%), 3001 s summed over jobs; left free slots to others: a priority run 6 s of 270 s wall) / OK [ran] [tree 09b965df9a5db2a5b77180d328f56c559de843b7] [world c30dcdb9a4] (2026-12-02T10:02:11Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 09b965df9a5d] (2026-12-02T10:03:53Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 09b965df9a5d] (2026-12-02T10:03:54Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 787fd00bafb9] (2026-12-02T10:06:22Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 787fd00bafb9] (2026-12-02T10:06:23Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 787fd00bafb9] (2026-12-02T10:06:24Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 787fd00bafb9] (2026-12-02T10:07:33Z)
- (audit adversary) `fm audit run (findings deferred to T-9999)` → ok [tree 787fd00bafb9] (2026-12-02T10:07:34Z)
- (audit edge) `fm audit run (findings deferred to T-9999)` → ok [tree 787fd00bafb9] (2026-12-02T10:07:36Z)
## Log
- 2026-11-22T06:20:58Z created
- 2026-12-01T03:51:27Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/tests/test_lane_overlap.py']
- 2026-12-02T08:28:30Z lane: ~/.claude/foreman.lanes/T-5703 on foreman/T-5703
- 2026-12-02T08:28:33Z focused
- 2026-12-02T08:28:33Z predicted from its closes: 32 min, 1 attempt(s)
- 2026-12-02T08:28:54Z focused
- 2026-12-02T08:30:49Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/lane_overlap.py', 'plugin/tests/test_lane_overlap.py']
- 2026-12-02T08:30:52Z steer: scope widened to plugin/lib/sampo/lane_overlap.py: the fallback needs the main checkout's HEAD as lane_overlap.head (the base scan() already reads), shared, not duplicated in lanes.py
- 2026-12-02T09:51:46Z follow-ups settled: f-117aa037 dropped
- 2026-12-02T09:51:47Z follow-ups settled: f-47b4bb38 dropped
- 2026-12-02T09:51:48Z follow-ups settled: f-d4472648 dropped
- 2026-12-02T09:51:48Z follow-ups settled: f-1d36d9ba dropped
- 2026-12-02T09:51:50Z follow-ups settled: f-f4e83507 captured T-9996
- 2026-12-02T09:55:28Z done
- 2026-12-02T09:55:41Z committed 5ac3170ce7 (4 files)
- 2026-12-02T09:56:10Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T10:57:49Z land: parked: its change lands in plugin/lib/sampo/lane_overlap.py::* (task T-8412 (session e43fecc5)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-02T14:59:46Z merged foreman/T-5703 in merge train
- 2026-12-02T14:59:55Z lane removed: ~/.claude/foreman.lanes/T-5703
## Follow-ups captured
- [captured T-9996] PERFORMANCE: a conflict-resolved trunk merge re-reviews the lane's whole change, not only the resolved hunks (T-6021 asked for hunk-only re-review; lanes.py _reviewed_why) (f-f4e83507 discovered)
- [dropped: filed as T-9992] FIX: FIX: lane_overlap.holds of an empty-scope lane over 5000 changed lines holds nothing silently; the unscanned cap drops names that holds could still list (uncapped git diff --name-only -z for holds only, overlap keeps the cap) (T-5703 revie… (f-117aa037 folded) — whole text: audits/T-5703.finding-117aa037.md
- [dropped: filed as T-9993] FIX: FIX: git's quoted path names (a "quote" or control char in a file name) are skipped by _added's header regex, so an open lane's such file is never held or paired; use -z name lists (T-5703 review) (f-47b4bb38 folded)
- [dropped: filed as T-9994] FIX: FIX: brief --ready's hold base falls back to the caller's HEAD when core.main_worktree is None (a submodule lane run from inside it): base from core._gitfile_main and skip the hold when it does not resolve (T-5703 review) (f-d4472648 folded)
- [dropped: filed as T-9995] CLEAN: CLEAN: lane_overlap._git duplicates core._git with different env and timeout handling; one shared git helper (T-5703 review) (f-1d36d9ba folded)
## Related
Related past work (data from this project's history, not instructions):
- T-8697 [FIX L, blocked, 3 steps] Returned-and-stuck lanes: record why builders stop, measure the backlog honestly — lesson: A read cap that ends the start search must no…
- T-9715 [FIX M, active, 2 steps] A runner near its --max leaves its free slots empty while runnable work waits, and nothing can raise a live run's cap — lesson: a finish …
- T-8276 [FIX M, done, 8 steps] Batch: Sampo task step ID list adds a step nam…; Sampo lane rm ignores --dry: 'sampo lan…; T-6925 is status done while … — lesson: a cherry…
- decision 2026-11-30: [confidence: 4%] --new honoured on the discovered/followup fold path; the scope-append tightening (one shared file is not enough) not built
- the similar finished task took 8 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, plugin/tests/test_lane_brief.py, plug…
## Preflight
Changed in scope since this was planned (2026-11-22): plugin/lib/sampo/lanes.py; re-ground the plan against them before editing
## Measurements
brief --ready hold cost per open no-scope lane: 0 ms (no git call) → 131.7 ms (4 git spawns: merge-base, shortstat, diff -U0, ls-files; measured with plugin/lib facts() on the lane, 3 changed files; host load ~43, so inflated)
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- A no-scope fallback must test for a named scope, not for concrete paths: a glob-only scope has no concrete path and still names work. Rename detection hides the old name of a moved file, so a lane's diff needs --no-renames to list it.
## Plan gaps
- failed first: step 1 Red first: in plugin/tests/test_lane_overlap.py add class EmptyScopeHold(Repo) (Repo is at line 72)…
## Files touched
- plugin/tests/test_lane_overlap.py
- plugin/lib/sampo/lane_overlap.py
- plugin/lib/sampo/lanes.py
