---
id: T-4626
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-14T08:44:47Z
updated: 2026-11-14T10:06:53Z
builder_model: haiku
base: 384ecc6f76df5048e80b65e988bdc9efba0658d1
base_tree: 86372eb615af5822a57a8f4eb5acab9044af739b
predict_minutes: 38
predict_attempts: 1
plan0_at: 2026-11-14T08:46:03Z
plan0_scope: []
builder_returned: 2026-11-14T08:58:43Z
lane_stop: merged 2026-11-14T10:02:38Z
verified: strong
unproven: [docs]
lane_verified: 09a2b8dc1518c70316615b0193b07358a4b5f1d6
---
# Sampo focus on a task that is already focused re-bases it on the current tree, silently…
## Raw request
> sampo focus on a task that is already focused re-bases it on the current tree, silently emptying its diff and linked tests: keep the recorded base on a repeat focus
## Interpretation
Reading 1 (chosen): running sampo focus ID on a task that is already the focused task records a new base (the current tree) on its brief, so the task's diff and the tests linked to it become empty without a word (seen by a builder 2026-11-14 while working T-4605). Wanted: a repeat focus on the already focused task keeps the recorded base and says it is already in focus; a focus that really resumes a task after another was focused keeps its recorded base too when one exists (a base is set once, when work starts), unless the caller passes an explicit re-base flag if one exists today. Reading 2 (ruled out): forbid focusing a focused task with an error; scripts and sessions repeat it harmlessly. Reading 3 (ruled out): fix the diff reader to guess the old base; the base must simply not be lost.
## Assumptions (confidence)
## Acceptance criteria
- [x] a repeat sampo focus on the focused task, and a return to a task focused before, keep its recorded base so its diff and linked tests are unchanged, and a first focus still records the base — verify with `python3 plugin/tests/run.py test_focus_keeps_base`
## Non-goals
No change to how a lane's own base is set by sampo lane brief; no new flag unless one already exists.
## Approach (options → choice → why)
1) use what exists: cmd focus in cli.py and the function that stamps a brief's base (grep 'base' in the focus path, core.set_focus or similar), ForemanTestCase and an existing focus test module (grep test_focus). Measure: tests: focus a task, commit a change, focus it again: base unchanged and the task's diff still lists the change; focus another task and come back: base unchanged; a task never focused gets its base at first focus. Likely outcome: no silent loss; fails if: some flow relies on re-basing at focus (a task resumed after its lane merged the trunk), then keep that flow's explicit call and report it. 2) record every base in a list and let readers take the first. Likely outcome: history kept; fails if: every reader must change. 3) print a warning when a focus moves the base. Likely outcome: visible; fails if: the diff is still lost. Choice 1 (85%).
## Risks and rollback
Risk: a task whose base should move (rebased work) keeps a stale base and shows others' changes; the base moves only by the explicit paths that exist today. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] find where focus stamps the base; failing tests in plugin/tests/test_focus_keeps_base.py; the fix; existing focus tests green; map note in docs/map/ops-2.md or files-lib-4.md
## Resume here
## Docs impact
docs/map/files-lib-4.md (focus start point note)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_focus_keeps_base` → ✗ exit 1 · Ran 6 tests in 16.4s (1 jobs, 8 at a time; slowest: FocusKeepsBase 5s; cpu 5.5 s) / FAILED (1 classes: test_focus_keeps_base.FocusKeepsBase) [ran] [tree 3ac9d19be6e1] [world c30dcdb9a4] (2026-11-14T08:47:07Z)
- `python3 plugin/tests/run.py test_focus_keeps_base` → ✗ exit 1 · Ran 8 tests in 19.3s (1 jobs, 8 at a time; slowest: FocusKeepsBase 6s; cpu 6.5 s) / FAILED (1 classes: test_focus_keeps_base.FocusKeepsBase) (start tree + this task's tests) [ran] [tree 7aa51217ca9b] [world c30dcdb9a4] (2026-11-14T08:49:43Z)
- `python3 plugin/tests/run.py test_focus_keeps_base` → ✗ exit 1 · Ran 8 tests in 9.9s (8 jobs, 8 at a time; slowest: FocusKeepsBase.test_a_builder_lane_focused_twice_after_a_main_focus_keeps_its_diff 1s, FocusKeepsBa … cusKeepsBase.test_a_focus_that_moves_the_task_between_checkouts_says_it_took_a_new_start 1s; cpu 4.8 s) / FAILED (3 classes: test_focus_keeps_base.FocusKeepsBase.test_a_focus_that_moves_the_task_between_checkouts_says_it_took_a_new_start, test_focus_keeps_base.FocusKeepsBase.test_a_repeat_focus_after_a_failed_first_snapshot_does_not_snapshot_the_current_files, test_focus_keeps_base.FocusKeepsBase.test_a_repeat_focus_keeps_the_base_and_says_so) [ran] [tree 7aa51217ca9b] [world c30dcdb9a4] (2026-11-14T08:49:43Z)
- `python3 plugin/tests/run.py test_focus_keeps_base` → ✗ exit 1 · Ran 8 tests in 15.5s (8 jobs, 8 at a time; slowest: FocusKeepsBase.test_a_lane_return_after_another_task_keeps_the_base 2s, FocusKeepsBase.test_a_buil … _keeps_its_diff 2s, FocusKeepsBase.test_a_return_to_a_task_focused_before_keeps_the_base 1s; cpu 7.7 s) / FAILED (3 classes: test_focus_keeps_base.FocusKeepsBase.test_a_focus_that_moves_the_task_between_checkouts_says_it_took_a_new_start, test_focus_keeps_base.FocusKeepsBase.test_a_repeat_focus_after_a_failed_first_snapshot_does_not_snapshot_the_current_files, test_focus_keeps_base.FocusKeepsBase.test_a_repeat_focus_keeps_the_base_and_says_so) (start tree + this task's tests) [ran] [tree 1b8c0b3bf0b2] [world c30dcdb9a4] (2026-11-14T08:50:39Z)
- `python3 plugin/tests/run.py test_focus_keeps_base` → ✗ exit 1 · Ran 8 tests in 11.4s (8 jobs, 8 at a time; slowest: FocusKeepsBase.test_a_builder_lane_focused_twice_after_a_main_focus_keeps_its_diff 1s, FocusKeepsBase.test_a_lane_return_after_another_task_keeps_the_base 1s, FocusKeepsBase.test_a_return_to_a_task_focused_before_keeps_the_base 1s; cpu 4.6 s; waited 7 s of 11 s wall for a slot (58%), 25 s summed over jobs) / FAILED (1 classes: test_focus_keeps_base.FocusKeepsBase.test_a_focus_that_moves_the_task_between_checkouts_says_it_took_a_new_start) [ran] [tree 1b8c0b3bf0b2] [world c30dcdb9a4] (2026-11-14T08:50:39Z)
- `python3 plugin/tests/run.py test_focus_keeps_base` → ✗ exit 1 · Ran 8 tests in 19.4s (8 jobs, 8 at a time; slowest: FocusKeepsBase.test_a_builder_lane_focused_twice_after_a_main_focus_keeps_its_diff 2s, FocusKeepsB … took_a_new_start 2s, FocusKeepsBase.test_a_lane_return_after_another_task_keeps_the_base 2s; cpu 8.1 s) / FAILED (3 classes: test_focus_keeps_base.FocusKeepsBase.test_a_focus_that_moves_the_task_between_checkouts_says_it_took_a_new_start, test_focus_keeps_base.FocusKeepsBase.test_a_repeat_focus_keeps_the_base_and_says_so, test_focus_keeps_base.FocusKeepsBase.test_a_repeat_focus_after_a_failed_first_snapshot_does_not_snapshot_the_current_files) (start tree + this task's tests) [ran] [tree 0d4a5ab47c19] [world c30dcdb9a4] (2026-11-14T08:52:08Z)
- `python3 plugin/tests/run.py test_focus_keeps_base` → exit 0 · Ran 8 tests in 10.9s (8 jobs, 8 at a time; slowest: FocusKeepsBase.test_a_builder_lane_focused_twice_after_a_main_focus_keeps_its_diff 1s, FocusKeepsBase.test_a_lane_return_after_another_task_keeps_the_base 1s, FocusKeepsBase.test_a_return_to_a_task_focused_before_keeps_the_base 1s; cpu 6.9 s) / OK [ran] [tree 0d4a5ab47c19] [world c30dcdb9a4] (2026-11-14T08:52:08Z)
- (step 1) `python3 plugin/tests/run.py test_focus_keeps_base` → exit 0 · Ran 0 tests in 3.8s (0 jobs, 8 at a time; slowest: ; cpu 1.5 s); 8 more green in the cache / OK [ran] [tree a9ec3ea9aef8] [world c30dcdb9a4] (2026-11-14T08:52:33Z)
- (audit intent) `read the report and cli._focus_edit against the request: the builder could not reproduce a repeat focus moving the base; it found and fixed the one path that empties a diff (a first snapshot that failed, then a repeat focus snapshotting the present) and made a move between checkouts say it took a new start and name the old one` → held: 8 tests, three red before; focus, lane and prove modules green; open: the failed-snapshot case is a mocked reproduction, not confirmed as what was seen on T-4605 [tree 56c00cdaf29e] (2026-11-14T08:59:00Z)
- (audit edge) `read the report and cli._focus_edit against the request: the builder could not reproduce a repeat focus moving the base; it found and fixed the one path that empties a diff (a first snapshot that failed, then a repeat focus snapshotting the present) and made a move between checkouts say it took a new start and name the old one` → held: 8 tests, three red before; focus, lane and prove modules green; open: the failed-snapshot case is a mocked reproduction, not confirmed as what was seen on T-4605 [tree 56c00cdaf29e] (2026-11-14T08:59:01Z)
- (audit adversary) `read the report and cli._focus_edit against the request: the builder could not reproduce a repeat focus moving the base; it found and fixed the one path that empties a diff (a first snapshot that failed, then a repeat focus snapshotting the present) and made a move between checkouts say it took a new start and name the old one` → held: 8 tests, three red before; focus, lane and prove modules green; open: the failed-snapshot case is a mocked reproduction, not confirmed as what was seen on T-4605 [tree 56c00cdaf29e] (2026-11-14T08:59:02Z)
- (audit intent) `re-read after merging the trunk: a repeat focus never takes a second start snapshot, says the task is already in focus, and a move between checkouts names the old start` → held: merge clean; 8 tests, three red before; the failed-snapshot case is a mocked reproduction [tree 9cea926fea31] (2026-11-14T09:33:31Z)
- (audit edge) `re-read after merging the trunk: a repeat focus never takes a second start snapshot, says the task is already in focus, and a move between checkouts names the old start` → held: merge clean; 8 tests, three red before; the failed-snapshot case is a mocked reproduction [tree 9cea926fea31] (2026-11-14T09:33:32Z)
- (audit adversary) `re-read after merging the trunk: a repeat focus never takes a second start snapshot, says the task is already in focus, and a move between checkouts names the old start` → held: merge clean; 8 tests, three red before; the failed-snapshot case is a mocked reproduction [tree 9cea926fea31] (2026-11-14T09:33:33Z)
- (ac 1) `python3 plugin/tests/run.py test_focus_keeps_base` → exit 0 · Ran 0 tests in 2.8s (0 jobs, 8 at a time; slowest: ; cpu 1.4 s); 8 more green in the cache / OK [ran] [tree cd6377839c01] [world c30dcdb9a4] (2026-11-14T10:04:10Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b67790499)` → as recorded before the merge, after lane tip b67790499 [tree cd6377839c01] (2026-11-14T10:04:10Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b67790499)` → as recorded before the merge, after lane tip b67790499 [tree cd6377839c01] (2026-11-14T10:04:10Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b67790499)` → as recorded before the merge, after lane tip b67790499 [tree cd6377839c01] (2026-11-14T10:04:10Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b67790499)` → as recorded before the merge, after lane tip b67790499 [tree cd6377839c01] (2026-11-14T10:04:10Z)
## Log
- 2026-11-14T08:44:47Z created
- 2026-11-14T08:45:27Z planned: it has criteria and steps
- 2026-11-14T08:45:29Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4626.builder.md
- 2026-11-14T08:46:03Z focused
- 2026-11-14T08:46:03Z predicted from its closes: 38 min, 1 attempt(s)
- 2026-11-14T08:48:37Z focused
- 2026-11-14T08:58:44Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-14T10:02:38Z merged worktree-agent-adf733e09a0cf5849 in merge train
- 2026-11-14T10:04:35Z done
- 2026-11-14T10:04:42Z committed 3e411dc4b (1 file)
- 2026-11-14T10:04:46Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-adf733e09a0cf5849
- 2026-11-14T10:06:53Z verified: the full suite is green on 24664f508, which contains 09a2b8dc1
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4625 [PERFORMANCE M, active, 2 steps] A close's linked-test set is computed from the task's old base, so it counts code other…
- T-4357 [FIX M, done, 4 steps] Sampo code on local models: loops are still the top failure class after the… — lesson: Before a count drives a plan, open the raw records b…
- T-4340 [FIX M, done, 3 steps] FIX: after sampo focus T-ID ran in a .claude/worktrees lane (it printed 'running the… — lesson: A guard that reads state keyed by the calle…
- decision 2026-11-06: [outward] T-2879 (the user's plugin rename ask, tier L, built in its lane): approve the plan and land it after one full review, accepting that typed…
- similar past tasks were M: consider --tier M
## Close fields
CHANGELOG: A repeat sampo focus never takes a second start snapshot (a first snapshot that failed on a loaded host no longer empties the task's diff), prints "Already in focus", and a focus that moves a task between checkouts now says it took a new start and names the old one (T-4626)
TITLE: Repeat focus keeps the task's start point; checkout moves say so (T-4626)
LESSON: A "take it once" value must be guarded by its own recorded state, not only by the value it fills: a repeat run that refills a missing sibling value from the present moment rewrites history silently.
NUMBERS: none: a correctness fix with no measured metric
DOCS: docs/map/files-lib-4.md (focus start point note)
WHY-NOT-CAUGHT: none: no test covered a failed first snapshot followed by a repeat focus, and no focus test checked the base after a commit between two focuses
## Measurements
none: a correctness fix with no measured metric
## Why not caught
none: no test covered a failed first snapshot followed by a repeat focus, and no focus test checked the base after a commit between two focuses
## Lessons
- A "take it once" value must be guarded by its own recorded state, not only by the value it fills: a repeat run that refills a missing sibling value from the present moment rewrites history silently.
## Files touched
- plugin/tests/test_focus_keeps_base.py
- plugin/lib/sampo/cli.py
- docs/map/files-lib-4.md
