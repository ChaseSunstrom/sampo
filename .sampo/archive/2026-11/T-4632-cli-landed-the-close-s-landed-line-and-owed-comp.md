---
id: T-4632
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-14T10:10:10Z
updated: 2026-11-14T11:57:38Z
builder_model: haiku
base: 765b21c1983fa48d128d5d0f0435c0148a7ada80
base_tree: db972f80ee0c8565f97fd062e86765c99de2bdb1
predict_minutes: 37
predict_attempts: 1
plan0_at: 2026-11-14T10:45:20Z
plan0_scope: []
builder_returned: 2026-11-14T10:53:49Z
lane_stop: merged 2026-11-14T11:35:48Z
verified: strong
unproven: [docs]
lane_verified: 79e5a9972d057a66182748bdf9d6f64fa5c195b8
---
# cli._landed (the close's Landed line) and _owed_companions still diff base..tree and may…
## Raw request
> cli._landed (the close's Landed line) and _owed_companions still diff base..tree and may over-count other lanes' code for a landed task: give them the landed view (core.landed_change) as T-4625 and T-4628 did for tests and scope
## Interpretation
Reading 1 (chosen): T-4625 (linked tests) and T-4628 (scope check) made a close judge a task the trunk already holds by its own landing (core.landed_change) and not by the diff from its old base, which also holds every lane landed since. Two siblings in cli.py still read base..tree for a landed task: _landed (the close's 'Landed:' line, which counts files and commits) and _owed_companions (which companion files, such as docs or tests, the change owes). Wanted: first show with a fixture whether each over-counts (a landed task plus another task's later commits); where it does, feed it the landed view the same way; where it does not, pin that with a test and say so. Then sweep cli.py for any other reader of the task's base diff used at close and list each with its verdict in the report. Reading 2 (ruled out): change the brief's base at landing; other readers rely on the recorded base. Reading 3 (ruled out): only the two named functions without a sweep; the same over-count has now surfaced three times.
## Assumptions (confidence)
## Acceptance criteria
- [x] for a landed task the close's Landed line and owed-companions check count only its own landing plus uncommitted and touched files, an unlanded task is judged as before, and the report lists every other close-time reader of the base diff with its verdict — verify with `python3 plugin/tests/run.py test_landed_view_siblings`
## Non-goals
No change for unlanded tasks or inside lanes; the recorded base is not rewritten; train and ship callers untouched.
## Approach (options → choice → why)
1) use what exists: core.landed_change and cli._own_change, the fixtures in plugin/tests/test_close_own_change.py and test_scope_own_change.py, grep for readers of meta base in cli.py (base..tree diffs, smap.changed with the task's base). Measure: tests in plugin/tests/test_landed_view_siblings.py: for _landed and _owed_companions, a landed task with another task's later commit: the other task's files are not counted or owed; the task's own files are; an unlanded task is judged as before. Likely outcome: the close's lines and owed files name only the task's change; fails if: a reader needs the whole base diff by design (then leave it and say why in the report). 2) one helper every close-time reader must call, replacing direct base diffs. Likely outcome: no fourth sibling later; fails if: the refactor touches many call sites at once and breaks unlanded paths. 3) do less: fix only _landed's line. Likely outcome: a correct line; fails if: owed companions still over-ask. Choice 1 (80%), with the sweep's list as the input for option 2 later.
## Risks and rollback
Risk: a companion the task really owes (a doc for code it changed before landing under another commit) is no longer asked for; touched and claimed files stay in the view as in T-4625. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] reproduce each sibling's over-count in a fixture; failing tests in plugin/tests/test_landed_view_siblings.py; the landed view where it over-counts; the sweep list; test_close_own_change, test_scope_own_change and test_close_gates green; map note in docs/map/files-lib-4.md
## Resume here
## Docs impact
docs/map/files-lib-4.md (one bullet for the landed view in `_landed` and `_owed_companions`)
## Verification evidence
- `python3 plugin/tests/run.py test_landed_view_siblings` → ✗ exit 1 · Ran 9 tests in 18.1s (2 jobs, 8 at a time; slowest: LandedLine 4s, OwedCompanions 3s; cpu 7.0 s) / FAILED (2 classes: test_landed_view_siblings.LandedLine, test_landed_view_siblings.OwedCompanions) (start tree + this task's tests) [ran] [tree 64c8ec634b3d] [world c30dcdb9a4] (2026-11-14T10:47:27Z)
- `python3 plugin/tests/run.py test_landed_view_siblings` → ✗ exit 1 · Ran 9 tests in 16.2s (2 jobs, 8 at a time; slowest: LandedLine 4s, OwedCompanions 3s; cpu 6.6 s) / FAILED (2 classes: test_landed_view_siblings.LandedLine, test_landed_view_siblings.OwedCompanions) [ran] [tree 64c8ec634b3d] [world c30dcdb9a4] (2026-11-14T10:47:27Z)
- (step 1) `python3 plugin/tests/run.py test_landed_view_siblings` → exit 0 · Ran 0 tests in 2.8s (0 jobs, 8 at a time; slowest: ; cpu 1.5 s); 9 more green in the cache / OK [ran] [tree b096054e2946] [world c30dcdb9a4] (2026-11-14T10:48:12Z)
- (audit intent) `read the report and the two small changes in cli._landed and cli._owed_companions against the request: outside a lane both now take the landed view through _own_change; the builder reproduced both over-counts first (the Landed line named another task's commit; a file another task added counted as this task's add) and listed every other close-time reader of the base diff with a verdict` → held: 9 tests red before and green after, 35 close tests green; _own_change falls back to the old diff on any git error; open: six further readers still over-count (captured as one task with a shared helper); the Landed sha tests lean on git's history simplification through a no-ff merge [tree db972f80ee0c] (2026-11-14T10:54:19Z)
- (audit edge) `read the report and the two small changes in cli._landed and cli._owed_companions against the request: outside a lane both now take the landed view through _own_change; the builder reproduced both over-counts first (the Landed line named another task's commit; a file another task added counted as this task's add) and listed every other close-time reader of the base diff with a verdict` → held: 9 tests red before and green after, 35 close tests green; _own_change falls back to the old diff on any git error; open: six further readers still over-count (captured as one task with a shared helper); the Landed sha tests lean on git's history simplification through a no-ff merge [tree db972f80ee0c] (2026-11-14T10:54:19Z)
- (audit adversary) `read the report and the two small changes in cli._landed and cli._owed_companions against the request: outside a lane both now take the landed view through _own_change; the builder reproduced both over-counts first (the Landed line named another task's commit; a file another task added counted as this task's add) and listed every other close-time reader of the base diff with a verdict` → held: 9 tests red before and green after, 35 close tests green; _own_change falls back to the old diff on any git error; open: six further readers still over-count (captured as one task with a shared helper); the Landed sha tests lean on git's history simplification through a no-ff merge [tree db972f80ee0c] (2026-11-14T10:54:20Z)
- (ac 1) `python3 plugin/tests/run.py test_landed_view_siblings` → exit 0 · Ran 5 tests in 11.1s (1 jobs, 8 at a time; slowest: LandedLine 4s; cpu 5.5 s); 4 more green in the cache / OK [ran] [tree 225e9417d5dd] [world c30dcdb9a4] (2026-11-14T11:36:20Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9a6bf0444)` → as recorded before the merge, after lane tip 9a6bf0444 [tree 225e9417d5dd] (2026-11-14T11:36:20Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9a6bf0444)` → as recorded before the merge, after lane tip 9a6bf0444 [tree 225e9417d5dd] (2026-11-14T11:36:20Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9a6bf0444)` → as recorded before the merge, after lane tip 9a6bf0444 [tree 225e9417d5dd] (2026-11-14T11:36:20Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9a6bf0444)` → as recorded before the merge, after lane tip 9a6bf0444 [tree 225e9417d5dd] (2026-11-14T11:36:20Z)
## Log
- 2026-11-14T10:10:10Z created
- 2026-11-14T10:44:52Z planned: it has criteria and steps
- 2026-11-14T10:44:55Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4632.builder.md
- 2026-11-14T10:45:20Z focused
- 2026-11-14T10:45:20Z predicted from its closes: 37 min, 1 attempt(s)
- 2026-11-14T10:53:50Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-14T11:35:48Z merged worktree-agent-a3e840230adba90cd in merge train
- 2026-11-14T11:36:38Z done
- 2026-11-14T11:36:48Z committed 2092c38f2 (1 file)
- 2026-11-14T11:36:53Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a3e840230adba90cd
- 2026-11-14T11:57:38Z verified: the full suite is green on ed804d9b9, which contains 79e5a9972
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4628 [FIX S, done, 1 steps] cli._task_files (the scope check at close) counts other tasks' plain commits as this… — lesson: When a fix makes one measure of "this task'…
- T-4625 [PERFORMANCE M, done, 2 steps] A close's linked-test set is computed from the task's old base, so it counts code other… — lesson: A diff from a task's recorded ba…
- T-4605 [FIX M, done, 1 steps] Find the test that builds a Project with an empty or relative state folder and leaked… — lesson: When a cached pass is keyed on a narrower …
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
## Close fields
CHANGELOG: The close's Landed line and owed-companions check judge a task the trunk already holds by its own landing, not by every commit other tasks put on the trunk since its base (T-4632).
TITLE: Landed task's Landed line and owed companions use its own landing (T-4632)
LESSON: When a fix teaches one close-time reader to judge a landed task by its own landing, sweep every reader of the base diff in the same task and list each verdict; the same over-count surfaces once per reader otherwise.
NUMBERS: none: a correctness fix; 9 red tests before, 9 green after (run.py test_landed_view_siblings)
DOCS: docs/map/files-lib-4.md (one bullet for the landed view in `_landed` and `_owed_companions`)
WHY-NOT-CAUGHT: T-4625 and T-4628 fixed only the readers that had failed; no test or gate listed every close-time reader of the base diff, so `_landed` and `_owed_companions` kept the over-count until the sweep.
## Measurements
none: a correctness fix; 9 red tests before, 9 green after (run.py test_landed_view_siblings)
## Why not caught
T-4625 and T-4628 fixed only the readers that had failed; no test or gate listed every close-time reader of the base diff, so `_landed` and `_owed_companions` kept the over-count until the sweep.
## Lessons
- When a fix teaches one close-time reader to judge a landed task by its own landing, sweep every reader of the base diff in the same task and list each verdict; the same over-count surfaces once per reader otherwise.
## Files touched
- plugin/tests/test_landed_view_siblings.py
- plugin/lib/sampo/cli.py
- docs/map/files-lib-4.md
