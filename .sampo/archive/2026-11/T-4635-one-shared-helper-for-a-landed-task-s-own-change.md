---
id: T-4635
type: CLEAN
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-14T10:54:21Z
updated: 2026-11-14T18:11:32Z
builder_model: haiku
base: 8337079897eabca5efd6cde8780df9728e24b11e
base_tree: 6e84c416fbd3602cc4ab6c9e99100a80133a3390
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-14T11:49:02Z
plan0_scope: []
builder_returned: 2026-11-14T12:43:08Z
lane_stop: merged 2026-11-14T17:33:48Z
verified: strong
unproven: [docs]
lane_verified: 0c645459ecd5499d357cbaf96d7faf2626c8b0a8
---
# One shared helper for a landed task's own change at close: _self_docs_gaps,…
## Raw request
> One shared helper for a landed task's own change at close: _self_docs_gaps, _proved_gaps, _file_map_gaps, _tier_drift, _deleted and the debug-scaffold scan in cli.py still read base..tree and over-count other lanes' code for a task the trunk already holds (T-4632's sweep); route them and the four already fixed (affected, _task_files, _landed, _owed_companions) through one function so a new reader cannot repeat it, with a test that fails when a close-time reader diffs the base directly
## Interpretation
Reading 1 (chosen): four close-time readers in cli.py were fixed one at a time (affected tests T-4625, _task_files T-4628, _landed and _owed_companions T-4632) to judge a task the trunk already holds by its own landing (core.landed_change through cli._own_change) and not by base..tree, which also holds every lane landed since. T-4632's sweep found six more that still diff the base: _self_docs_gaps, _proved_gaps, _file_map_gaps, _tier_drift, _deleted and the debug-scaffold scan. Wanted: one function in cli.py that answers 'this task's own changed files (and, where a reader needs it, its own diff text)' for landed and unlanded tasks alike; all ten readers call it; and a test that reads cli.py's source tree (ast, not a text search) and fails when a close-time function computes a base..tree diff itself, so an eleventh reader cannot repeat the fault. Each of the six gets a fixture first that shows whether it over-counts today (a landed task plus another task's later commit); one that does not is still routed, with its pin test. Reading 2 (ruled out): fix the six one by one as before; the fault has now come back four times. Reading 3 (ruled out): rewrite the recorded base at landing; readers outside the close rely on it.
## Assumptions (confidence)
## Acceptance criteria
- [x] every close-time reader of a task's change in cli.py goes through one function, each of the six named readers judges a landed task on its own landing and an unlanded one as before, and a guard test fails when a close-time function diffs the base itself — verify with `python3 plugin/tests/run.py test_close_one_view`
## Non-goals
No behaviour change for unlanded tasks or inside lanes; the recorded base is not rewritten; train and ship callers untouched; no new gate.
## Approach (options → choice → why)
1) use what exists: cli._own_change and core.landed_change, the fixtures in plugin/tests/test_close_own_change.py, test_scope_own_change.py and test_landed_view_siblings.py, python's ast for the guard test. Measure: plugin/tests/test_close_one_view.py: per reader, a landed task with another task's later commit is judged on its own files only and an unlanded task as before; the ast guard fails on a planted close-time function that diffs the base and passes on the tree as changed. Likely outcome: ten readers on one view and a tripwire; fails if: a reader needs the whole base diff by design (then it is named in an allow-list in the guard test with the reason beside it). 2) a decorator that hands every close-time gate the view as an argument. Likely outcome: no reader can reach the base; fails if: it rewrites every gate's signature at once and breaks callers outside the close. 3) do less: route the six with no guard test. Likely outcome: today's over-counts gone; fails if: the next reader repeats it. Choice 1 (80%).
## Risks and rollback
Risk: a gate goes quiet for a file the task really changed before landing under another commit; touched and claimed files stay in the view as in T-4625, and each reader has its own-files test. Rollback: revert the commit.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/lib/sampo/core.py, MASTER.md, plugin/lib/sampo/lanes.py.
## Execution prompt
## Steps
1. [x] a fixture per reader showing today's verdict; failing tests in plugin/tests/test_close_one_view.py with the ast guard; the one function and the ten call sites; test_close_own_change, test_scope_own_change, test_landed_view_siblings and test_close_gates green; map note in docs/map/files-lib-4.md
## Resume here
<!-- auto -->
- 2026-11-14T12:03:48Z step 1/1: a fixture per reader showing today's verdict; failing tests in plugin/tests/test_close_one_view.py with the ast guard; the one function and the ten call sites; test_close_own_change, test_scope_own_change, test_landed_view_siblings and test_close_gates green; map note in docs/map/files-lib-4.md
- git: worktree-agent-aae189fb91d6355c2; 8 uncommitted: docs/map/files-lib-4.md, docs/map/ops-2.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/tests/test_file_map_close.py, plugin/tests/test_finish_proved.py, plugin/tests/test_finish_self_docs.py, plugin/tests/test_close_one_view.py
- touched since last checkpoint: plugin/lib/sampo/core.py, plugin/lib/sampo/cli.py, plugin/tests/test_close_one_view.py, plugin/tests/test_finish_proved.py, plugin/tests/test_file_map_close.py, plugin/tests/test_finish_self_docs.py, docs/map/files-lib-4.md, docs/map/ops-2.md
## Docs impact
docs/map/files-lib-4.md (the view, its ten readers and the guard), docs/map/ops-2.md (affected now reads through `cli._own_view`)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_close_one_view` → ✗ exit 1 · Ran 31 tests in 125.2s (8 jobs, 8 at a time; slowest: TheView 3s, Deleted 2s, Scaffolding 2s; cpu 12.9 s; waited 102 s of 125 s wall for a slot (82%), 271 s summed over jobs) / FAILED (8 classes: test_close_one_view.Guard, test_close_one_view.TheView, test_close_one_view.Deleted, test_close_one_view.Scaffolding, test_close_one_view.FileMap, +3 more) [ran] [tree 05e8ef024681] [world c30dcdb9a4] (2026-11-14T11:55:57Z)
- (ac 1) `python3 plugin/tests/run.py test_close_one_view` → exit 0 · (no output) [ran] [tree d4f130d8cc50] [world c30dcdb9a4] (2026-11-14T12:04:44Z)
- (step 1) `python3 plugin/tests/run.py test_close_one_view` → exit 0 · (no output) [ran] [tree d4f130d8cc50] [world c30dcdb9a4] (2026-11-14T12:04:44Z)
- (step 1) `python3 plugin/tests/run.py test_close_one_view` → exit 0 · Ran 5 tests in 9.9s (1 jobs, 8 at a time; slowest: TheView 4s; cpu 5.9 s); 26 more green in the cache / OK [ran] [tree 8d04c4a775dc] [world c30dcdb9a4] (2026-11-14T12:08:32Z)
- `python3 plugin/tests/run.py test_close_one_view` → ✗ exit 1 · Ran 31 tests in 116.0s (8 jobs, 8 at a time; slowest: TheView 4s, Scaffolding 2s, Deleted 2s; cpu 15.6 s; waited 80 s of 116 s wall for a slot (69%), 177 s summed over jobs) / FAILED (8 classes: test_close_one_view.TheView, test_close_one_view.Deleted, test_close_one_view.Scaffolding, test_close_one_view.FileMap, test_close_one_view.Proved, +3 more) (start tree + this task's tests) [ran] [tree 251d9d6c13d7] [world c30dcdb9a4] (2026-11-14T12:45:25Z)
- `python3 plugin/tests/run.py test_close_one_view` → exit 0 · Ran 3 tests in 10.2s (1 jobs, 8 at a time; slowest: SelfDocs 2s; cpu 5.1 s); 28 more green in the cache / OK [ran] [tree 251d9d6c13d7] [world c30dcdb9a4] (2026-11-14T12:45:25Z)
- (audit self) `lane diff read from the main checkout: cli._OwnView and _own_view; ten readers routed; core.landed_change also returns the landing commits; guard test parses cli.py with ast and has a reasoned allow-list of nine functions with a stale-entry test` → pass: proved red to green (8 classes fail on the start tree) [tree 6e84c416fbd3] (2026-11-14T13:29:58Z)
- (audit intent) `asked: one function for a landed task's own change, the six named readers routed with the four fixed ones, and a test that fails a new reader diffing the base; all three are in the diff` → pass [tree 6e84c416fbd3] (2026-11-14T13:29:59Z)
- (audit maintainer) `the guard matches diff primitives by name, so a reader that diffs through a new helper slips past (named in the builder's report); unlanded tasks, lanes and since/only callers keep the base..tree path; a file both in the landing and uncommitted may count twice in tier drift` → pass with those two limits recorded [tree 6e84c416fbd3] (2026-11-14T13:29:59Z)
- (ac 1) `python3 plugin/tests/run.py test_close_one_view` → exit 0 · Ran 0 tests in 3.5s (0 jobs, 8 at a time; slowest: ; cpu 1.9 s); 31 more green in the cache / OK [ran] [tree ebc1fc53f649] [world c30dcdb9a4] (2026-11-14T17:35:11Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5308c7ee8)` → as recorded before the merge, after lane tip 5308c7ee8 [tree ebc1fc53f649] (2026-11-14T17:35:11Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5308c7ee8)` → as recorded before the merge, after lane tip 5308c7ee8 [tree ebc1fc53f649] (2026-11-14T17:35:11Z)
## Log
- 2026-11-14T10:54:21Z created
- 2026-11-14T11:48:15Z planned: it has criteria and steps
- 2026-11-14T11:48:28Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4635.builder.md
- 2026-11-14T11:49:02Z focused
- 2026-11-14T11:49:02Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-14T11:49:09Z focused
- 2026-11-14T12:43:09Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-14T17:33:48Z merged worktree-agent-aae189fb91d6355c2 in merge train
- 2026-11-14T17:35:51Z done
- 2026-11-14T17:36:02Z committed 6944a34e3 (1 file)
- 2026-11-14T17:36:08Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aae189fb91d6355c2
- 2026-11-14T18:11:32Z verified: the full suite is green on 35dda7d2e, which contains 0c645459e
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4632 [FIX S, done, 1 steps] cli._landed (the close's Landed line) and _owed_companions still diff base..tree and may… — lesson: When a fix teaches one close-time reade…
- T-4628 [FIX S, done, 1 steps] cli._task_files (the scope check at close) counts other tasks' plain commits as this… — lesson: When a fix makes one measure of "this task'…
- T-4625 [PERFORMANCE M, done, 2 steps] A close's linked-test set is computed from the task's old base, so it counts code other… — lesson: A diff from a task's recorded ba…
- decision 2026-11-01: [confidence: 75%] Fold six verbs (proof, triggers, calibration, incident, sweep, instruments) into prove, outcomes, capture, projects and which, and…
## Close fields
CHANGELOG: The close-time readers (affected, landed line, task files, self docs, proof, file map, tier drift, deleted files, scaffolding) read a landed task's own landing through one shared view, so other lanes' later code no longer counts as its change, and a guard test fails any new reader that diffs a base itself (T-4635)
TITLE: Close-time readers share one landing-aware view of a task's change (T-4635)
LESSON: When several readers must agree on "this task's change", route them through one view and add an AST guard that fails any new reader reading a base diff itself, instead of fixing each reader in turn.
NUMBERS: none: a correctness change; the six readers' wrong verdicts for a landed task went from 6 of 6 red fixtures to 0 (test_close_one_view)
DOCS: docs/map/files-lib-4.md (the view, its ten readers and the guard), docs/map/ops-2.md (affected now reads through `cli._own_view`)
WHY-NOT-CAUGHT: none: the earlier landed-task fixes (T-4632, T-4634) patched `cli._landed` and `_owed_companions` one reader at a time, with no test asserting that every close-time reader of a base diff shared one view; the new guard in test_close_one_view is that test.
## Behaviour lock
none: the builder hook refused the lock run inside the lane before the first edit (T-4514; captured as T-4648). In its place: each of the ten readers has a fixture that pins the unlanded behaviour as before, the neighbouring close modules ran green on the lane after the change (188 and 330 tests), and the criterion test was proved red on the start tree
## Measurements
none: a correctness change; the six readers' wrong verdicts for a landed task went from 6 of 6 red fixtures to 0 (test_close_one_view)
## Why not caught
none: the earlier landed-task fixes (T-4632, T-4634) patched `cli._landed` and `_owed_companions` one reader at a time, with no test asserting that every close-time reader of a base diff shared one view; the new guard in test_close_one_view is that test.
## Lessons
- When several readers must agree on "this task's change", route them through one view and add an AST guard that fails any new reader reading a base diff itself, instead of fixing each reader in turn.
## Files touched
- .fm-scratch/fn.py
- plugin/tests/test_close_one_view.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/cli.py
- plugin/tests/test_finish_proved.py
- plugin/tests/test_file_map_close.py
- plugin/tests/test_finish_self_docs.py
- docs/map/files-lib-4.md
- docs/map/ops-2.md
