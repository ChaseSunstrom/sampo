---
id: T-4822
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-16T17:24:31Z
updated: 2026-11-17T08:43:11Z
builder_model: haiku
base: af0a7308d51e0fb59c598e00699c16deef454979
base_tree: b7b87bc9db55e637fcf6022cbd272db45f84c83c
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-11-16T19:22:21Z
plan0_scope: []
builder_returned: 2026-11-16T20:05:54Z
lane_stop: merged 2026-11-16T20:45:14Z
verified: strong
unproven: [docs, perf-typed]
lane_verified: 8e144151eff1c1b955a0982901a38962cbf0be8c
---
# PERF: closing a task whose code already landed through a gated merge train re-runs its…
## Raw request
> PERF: closing a task whose code already landed through a gated merge train re-runs its affected modules from scratch: four 2026-11-16 hand closes spent 765.7 s (T-4493), 485.0 s (T-4490), 600.2 s (T-4816, an .md and one test) in the close's affected stage, while T-4788's close read 'covered' in 8 s; find why coverage was not reused (a full run since the landing, the train's gate, the evidence runs just recorded) and reuse it, or narrow the affected set for docs-only and agent-definition changes
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a close whose change is already in a tree that a passing full run or a train's gate covered reads its affected stage as covered without re-running it — verify with `python3 plugin/tests/run.py test_close_affected test_close_reuse_row`
- [x] a change to docs or agent definitions only runs just the modules that read those files at close — verify with `python3 plugin/tests/run.py test_close_affected_narrow`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Find from the close logs of T-4493, T-4490, T-4816 and T-4826 why the affected stage re-ran (300-766 s) while T-4788's read covered in 8 s; write a failing test for that case
2. [x] Reuse the coverage (the train's gate run, a full run since the landing, the evidence runs just recorded) or narrow the set for docs and agent-definition changes; record the close stage times before and after
## Resume here
<!-- auto -->
- 2026-11-16T19:42:13Z steps 2/2 done
- git: worktree-agent-aa0f5edc192f1fc2f; 7 uncommitted: plugin/lib/sampo/cli.py, plugin/tests/test_close_affected.py, plugin/tests/test_close_affected_narrow.py, plugin/tests/test_close_one_view.py, plugin/tests/test_close_reuse_row.py, plugin/tests/test_close_step_times.py, plugin/tests/test_hand_close_covered.py
- touched since last checkpoint: plugin/tests/test_close_affected_narrow.py, plugin/lib/sampo/cli.py, plugin/tests/test_close_reuse_row.py, plugin/tests/test_close_affected.py, plugin/tests/test_close_step_times.py, plugin/tests/test_hand_close_covered.py, plugin/tests/test_close_one_view.py
## Docs impact
docs/map/ops-2.md, new bullet on the residual reuse and the prose narrowing.
## Verification evidence
- (ac 2) `python3 plugin/tests/run.py test_close_affected_narrow` → ✗ exit 1 · Ran 8 tests in 10.3s (3 jobs, 8 at a time; slowest: Narrow 2s, Close.test_a_file_changed_after_the_gate_runs_again 1s, Close.test_a_close_after_a_gate_pass_on_the_same_content_reuses_it_and_says_so 1s; cpu 9.3 s) / FAILED (1 classes: test_close_affected_narrow.Narrow) [ran] [tree b353795ab17b] [world c30dcdb9a4] (2026-11-16T19:27:56Z)
- (ac 2) `python3 plugin/tests/run.py test_close_affected_narrow` → exit 0 · Ran 8 tests in 5.8s (2 jobs, 8 at a time; slowest: Close 2s, Narrow 2s; cpu 6.6 s) / OK [ran] [tree d5b3327a0b35] [world c30dcdb9a4] (2026-11-16T19:28:12Z)
- (step 1) `python3 plugin/tests/run.py test_close_affected_narrow` → exit 0 · Ran 8 tests in 5.8s (2 jobs, 8 at a time; slowest: Close 2s, Narrow 2s; cpu 6.6 s) / OK [ran] [tree d5b3327a0b35] [world c30dcdb9a4] (2026-11-16T19:28:12Z)
- (step 1) `python3 plugin/tests/run.py test_close_reuse_row test_close_affected_narrow` → exit 0 · Ran 10 tests in 6.5s (3 jobs, 8 at a time; slowest: Close 2s, Narrow 2s, NoEmptyStateFolder 0s; cpu 8.0 s); 10 more green in the cache / OK [ran] [tree 5a2dcbe3957e] [world c30dcdb9a4] (2026-11-16T19:41:56Z)
- (step 2) `python3 plugin/tests/run.py test_close_affected test_close_reuse_row test_close_affected_narrow test_close_step_times test_hand_close_covered test_close_one_view` → exit 0 · Ran 14 tests in 9.4s (6 jobs, 8 at a time; slowest: CloseStepTimes 5s, HandClose.test_a_lane_a_later_hand_merge_changed_again_is_not_covered 2s, HandClose.test_a_later_change_to_the_tasks_own_test_runs_the_tests_again 2s; cpu 15.8 s); 82 more green in the cache / OK [ran] [tree 5a2dcbe3957e] [world c30dcdb9a4] (2026-11-16T19:42:07Z)
- (step 2) `python3 plugin/tests/run.py test_close_affected test_close_reuse_row test_close_affected_narrow` → exit 0 · Ran 0 tests in 2.0s (0 jobs, 8 at a time; slowest: ; cpu 1.8 s); 31 more green in the cache / OK [ran] [tree 1e9c743000e5] [world c30dcdb9a4] (2026-11-16T19:45:25Z)
- (ac 1) `python3 plugin/tests/run.py test_close_affected test_close_reuse_row` → exit 0 · Ran 23 tests in 26.3s (23 jobs, 8 at a time; slowest: CloseReuseRow.test_a_code_change_between_the_closes_reruns_them 4s, CloseReuseRow.test_a_second_close_after_only_a_changelog_and_a_mirror_brief_changed_reuses_the_pass 4s, CloseAffectedReuse.test_another_runners_tests_no_gate_runs_are_run 3s; cpu 26.5 s; waited 18 s of 26 s wall for a slot (69%), 94 s summed over jobs); 9 more green in the cache / OK [ran] [tree eec32c2be0a7] [world c30dcdb9a4] (2026-11-16T20:47:03Z)
- (ac 2) `python3 plugin/tests/run.py test_close_affected_narrow` → exit 0 · Ran 0 tests in 3.6s (0 jobs, 8 at a time; slowest: ; cpu 1.6 s); 7 more green in the cache / OK [ran] [tree eec32c2be0a7] [world c30dcdb9a4] (2026-11-16T20:47:03Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree eec32c2be0a7] [world c30dcdb9a4] (2026-11-16T20:47:03Z)
- (audit intent) `self: one reviewer over two rounds: round 1 found whole-suite gate tests (.tsx) dropped from the residual and a prose narrowing that dropped tests reading docs through a listing or glob; round 2 approved with LOW nits (no test combines a partial residual with a reached .tsx; a .tsx basename equal to a module name would collide; up to three affected() calls are paid when no row helps); train 1116h's gate passed with it merged` → a close whose change a gated train or full run already covered runs only the linked tests no passing row covered, per module, instead of re-running the whole affected set [tree eec32c2be0a7] (2026-11-16T20:47:03Z)
- (audit adversary) `self: one reviewer over two rounds: round 1 found whole-suite gate tests (.tsx) dropped from the residual and a prose narrowing that dropped tests reading docs through a listing or glob; round 2 approved with LOW nits (no test combines a partial residual with a reached .tsx; a .tsx basename equal to a module name would collide; up to three affected() calls are paid when no row helps); train 1116h's gate passed with it merged` → coverage is judged by the files that differ between the row's tree and now, so a row from other code covers only what that difference cannot reach; failed, flaky, partial or foreign rows cover nothing; a git error or a diff over 300 files falls back to the full run [tree eec32c2be0a7] (2026-11-16T20:47:03Z)
- (audit edge) `self: one reviewer over two rounds: round 1 found whole-suite gate tests (.tsx) dropped from the residual and a prose narrowing that dropped tests reading docs through a listing or glob; round 2 approved with LOW nits (no test combines a partial residual with a reached .tsx; a .tsx basename equal to a module name would collide; up to three affected() calls are paid when no row helps); train 1116h's gate passed with it merged` → a whole-suite gate's test the difference reaches runs again; prose picks stay exactly the recorded readers; the changelog read runs only when nothing else is left; a differing file no linked test reaches counts as covered, as the close judges a task's own change (stated in the map) [tree eec32c2be0a7] (2026-11-16T20:47:03Z)
- (audit self) `self: one reviewer over two rounds: round 1 found whole-suite gate tests (.tsx) dropped from the residual and a prose narrowing that dropped tests reading docs through a listing or glob; round 2 approved with LOW nits (no test combines a partial residual with a reached .tsx; a .tsx basename equal to a module name would collide; up to three affected() calls are paid when no row helps); train 1116h's gate passed with it merged` → no findings [tree eec32c2be0a7] (2026-11-16T20:47:03Z)
## Log
- 2026-11-16T17:24:31Z created
- 2026-11-16T19:21:43Z planned: it has criteria and steps
- 2026-11-16T19:22:05Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4822.builder.md
- 2026-11-16T19:22:21Z focused
- 2026-11-16T19:22:21Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-11-16T19:45:36Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-16T20:05:54Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-16T20:45:14Z merged worktree-agent-aa0f5edc192f1fc2f in merge train
- 2026-11-16T20:47:29Z done
- 2026-11-16T21:02:47Z verified: the full suite is green on 8e144151e, which contains 8e144151e
- 2026-11-17T08:43:11Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aa0f5edc192f1fc2f
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4705 [PERFORMANCE M, done, 1 steps] PERF: a hand close of a lane the train already merged and gated re-runs its affected tests (T-4684: 1630 s of a 1685 s close), whil…
- T-4684 [PERFORMANCE M, done, 1 steps] PERF: closing a change to ONE test file ran the linked tests of dozens of modules and… — lesson: a test file is its own affected se…
- T-4596 [FIX M, done, 2 steps] FIX: 55 lanes hold tasks still 'active' though their work is on the trunk: a hand train… — lesson: A step that lands work must close its ta…
- decision 2026-11-06: Post-merge suite back on (supersedes the pause): a close runs only its criteria and affected tests, not the full suite, so the post-merge run is the…
## Close fields
CHANGELOG: A close now runs only the linked tests no passing gate row covered, and a prose-only change keeps only the run-cache picks whose test names the file, so a train's near-complete pass no longer sends a close through 300 seconds of re-runs (T-4822).
TITLE: Closes run only the linked tests no gate row covered (T-4822)
LESSON: A reuse rule that is all-or-nothing turns one missing module or one differing file into a full re-run, so reuse should be per module, with the residual computed from the difference.
NUMBERS: close affected stage: T-4820 361 s and T-4826 317.5 s (hand closes, from the ledger) → the uncovered modules only, 1 of 2 in the fixture; not re-timed on the real closes.
DOCS: docs/map/ops-2.md, new bullet on the residual reuse and the prose narrowing.
## Measurements
close affected stage for T-4826's change: 317.5 s re-running the whole set (ledger) → 16 of 33 linked modules left to run after 10.5 s of selection (dry selection against the ledger); real closes re-timed as they happen
## Lessons
- A reuse rule that is all-or-nothing turns one missing module or one differing file into a full re-run, so reuse should be per module, with the residual computed from the difference.
## Files touched
- plugin/tests/test_close_affected_narrow.py
- plugin/lib/sampo/cli.py
- plugin/tests/test_close_reuse_row.py
- plugin/tests/test_close_affected.py
- plugin/tests/test_close_step_times.py
- plugin/tests/test_hand_close_covered.py
- plugin/tests/test_close_one_view.py
- docs/map/ops-2.md
- .fm-scratch/dry.py
