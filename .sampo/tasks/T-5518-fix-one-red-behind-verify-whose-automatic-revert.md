---
id: T-5518
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-22T02:21:54Z
updated: 2026-11-22T08:06:22Z
builder_model: haiku
base: 91d6c91699e50cc4dc1a9b07e3f2feea4774b8a8
base_tree: 0ab6f6078ba0d104f4f3b22bacfc5291b4bbeabd
predict_minutes: 62
predict_attempts: 1
plan0_at: 2026-11-22T02:56:52Z
plan0_scope: []
builder_returned: 2026-11-22T03:13:11Z
reviewed_tip: 068c63a9270797f15eb3659a57caaf9a20d77ca1
accepted_at: 1795317205.1
lane_stop: merged 2026-11-22T08:00:13Z
verified: strong
---
# FIX: one red behind-verify whose automatic revert conflicted stopped every land for…
## Raw request
> FIX: one red behind-verify whose automatic revert conflicted stopped every land for about 5 hours (T-2282 bc8061578, state conflict at 21:03Z; 62 then 93 lanes 'landed in 0 trains'): its classes were test_run.EnvClassified, red on trunk before T-2282, and test_lane_train.PrivateTerm, green on trunk when rerun. (1) before blaming a merge, run the red classes on its first parent: red there too means pre-existing, so the record is not the merge's and capture the classes as trunk-red instead; (2) a conflict record surfaces at once in sampo next and the band with the one command that settles it; (3) a flaky class (green on rerun) is retried before any revert
## Interpretation
1. The user wants one bad record never to stop all landing for hours. On 2026-11-21 T-2282's behind-verify record (bc8061578) went red on test_lane_train.PrivateTerm and test_run.EnvClassified; EnvClassified already failed on its first parent but the inherited test (lanes.py pm_verify, T-3224) needs every red class on the parent, so nothing was excused; the revert then conflicted (_pm_revert sets state conflict) and _pm_check (lanes.py:3826) refused every merge for about 5 hours with nothing in sampo next (pm_stuck_line only lists pending/running). Done when inherited classes are subtracted per class, a conflicted revert re-checks the blamed classes on current trunk and settles itself when they pass there, and any red or conflict record shows in sampo next with the one command that settles it.
2. A wider reading, never block merges on a red record: rejected, a real red merge must still stop the next ones until reverted.
## Assumptions (confidence)
## Acceptance criteria
- [x] a red class its first parent also fails is excused per class, the rest blamed — verify with `python3 plugin/tests/run.py test_pm_settle -k inherited_per_class`
- [x] a revert that conflicts reruns the blamed classes on HEAD and settles when they pass, stays conflict when they fail — verify with `python3 plugin/tests/run.py test_pm_settle -k conflict`
- [x] sampo next names a red or conflict record with its settling command — verify with `python3 plugin/tests/run.py test_pm_settle -k surfaces`
## Non-goals
## Approach (options → choice → why)
1) Three local changes: (a) pm_verify blames only the red classes its first parent does not also fail (inherited per class, logged on the task as trunk-red, captured once as a trunk-red task naming the classes); an empty remainder is inherited as today; (b) when _pm_revert or the requeue rebuild conflicts, run the blamed classes alone on current HEAD in a scratch tree: green there settles the record (state 'settled', note 'fixed forward on <head>', logged on the task), red there stays conflict; (c) pm_stuck_line also names red and conflict records older than 10 minutes with 'sampo lane verify --reset <sha>' and the classes, so sampo next and the band show it. Fails if HEAD's rerun is flaky-green (then the next behind verify on HEAD catches a real red, since its own record would go red).
2) use what exists: the flaky rerun (T-3216), the parent-run inherited check (T-3213/T-3224) and pm_stuck_line in recovery_line stay and are extended, not replaced: (a) loosens the inherited test to per class, (c) adds red/conflict to pm_stuck_line. Fails alone: the per-class gap and the conflict block stay; kept as the base of 1.
3) do less: add only (c), the surfacing in sampo next. Fails: the block still lasts until someone reads it and acts.
4) time out a conflict record after N hours: fails, it hides a real red merge as long as it blocks a fake one.
Choice 1 (80%): each change sits in one function with a test, and (b) turns the 5-hour block into one class rerun.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test_pm_settle with stubbed run_command over a small repo: per-class inherited, conflict settle green/red, the next line; see them fail
2. [x] per-class inherited in pm_verify; settle-on-HEAD after a conflicted revert or rebuild
3. [x] pm_stuck_line names red/conflict records; _pm_check treats settled as done; run the criteria and test_lanes -k pm narrowly
## Resume here
<!-- auto -->
- 2026-11-22T03:07:50Z steps 3/3 done
- git: worktree-agent-a20c36ab2d3818754; 1 uncommitted: plugin/tests/test_pm_settle.py
- touched since last checkpoint: plugin/lib/sampo/lanes.py, plugin/tests/test_pm_settle.py
## Docs impact
none: no doc names these records; the in-code docstrings carry the rule.
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_pm_settle` → exit 0 · Ran 0 tests in 7.0s (0 jobs, 16 at a time; slowest: ; cpu 5.0 s); 12 more green in the cache / OK [ran] [tree de731e83aaac] [world c30dcdb9a4] (2026-11-22T03:00:53Z)
- `nice -n 10 python3 plugin/tests/run.py test_pm_settle` → ✗ exit 1 · Ran 12 tests in 16.0s (1 jobs, 16 at a time; slowest: PmSettle 2s; cpu 10.7 s) / FAILED (1 classes: test_pm_settle.PmSettle) (start tree + this task's tests) [ran] [tree de731e83aaac] [world c30dcdb9a4] (2026-11-22T03:01:15Z)
- `nice -n 10 python3 plugin/tests/run.py test_pm_settle` → exit 0 · Ran 0 tests in 3.7s (0 jobs, 16 at a time; slowest: ; cpu 3.4 s); 12 more green in the cache / OK [ran] [tree de731e83aaac] [world c30dcdb9a4] (2026-11-22T03:01:15Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_lanes -k PostMergeVerify` → exit 0 · Ran 39 tests in 2.8s (39 jobs, 16 at a time; slowest: PostMergeVerify.test_a_red_newest_is_narrowed_to_its_first_merge_with_the_red_classes_alone 1s, PostMergeVerify.test_a_cached_or_flaky_or_reverted_run_records_no_full_pass 1s, PostMergeVerify.test_the_real_detached_runner_verifies_a_landed_merge 1s; cpu 11.5 s) / OK [ran] [tree de731e83aaac] [world c30dcdb9a4] (2026-11-22T03:01:20Z)
- (ac 1) `python3 plugin/tests/run.py test_pm_settle -k inherited_per_class` → exit 0 · Ran 5 tests in 1.4s (1 jobs, 16 at a time; slowest: PmSettle 1s; cpu 1.1 s) / OK [ran] [tree de731e83aaac] [world c30dcdb9a4] (2026-11-22T03:02:39Z)
- (ac 2) `python3 plugin/tests/run.py test_pm_settle -k conflict` → exit 0 · Ran 5 tests in 1.5s (1 jobs, 16 at a time; slowest: PmSettle 1s; cpu 1.2 s) / OK [ran] [tree de731e83aaac] [world c30dcdb9a4] (2026-11-22T03:02:41Z)
- (ac 3) `python3 plugin/tests/run.py test_pm_settle -k surfaces` → exit 0 · Ran 3 tests in 1.2s (1 jobs, 16 at a time; slowest: PmSettle 0s; cpu 1.0 s) / OK [ran] [tree de731e83aaac] [world c30dcdb9a4] (2026-11-22T03:02:43Z)
- (step 3) `nice -n 10 python3 plugin/tests/run.py test_pm_settle` → exit 0 · Ran 0 tests in 3.4s (0 jobs, 16 at a time; slowest: ; cpu 3.1 s); 12 more green in the cache / OK [ran] [tree de731e83aaac] [world c30dcdb9a4] (2026-11-22T03:02:47Z)
- (step 1) `python3 plugin/tests/run.py test_pm_settle` → exit 0 · Ran 0 tests in 7.0s (0 jobs, 16 at a time; slowest: ; cpu 5.0 s); 15 more green in the cache / OK [ran] [tree d849170e9c27] [world c30dcdb9a4] (2026-11-22T03:12:39Z)
- `python3 plugin/tests/run.py test_pm_settle -k inherited_per_class` → ✗ exit 1 · Ran 7 tests in 10.5s (7 jobs, 16 at a time; slowest: PmSettle.test_inherited_per_class_a_class_that_did_not_finish_alone_is_not_excused_as_flaky 1s, P … ited_as_before 0s; cpu 7.0 s) / FAILED (4 classes: test_pm_settle.PmSettle.test_inherited_per_class_a_red_the_parent_also_fails_is_excused_and_the_rest_blamed, test_pm_settle.PmSettle.test_inherited_per_class_captures_the_trunk_red_once, test_pm_settle.PmSettle.test_inherited_per_class_a_module_level_error_alone_blames_every_red_class_of_the_module, test_pm_settle.PmSettle.test_inherited_per_class_a_class_green_alone_is_a_flake_not_the_merges) (start tree + this task's tests) [ran] [tree d849170e9c27] [world c30dcdb9a4] (2026-11-22T03:12:56Z)
- `python3 plugin/tests/run.py test_pm_settle -k inherited_per_class` → exit 0 · Ran 7 tests in 4.2s (7 jobs, 16 at a time; slowest: PmSettle.test_inherited_per_class_a_class_that_did_not_finish_alone_is_not_excused_as_flaky 1s, PmSettle.test_inherited_per_class_captures_the_trunk_red_once 1s, PmSettle.test_inherited_per_class_a_module_level_error_alone_blames_every_red_class_of_the_module 0s; cpu 3.1 s) / OK [ran] [tree d849170e9c27] [world c30dcdb9a4] (2026-11-22T03:12:56Z)
- (audit intent) `fm-reviewer reviewed d065ad09a for this lens; the lead read 068c63a92's fixes` → approve: a conflict-only record now starts a pass when HEAD moves (pm_conflict_due in _pm_check, pm_after_train, start_verify), bounded by settle_head, tested [tree d849170e9c27] (2026-11-22T03:13:23Z)
- (audit adversary) `fm-reviewer reviewed d065ad09a for this lens; the lead read 068c63a92's fixes` → approve: a class unfinished in the alone rerun (124 or a not-run marker) is never excused; module setUpClass errors blame every red class in the module; tested [tree d849170e9c27] (2026-11-22T03:13:23Z)
- (audit edge) `fm-reviewer reviewed d065ad09a for this lens; the lead read 068c63a92's fixes` → approve: settle check and write under one lock; capture keyed on the sorted class set [tree d849170e9c27] (2026-11-22T03:13:23Z)
- (audit operator) `fm-reviewer reviewed d065ad09a for this lens; the lead read 068c63a92's fixes` → approve: --reset is offered only for conflict records, red ones say sampo lane verify; settle runs niced and low, capped at 900/3600 s, once per HEAD [tree d849170e9c27] (2026-11-22T03:13:23Z)
- (audit maintainer) `fm-reviewer reviewed d065ad09a for this lens; the lead read 068c63a92's fixes` → approve: state comment and refusal text updated; 15 tests in test_pm_settle [tree d849170e9c27] (2026-11-22T03:13:24Z)
- (ac 1) `python3 plugin/tests/run.py test_pm_settle -k inherited_per_class` → exit 0 · Ran 7 tests in 3.4s (7 jobs, 16 at a time; slowest: PmSettle.test_inherited_per_class_a_class_that_did_not_finish_alone_is_not_excused_as_flaky 1s, PmSettle.test_inherited_per_class_captures_the_trunk_red_once 1s, PmSettle.test_inherited_per_class_all_red_on_the_parent_is_inherited_as_before 0s; cpu 3.0 s) / OK [ran] [tree 781d9a803c17] [world c30dcdb9a4] (2026-11-22T08:05:47Z)
- (ac 2) `python3 plugin/tests/run.py test_pm_settle -k conflict` → exit 0 · Ran 6 tests in 4.2s (6 jobs, 16 at a time; slowest: PmSettle.test_conflict_settles_when_the_blamed_classes_pass_on_head 1s, PmSettle.test_conflict_only_record_spawns_a_pass_until_its_head_was_checked 0s, PmSettle.test_conflict_is_retried_once_head_moves_and_not_before 0s; cpu 2.7 s) / OK [ran] [tree 781d9a803c17] [world c30dcdb9a4] (2026-11-22T08:05:47Z)
- (ac 3) `python3 plugin/tests/run.py test_pm_settle -k surfaces` → exit 0 · Ran 3 tests in 2.5s (3 jobs, 16 at a time; slowest: PmSettle.test_surfaces_in_sampo_next 0s, PmSettle.test_surfaces_a_conflict_record_with_the_command_that_settles_it 0s, PmSettle.test_surfaces_a_red_record_and_drops_it_once_settled 0s; cpu 1.7 s) / OK [ran] [tree 781d9a803c17] [world c30dcdb9a4] (2026-11-22T08:05:47Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 068c63a92)` → as recorded before the merge, after lane tip 068c63a92 [tree 781d9a803c17] (2026-11-22T08:05:47Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 068c63a92)` → as recorded before the merge, after lane tip 068c63a92 [tree 781d9a803c17] (2026-11-22T08:05:47Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 068c63a92)` → as recorded before the merge, after lane tip 068c63a92 [tree 781d9a803c17] (2026-11-22T08:05:47Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 068c63a92)` → as recorded before the merge, after lane tip 068c63a92 [tree 781d9a803c17] (2026-11-22T08:05:47Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 068c63a92)` → as recorded before the merge, after lane tip 068c63a92 [tree 781d9a803c17] (2026-11-22T08:05:47Z)
## Log
- 2026-11-22T02:21:54Z created
- 2026-11-22T02:53:48Z set tier=M
- 2026-11-22T02:53:55Z planned: it has criteria and steps
- 2026-11-22T02:53:57Z plan: files it changes: plugin/lib/sampo/lanes.py, plugin/tests/test_pm_settle.py
- 2026-11-22T02:56:38Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5518.builder.md
- 2026-11-22T02:56:52Z focused
- 2026-11-22T02:56:52Z predicted from its closes: 62 min, 1 attempt(s)
- 2026-11-22T03:03:04Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-22T03:13:11Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T08:00:13Z merged worktree-agent-a20c36ab2d3818754 in merge train
- 2026-11-22T08:05:55Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T08:06:02Z done
- 2026-11-22T08:06:02Z land: close commit pending
- 2026-11-22T08:06:18Z committed 7d80b0f0c (1 file)
- 2026-11-22T08:06:22Z land: close committed
- 2026-11-22T08:06:22Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a20c36ab2d3818754
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5506 [FIX M, planned, 3 steps] Trunk is red in five places, which makes every lane's run noisy and starts bisects:…
- research T-4718-review: Verdict: approve with nits.** None of the findings below blocks the merge. I did not run `python3 plugin/tests/run.py test_train_ship_order`, so …
- T-4289 [FIX M, done, 4 steps] FIX: a merge train drops lane after lane for one test that is red without any of them.… — lesson: A 'passes alone' check on a cached run ca…
- decision 2026-11-06: Post-merge suite paused for the serial landing run: its auto-revert reverted T-3410 (0cad059e5, a MASTER.md bullet) on load-only failures (CheckSkip…
- the similar finished task took 4 steps
## Close fields
CHANGELOG: A red behind-verify now excuses classes its first parent also fails and classes green alone, one per class, and a conflicted revert settles itself when its classes pass on trunk, while sampo next names any red or conflict record with the command that settles it (T-5518).
TITLE: Behind-verify excuses trunk-red and flaky classes per class; a conflicted revert settles on a green trunk (T-5518)
LESSON: A gate that blocks all work must be able to clear itself from fresh evidence, and must say aloud which record holds it and what one command releases it.
NUMBERS: none: a behavior fix; the 2026-11-21 incident blocked 93 lanes for about 5 hours, and a conflict now clears on the next pass.
DOCS: none: no doc names these records; the in-code docstrings carry the rule.
WHY-NOT-CAUGHT: none: the inherited test (T-3224) was tested only for all-or-nothing, with no case of one inherited and one blamed class, and no test covered a conflicted revert's recovery.
## Measurements
none: a behavior fix; the 2026-11-21 incident blocked 93 lanes for about 5 hours, and a conflict now clears on the next pass.
## Why not caught
none: the inherited test (T-3224) was tested only for all-or-nothing, with no case of one inherited and one blamed class, and no test covered a conflicted revert's recovery.
## Lessons
- A gate that blocks all work must be able to clear itself from fresh evidence, and must say aloud which record holds it and what one command releases it.
## Files touched
- plugin/tests/test_pm_settle.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/train.py
