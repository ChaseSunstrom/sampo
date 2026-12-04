---
id: T-6014
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T22:29:58Z
updated: 2026-11-23T02:30:13Z
asked: derived
builder_model: sonnet
base: 00fbea7ff7decd61505c280972d13bf992ddcb19
base_tree: 44ebb9f60a336e7e55d17cdd48c54d4f790c8305
predict_minutes: 55
predict_attempts: 1
plan0_at: 2026-11-22T23:58:24Z
plan0_scope: []
base_note: Calibration: this plan states Choice 70% where FIX M closes (327) held on the first finish 91% of the time: 21 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
pilot_for: 2026-11-23T01:06:34Z
review_tree: ccb02cbc477c
pilot_tip: 23aae26602f3cf3436ad7e4a8d052e044dfc9264
pilot_done_for: 2026-11-23T01:06:34Z
pilot_done_tip: 23aae26602f3cf3436ad7e4a8d052e044dfc9264
pilot_outcome: changes
inferred_deps: [T-5937]
inferred_why: T-5937: named in its request
group: land-side conflict resolve
builder_returned: 2026-11-23T01:06:34Z
reviewed_tip: 23aae26602f3cf3436ad7e4a8d052e044dfc9264
ptier: normal
ptier_why: claimed M; 4 files; 506 changed lines; no linked test for plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/train.py
accepted_tip: 23aae26602f3cf3436ad7e4a8d052e044dfc9264
accepted_at: 1795396198.3
lane_stop: merged 2026-11-23T01:20:25Z
verified: strong
---
# FIX: the lane pilot's merge-conflict resolve gave up 18 times today (plus 4 stopped…
## Raw request
> FIX: the lane pilot's merge-conflict resolve gave up 18 times today (plus 4 stopped lanes): each lane then waits for a person; measure why each gave up (log lines: 'resolve gave up on the merge conflict after 2 tries') and fold the common causes into T-5937's land-side resolve
## Interpretation
The lane pilot's merge-conflict resolve gave up 18 times today (plus 4 stopped lanes) with 'resolve gave up on the merge conflict after 2 tries', each lane then waiting for a person. Reading 1 (chosen): measure why each gave up from the land/pilot logs and the resolver's own output, rank the causes, and fix the top ones in the land-side resolve (T-5937) so those classes resolve unattended; anything still unresolvable says its cause in one line. Reading 2: raise the try count; ruled out, the same cause fails each try.
## Assumptions (confidence)
## Acceptance criteria
- [x] the brief records each of today's resolve give-ups with its cause class and count; the top cause classes resolve unattended in the land-side resolve, each shown by a test reproducing that conflict shape; an unresolvable conflict's message names its cause class — verify with `python3 plugin/tests/run.py test_train test_lanepilot_trigger -k Resolve`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: grep land.log and the ledger for the give-up lines and the resolver run records; classify (e.g. union-able files like CHANGELOG/MASTER.md, both-sides edits to the same function, test-only conflicts, timeouts) with counts in the brief; fold each common class into the land-side resolve (union merge for append-only files, re-run of the named tests after a resolve) test-first. fails if: the give-ups have no common cause (then the brief says so and only the message improves). 2) Always hand conflicts to an fm-resolver agent. fails if: needs the lead's session. 3) Do less: report the causes only. fails if: lanes still wait for a person. Choice 1 (70%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] measure: every give-up today with its cause, classed and counted, in the brief's Log
2. [x] test-first: one conflict shape per top cause; fix them in the land-side resolve; find the module that tests the pilot's resolve (grep plugin/tests) and fix the verify with sampo task ac ID edit 1 --verify if not test_lanepilot
## Resume here
<!-- auto -->
- 2026-11-23T00:53:13Z steps 2/2 done
- git: worktree-agent-ac738a44af0b44d1e; 1 uncommitted: plugin/tests/test_train.py
- touched since last checkpoint: plugin/tests/test_train.py
## Docs impact
none: no doc names the give-up line or the union's overlap rule beyond the docstrings updated
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_train test_lanepilot_trigger -k Resolve` → exit 0 · Ran 12 tests in 4.1s (7 jobs, 16 at a time; slowest: InsertionUnionLib 2s, LanePilot.test_Resolve_give_up_names_the_unmerged_paths_a_run_left 0s, LanePilot.test_Resolve_give_up_names_a_sensitive_file_refusal 0s; cpu 4.1 s) / OK [ran] [tree 899ac720531d] [world c30dcdb9a4] (2026-11-23T00:08:04Z)
- (step 2) `python3 plugin/tests/run.py test_train test_lanepilot_trigger -k Resolve` → exit 0 · Ran 12 tests in 60.8s (7 jobs, 16 at a time; slowest: InsertionUnionLib 2s, LanePilot.test_Resolve_give_up_names_the_unmerged_paths_a_run_left 1s, LanePilot.test_Resolve_give_up_names_a_sensitive_file_refusal 1s; cpu 4.4 s; waited 59 s of 61 s wall for a slot (97%), 76 s summed over jobs) / OK [ran] [tree 899ac720531d] [world c30dcdb9a4] (2026-11-23T00:09:08Z)
- `python3 plugin/tests/run.py test_train test_lanepilot_trigger -k Resolve` → ✗ exit 1 · Ran 12 tests in 58.4s (7 jobs, 16 at a time; slowest: InsertionUnionLib 2s, LanePilot.test_Resolve_give_up_names_the_unmerged_paths_a_run_left 1s, Lan … 1s; cpu 9.2 s; waited 46 s of 58 s wall for a slot (79%), 155 s summed over jobs) / FAILED (7 classes: test_train.InsertionUnionLib, test_train.ResolveUnionImports, test_lanepilot_trigger.LanePilot.test_Resolve_give_up_names_the_unmerged_paths_a_run_left, test_lanepilot_trigger.LanePilot.test_Resolve_give_up_names_a_sensitive_file_refusal, test_lanepilot_trigger.LanePilot.test_Resolve_a_return_drops_the_cause_of_an_earlier_failed_try, +2 more) (start tree + this task's tests) [ran] [tree 899ac720531d] [world c30dcdb9a4] (2026-11-23T00:10:55Z)
- `python3 plugin/tests/run.py test_train test_lanepilot_trigger -k Resolve` → exit 0 · Ran 12 tests in 46.1s (7 jobs, 16 at a time; slowest: InsertionUnionLib 2s, LanePilot.test_Resolve_give_up_is_told_again_by_the_cap_with_the_same_cause 1s, LanePilot.test_Resolve_give_up_names_the_unmerged_paths_a_run_left 1s; cpu 4.6 s; waited 44 s of 46 s wall for a slot (96%), 159 s summed over jobs) / OK [ran] [tree 899ac720531d] [world c30dcdb9a4] (2026-11-23T00:10:55Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 899ac720531d] (2026-11-23T00:14:22Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 899ac720531d] (2026-11-23T00:14:22Z)
- (ac 1) `python3 plugin/tests/run.py test_train test_lanepilot_trigger -k Resolve` → exit 0 · Ran 25 tests in 21.2s (18 jobs, 16 at a time; slowest: InsertionUnionLib 2s, LanePilot.test_Resolve_give_up_names_a_run_cut_at_its_time_limit 1s, LanePilot.test_Resolve_give_up_names_the_conflict_shape_where_it_is_known 1s; cpu 8.4 s; waited 19 s of 21 s wall for a slot (90%), 79 s summed over jobs; left free slots to others: a priority run 1 s of 21 s wall) / OK [ran] [tree 99cdd4a02117] [world c30dcdb9a4] (2026-11-23T00:23:28Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot_trigger test_pilotsig test_lanepilot` → exit 0 · Ran 0 tests in 14.7s (0 jobs, 16 at a time; slowest: ; cpu 11.9 s); 158 more green in the cache / OK [ran] [tree 99cdd4a02117] [world c30dcdb9a4] (2026-11-23T00:23:48Z)
- `python3 plugin/tests/run.py test_lanepilot_trigger -k Resolve` → ✗ exit 1 · Ran 16 tests in 22.9s (16 jobs, 16 at a time; slowest: LanePilot.test_Resolve_give_up_names_a_run_cut_at_its_time_limit 1s, LanePilot.test_Resolve_giv … ePilot.test_Resolve_give_up_names_a_run_cut_at_its_time_limit, test_lanepilot_trigger.LanePilot.test_Resolve_give_up_names_the_conflict_shape_where_it_is_known, test_lanepilot_trigger.LanePilot.test_Resolve_give_up_names_a_sensitive_file_refusal, test_lanepilot_trigger.LanePilot.test_Resolve_give_up_is_told_again_by_the_cap_with_the_same_causes, test_lanepilot_trigger.LanePilot.test_Resolve_give_up_names_a_run_that_committed_nothing, +10 more) (start tree + this task's tests) [ran] [tree 99cdd4a02117] [world c30dcdb9a4] (2026-11-23T00:24:23Z)
- `python3 plugin/tests/run.py test_lanepilot_trigger -k Resolve` → exit 0 · Ran 16 tests in 8.1s (16 jobs, 16 at a time; slowest: LanePilot.test_Resolve_give_up_names_the_conflict_shape_where_it_is_known 2s, LanePilot.test_Resolve_give_up_names_a_run_cut_at_its_time_limit 1s, LanePilot.test_Resolve_give_up_names_a_sensitive_file_refusal 1s; cpu 7.1 s; waited 6 s of 8 s wall for a slot (74%), 40 s summed over jobs) / OK [ran] [tree 99cdd4a02117] [world c30dcdb9a4] (2026-11-23T00:24:23Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 99cdd4a02117] (2026-11-23T00:26:53Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 99cdd4a02117] (2026-11-23T00:26:53Z)
- (step 1) `python3 plugin/tests/run.py test_train -k InsertionUnion -k ResolveUnion -k clash_shape` → exit 0 · Ran 36 tests in 24.4s (29 jobs, 16 at a time; slowest: InsertionUnionLib.test_a_tree_that_wedges_under_a_red_proof_costs_that_lane_only_and_the_train_goes_on 4s, InsertionUnionLib.test_a_lib_union_whose_affected_test_fails_parks_the_lane 4s, InsertionUnionLib.test_a_lib_file_a_test_file_and_a_map_entry_in_one_conflict_set_all_union 3s; cpu 24.2 s; waited 20 s of 24 s wall for a slot (84%), 263 s summed over jobs) / OK [ran] [tree ccb02cbc477c] [world c30dcdb9a4] (2026-11-23T01:04:22Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot_trigger` → exit 0 · Ran 76 tests in 54.1s (76 jobs, 16 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, LanePilot.test_Resolve_give_up_names_the_conflict_shape_where_it_is_known 2s, LanePilot.test_Resolve_give_up_names_a_run_cut_at_its_time_limit 1s; cpu 40.6 s; waited 35 s of 54 s wall for a slot (65%), 397 s summed over jobs) / OK [ran] [tree ccb02cbc477c] [world c30dcdb9a4] (2026-11-23T01:05:18Z)
- `python3 plugin/tests/run.py test_train -k InsertionUnion -k ResolveUnion -k clash_shape` → ✗ exit 1 · Ran 36 tests in 33.4s (29 jobs, 16 at a time; slowest: InsertionUnionLib.test_a_tree_that_wedges_under_a_red_proof_costs_that_lane_only_and_the_train_ … heir_own_both_land, test_train.InsertionUnionLib.test_Resolve_clash_shape_bounds_every_git_call_it_makes_by_the_timeout_it_is_given, test_train.InsertionUnionLib.test_Resolve_clash_shape_names_the_four_shapes_of_a_conflict_and_a_clean_merge_as_none, test_train.InsertionUnionLib.test_Resolve_clash_shape_a_file_the_train_never_unions_is_non_python, test_train.InsertionUnionLib.test_Resolve_clash_shape_a_merge_that_is_clean_has_no_shape, +2 more) (start tree + this task's tests) [ran] [tree ccb02cbc477c] [world c30dcdb9a4] (2026-11-23T01:06:20Z)
- `python3 plugin/tests/run.py test_train -k InsertionUnion -k ResolveUnion -k clash_shape` → exit 0 · Ran 36 tests in 24.5s (29 jobs, 16 at a time; slowest: InsertionUnionLib.test_a_tree_that_wedges_under_a_red_proof_costs_that_lane_only_and_the_train_goes_on 3s, InsertionUnionLib.test_a_lib_union_whose_affected_test_fails_parks_the_lane 2s, InsertionUnionLib.test_two_lanes_that_each_append_a_function_to_a_lib_file_both_land 2s; cpu 23.5 s; waited 23 s of 24 s wall for a slot (92%), 240 s summed over jobs) / OK [ran] [tree ccb02cbc477c] [world c30dcdb9a4] (2026-11-23T01:06:20Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree ccb02cbc477c] (2026-11-23T01:08:24Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree ccb02cbc477c] (2026-11-23T01:08:24Z)
- (audit intent) `round 2: one shape folded; brief does not record give-up cause counts` → ok with follow-up: T-6072 [tree ccb02cbc477c] (2026-11-23T01:09:56Z)
- (audit edge) `round 2: _why_words padding` → ok with follow-up: T-6072 [tree ccb02cbc477c] (2026-11-23T01:09:57Z)
- (audit maintainer) `round 2: unknown padding mislabels an earlier successful try` → ok with follow-up: T-6072 [tree ccb02cbc477c] (2026-11-23T01:09:57Z)
- (ac 1) `python3 plugin/tests/run.py test_train test_lanepilot_trigger -k Resolve` → exit 0 · Ran 32 tests in 4.4s (25 jobs, 16 at a time; slowest: InsertionUnionLib.test_Resolve_two_lanes_that_each_add_the_same_import_beside_their_own_both_land 2s, LanePilot.test_Resolve_give_up_names_a_run_cut_at_its_time_limit 1s, LanePilot.test_Resolve_give_up_names_the_conflict_shape_where_it_is_known 1s; cpu 10.7 s) / OK [ran] [tree 18d3b07c2cef] [world c30dcdb9a4] (2026-11-23T01:24:37Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 23aae2660)` → as recorded before the merge, after lane tip 23aae2660 [tree 18d3b07c2cef] (2026-11-23T01:24:37Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 23aae2660)` → as recorded before the merge, after lane tip 23aae2660 [tree 18d3b07c2cef] (2026-11-23T01:24:37Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 23aae2660)` → as recorded before the merge, after lane tip 23aae2660 [tree 18d3b07c2cef] (2026-11-23T01:24:37Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 23aae2660)` → as recorded before the merge, after lane tip 23aae2660 [tree 18d3b07c2cef] (2026-11-23T01:24:37Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 23aae2660)` → as recorded before the merge, after lane tip 23aae2660 [tree 18d3b07c2cef] (2026-11-23T01:24:37Z)
## Log
- 2026-11-22T22:29:58Z created
- 2026-11-22T23:57:53Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6014.builder.md
- 2026-11-22T23:58:24Z focused
- 2026-11-22T23:58:24Z predicted from its closes: 55 min, 1 attempt(s)
- 2026-11-23T00:03:14Z Measured 18 give-ups (12:00-12:20 CST burst, alerts.jsonl + pilot.log + briefs' resolves meta + land.log parks, replayed vs trunk dc756326d). Cause classes: A) Claude Code 'sensitive file' Edit refusal under --plugin-dir ~16-17 of 18 (fixed by T-5868 follow-up 7e4eeb6c4 at 14:30 CST, already in HEAD); B) resolver planned/leased/stray edits but did not commit, a few. Conflict shapes across the 18 lanes: same-line EDIT-both hunks in .py ~46 hunks (needs judgment, stays a person's); BOTH-INSERT ~13 hunks of which import lines repeating a name (T-5736, T-5859) are refused by _insertion_union as overlap = the fixable class; 2 lanes already union-ok after T-5937. Fix: import-line dedupe in train._insertion_union; give-up message names its cause class.
- 2026-11-23T00:06:13Z criterion 1 verify: `python3 plugin/tests/run.py test_lanepilot -k Resolve` → `python3 plugin/tests/run.py test_train test_lanepilot_trigger -k Resolve`
- 2026-11-23T00:11:21Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-23T00:24:39Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-23T00:51:21Z lane pilot: reviewed at 387ee6f598f7, changes needed: waiting for the builder's next commit
- 2026-11-23T01:06:34Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-23T01:20:25Z merged worktree-agent-ac738a44af0b44d1e in merge train
- 2026-11-23T01:24:43Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T01:24:49Z done
- 2026-11-23T01:24:49Z land: close commit pending
- 2026-11-23T02:30:12Z committed bf7b8a3ad (1 file)
- 2026-11-23T02:30:12Z land: close committed
- 2026-11-23T02:30:13Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ac738a44af0b44d1e
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5937 [PERFORMANCE M, active, 1 steps] The land resolves the common conflict itself: both sides appended distinct top-level blocks (test classes, functions) at the end …
- T-5513 [FEATURE M, planned, 4 steps] FEATURE: prevent merge conflicts instead of resolving them: (1) measure which files…
- T-4375 [FEATURE M, done, 3 steps] FEATURE: a lane that conflicts with main only in docs/map/*.md is not parked by the… — lesson: A conflict gate has more than one door (…
- decision 2026-11-04: The gen-4 Mission brainstorms ran without their --deepen rounds: sampo ideas dropped them on its own because today's risk budget is spent (8 of 6: 6…
- the similar finished task took 3 steps
## Close fields
CHANGELOG: The land's insertion union keeps an import line both lanes added word for word once instead of refusing it as a shared name, and the lane pilot's give-up line names its cause class (sensitive-file refusal, unmerged paths left, no commit, cut, no start) instead of waiting unexplained (T-6014).
TITLE: Lane pilot resolve: shared import lines union, a give-up names its cause (T-6014)
LESSON: Measure a burst's causes before tuning the retry: 16 of 18 give-ups were one refusal already fixed, so the try count was never the lever, and a give-up that names its class tells the next reader which lever.
NUMBERS: resolve give-ups today: 18 (16-17 sensitive-file refusal fixed by T-5868 follow-up, rest lease/no-commit) → import-line overlap class (T-5736, T-5859) unions unattended; every remaining give-up line names its cause (alerts.jsonl replay of 18 lanes against trunk dc756326d)
DOCS: none: no doc names the give-up line or the union's overlap rule beyond the docstrings updated
WHY-NOT-CAUGHT: none: the give-up line had no cause field to assert on, and the union test fixtures never added the same import line in two lanes
LENSES: cost: one ast.parse per side per hunk x lands, plus one brief write per failed try x ~100 agents, negligible; error: an unclassifiable or unparsable hunk returns None and the lane parks as before, and an unknown run reads "ended with no commit", so it fails closed; races: the cause is written under the project lock after the try, and a later pilot reads it from the brief, so there are no late captures; test: `test_train.ResolveUnionImports.test_the_same_import_both_lanes_added_is_kept_once` fails without the change; input: the cause is a fixed phrase chosen from the run's tail text and never echoes it, and the dedupe works on ast-parsed lines and ignores strings and indented imports.
## Measurements
resolve give-ups today: 18 (16-17 sensitive-file refusal fixed by T-5868 follow-up, rest lease/no-commit) → import-line overlap class (T-5736, T-5859) unions unattended; every remaining give-up line names its cause (alerts.jsonl replay of 18 lanes against trunk dc756326d)
## Why not caught
none: the give-up line had no cause field to assert on, and the union test fixtures never added the same import line in two lanes
## Lessons
- Measure a burst's causes before tuning the retry: 16 of 18 give-ups were one refusal already fixed, so the try count was never the lever, and a give-up that names its class tells the next reader which lever.
## Files touched
- .fm-scratch/replay.py
- .fm-scratch/hunks.py
- plugin/tests/test_train.py
- plugin/tests/test_lanepilot_trigger.py
- plugin/lib/sampo/train.py
- plugin/lib/sampo/pilotsig.py
- .fm-scratch/empty.py
