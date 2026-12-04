---
id: T-4628
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-14T08:59:02Z
updated: 2026-11-14T10:54:37Z
builder_model: haiku
base: 061088cd11e6bece39e4c5c59d595cd066596d01
base_tree: f979f568f59be9100a0ee0eb327b88c6a296de3c
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-11-14T10:06:52Z
plan0_scope: []
builder_returned: 2026-11-14T10:10:57Z
lane_stop: merged 2026-11-14T10:42:06Z
verified: strong
unproven: [docs]
lane_verified: a95e56745b91097658b286826a4bf439af82c98a
---
# cli._task_files (the scope check at close) counts other tasks' plain commits as this…
## Raw request
> cli._task_files (the scope check at close) counts other tasks' plain commits as this task's edits when it has no lane_branch meta and reports 'edited outside scope' for code other lanes committed: use core.landed_change (T-4625) there too
## Interpretation
Reading 1 (chosen): the scope check at a close (cli._task_files and its callers) works out which files the task edited from the task's base to the tree. For a task with no lane_branch meta whose base is old, commits other tasks made directly on the trunk since then (subjects ending in another task's id) are counted as this task's edits, so the close reports 'edited outside scope' for code the task never touched (seen by a builder 2026-11-14 on T-4625's end-to-end test: the finish stopped at the scope-gap refusal). Wanted: for a task the trunk already holds, the scope check uses the task's own landing (core.landed_change, added by T-4625) plus its uncommitted files; another task's commits are not its edits. A task nothing landed is judged as today. Reading 2 (ruled out): drop the scope check for landed tasks; a landing that itself strays outside scope must still be named. Reading 3 (ruled out): widen every task's scope; hides real strays.
## Assumptions (confidence)
## Acceptance criteria
- [x] closing a landed task reports no scope gap for files other tasks committed since its base, still names a stray file in its own landing, and an unlanded task is judged as before — verify with `python3 plugin/tests/run.py test_scope_own_change`
## Non-goals
No change to scope globs or to the check for unlanded tasks; the refusal text stays.
## Approach (options → choice → why)
1) use what exists: core.landed_change(root, b) and cli._own_change from T-4625, cli._task_files and the scope-gap refusal, the fixtures in plugin/tests/test_close_own_change.py. Measure: tests in plugin/tests/test_scope_own_change.py: task A with scope a.py lands by a merge; another task commits b.py directly with its own id; closing A reports no scope gap (before: b.py named); A's own landing touching c.py outside its scope is still named; an unlanded task is judged as before. Likely outcome: no false 'edited outside scope'; fails if: _task_files is also used where the whole base diff is wanted (then add the landed view only at the scope check's call). 2) record the task's files at merge time on the brief and read them at close. Likely outcome: no git at close; fails if: edits after the merge are missed. 3) do less: the refusal says the files may be another task's. Likely outcome: a hint; fails if: the close is still refused. Choice 1 (85%).
## Risks and rollback
Risk: a real stray edit committed after the landing under another subject is missed; uncommitted files and files the task touched or claims stay in the set. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] read _task_files and its callers; failing tests in plugin/tests/test_scope_own_change.py; the landed view at the scope check; test_close_own_change and the close-gate modules green; map note in docs/map/files-lib-4.md
## Resume here
## Docs impact
docs/map/files-lib-4.md (scope check of a landed task, T-4628)
## Verification evidence
- `python3 plugin/tests/run.py test_scope_own_change` → ✗ exit 1 · Ran 6 tests in 6.5s (1 jobs, 8 at a time; slowest: ScopeOwnChange 2s; cpu 4.5 s) / FAILED (1 classes: test_scope_own_change.ScopeOwnChange) (start tree + this task's tests) [ran] [tree da7527d7b6a5] [world c30dcdb9a4] (2026-11-14T10:07:47Z)
- `python3 plugin/tests/run.py test_scope_own_change` → ✗ exit 1 · Ran 6 tests in 4.4s (1 jobs, 8 at a time; slowest: ScopeOwnChange 2s; cpu 2.5 s) / FAILED (1 classes: test_scope_own_change.ScopeOwnChange) [ran] [tree da7527d7b6a5] [world c30dcdb9a4] (2026-11-14T10:07:47Z)
- (ac 1) `python3 plugin/tests/run.py test_scope_own_change` → exit 0 · Ran 6 tests in 4.4s (1 jobs, 8 at a time; slowest: ScopeOwnChange 2s; cpu 4.2 s) / OK [ran] [tree baed47b5c197] [world c30dcdb9a4] (2026-11-14T10:07:56Z)
- (step 1) `python3 plugin/tests/run.py test_scope_own_change` → exit 0 · Ran 6 tests in 4.4s (1 jobs, 8 at a time; slowest: ScopeOwnChange 2s; cpu 4.2 s) / OK [ran] [tree baed47b5c197] [world c30dcdb9a4] (2026-11-14T10:07:56Z)
- (step 1) `python3 plugin/tests/run.py test_scope_own_change` → exit 0 · Ran 0 tests in 2.7s (0 jobs, 8 at a time; slowest: ; cpu 1.4 s); 6 more green in the cache / OK [ran] [tree 004782d337f6] [world c30dcdb9a4] (2026-11-14T10:08:09Z)
- (audit intent) `read the 3-line change in cli._task_files and the tests against the request, and re-ran test_scope_own_change, test_close_own_change and test_close_gates in the lane (35 green at this code): a task the trunk holds, outside a lane and with no lane tip, has its scope check fed by its own landing; another task's direct commit or merge is not named; a stray in its own landing or uncommitted is still named; an unlanded task is judged from its base` → held: red recorded before the fix by the builder's prove; note: the builder's report gave timings that do not match its run length, so its wider green claims rest on the train's gate, not on its word [tree f979f568f59b] (2026-11-14T10:10:09Z)
- (audit edge) `read the 3-line change in cli._task_files and the tests against the request, and re-ran test_scope_own_change, test_close_own_change and test_close_gates in the lane (35 green at this code): a task the trunk holds, outside a lane and with no lane tip, has its scope check fed by its own landing; another task's direct commit or merge is not named; a stray in its own landing or uncommitted is still named; an unlanded task is judged from its base` → held: red recorded before the fix by the builder's prove; note: the builder's report gave timings that do not match its run length, so its wider green claims rest on the train's gate, not on its word [tree f979f568f59b] (2026-11-14T10:10:10Z)
- (audit adversary) `read the 3-line change in cli._task_files and the tests against the request, and re-ran test_scope_own_change, test_close_own_change and test_close_gates in the lane (35 green at this code): a task the trunk holds, outside a lane and with no lane tip, has its scope check fed by its own landing; another task's direct commit or merge is not named; a stray in its own landing or uncommitted is still named; an unlanded task is judged from its base` → held: red recorded before the fix by the builder's prove; note: the builder's report gave timings that do not match its run length, so its wider green claims rest on the train's gate, not on its word [tree f979f568f59b] (2026-11-14T10:10:10Z)
- (ac 1) `python3 plugin/tests/run.py test_scope_own_change` → exit 0 · Ran 0 tests in 1.2s (0 jobs, 8 at a time; slowest: ; cpu 1.0 s); 6 more green in the cache / OK [ran] [tree 21870ed60654] [world c30dcdb9a4] (2026-11-14T10:42:13Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 1394b1a29)` → as recorded before the merge, after lane tip 1394b1a29 [tree 21870ed60654] (2026-11-14T10:42:13Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 1394b1a29)` → as recorded before the merge, after lane tip 1394b1a29 [tree 21870ed60654] (2026-11-14T10:42:13Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 1394b1a29)` → as recorded before the merge, after lane tip 1394b1a29 [tree 21870ed60654] (2026-11-14T10:42:13Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 1394b1a29)` → as recorded before the merge, after lane tip 1394b1a29 [tree 21870ed60654] (2026-11-14T10:42:13Z)
## Log
- 2026-11-14T08:59:02Z created
- 2026-11-14T10:06:29Z planned: it has criteria and steps
- 2026-11-14T10:06:32Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4628.builder.md
- 2026-11-14T10:06:52Z focused
- 2026-11-14T10:06:52Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-11-14T10:09:03Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-14T10:42:06Z merged worktree-agent-ade3af2eb0a709565 in merge train
- 2026-11-14T10:42:20Z done
- 2026-11-14T10:42:29Z committed 1c428955b (1 file)
- 2026-11-14T10:42:34Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ade3af2eb0a709565
- 2026-11-14T10:54:37Z verified: the full suite is green on fd1540a56, which contains a95e56745
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4625 [PERFORMANCE M, done, 2 steps] A close's linked-test set is computed from the task's old base, so it counts code other… — lesson: A diff from a task's recorded ba…
- T-3968 [FIX M, done, 3 steps] FIX: a merged lane's task closed from the main checkout is judged on the whole main diff… — lesson: A close that measures "since base" agai…
- research T-4222-review: Verdict: changes needed.** I could not run anything, so every test result below is unverified. The structure is sound and I found no injection pa…
- decision 2026-10-30: [cites: the user's steer 2026-10-30 (seventh): STANDING INTENT] [check: pending T-2191] The user's standing intent (on top of every earlier steer, u…
## Close fields
CHANGELOG: The close's scope check now judges a task the trunk already holds by its own landing, so other tasks' commits since its base no longer read as "edited outside scope" (T-4628).
TITLE: A landed task's scope check uses its own landing (T-4628)
LESSON: When a fix makes one measure of "this task's change" use the task's own landing, sweep every sibling measure that diffs from the same old base (scope, tests, landed line), or the same over-count reappears there.
NUMBERS: none: a correctness fix with no metric.
DOCS: docs/map/files-lib-4.md (scope check of a landed task, T-4628)
## Measurements
none: a correctness fix with no metric.
## Lessons
- When a fix makes one measure of "this task's change" use the task's own landing, sweep every sibling measure that diffs from the same old base (scope, tests, landed line), or the same over-count reappears there.
## Files touched
- plugin/tests/test_scope_own_change.py
- plugin/lib/sampo/cli.py
- docs/map/files-lib-4.md
