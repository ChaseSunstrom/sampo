---
id: T-4625
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-14T08:44:46Z
updated: 2026-11-14T10:06:53Z
builder_model: haiku
base: 384ecc6f76df5048e80b65e988bdc9efba0658d1
base_tree: 86372eb615af5822a57a8f4eb5acab9044af739b
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-14T08:45:55Z
plan0_scope: []
builder_returned: 2026-11-14T08:58:46Z
lane_stop: merged 2026-11-14T10:02:37Z
verified: strong
unproven: [docs, perf-typed]
lane_verified: bd1668b0b3e921601ad7586fcede53f9126354cf
---
# A close's linked-test set is computed from the task's old base, so it counts code other…
## Raw request
> A close's linked-test set is computed from the task's old base, so it counts code other lanes landed since and inflates the rerun (T-4607: about 480 modules for a test-only change): compute it from the task's own commits (its merge's diff)
## Interpretation
Reading 1 (chosen): at a close, the tests linked to the task (the affected step of sampo task finish/done) are worked out from the diff between the task's recorded base and the current tree. For a task that landed by a train, the trunk has moved since that base by every other lane that landed, so the diff holds their code too and the linked set balloons: T-4607 (2026-11-14), a change to two test files and helpers.py, re-ran about 480 modules for 1622 s at its close. Wanted: the linked set of a landed task comes from the task's own change: the diff its merge commit brought in (first parent to merge), or its own commits when it was committed directly; a task not yet landed keeps base-to-tree as today. Measured scenario: a fixture project where task A changes one module with one linked test, another lane lands code touching many modules after A's base, then A is closed: the affected step runs A's one test module, where before it ran the other lane's too. Reading 2 (ruled out): skip the affected step when a train landed the task; a hand edit after landing must still be tested. Reading 3 (ruled out): cap the number of modules; the wrong ones would still run.
## Assumptions (confidence)
## Acceptance criteria
- [x] closing a task that a merge landed selects the tests linked to that task's own change, not to code other lanes landed since its base, with the selected-module count for the fixture scenario reported before and after, and an unlanded task is selected as before — verify with `python3 plugin/tests/run.py test_close_own_change`
## Non-goals
A task not landed by a merge is selected as today; no gate is skipped; no cap on modules; the train's own gate selection is untouched.
## Approach (options → choice → why)
1) use what exists: the close's affected step in cli.py (grep 'affected' near the Close steps timing code and the function that maps changed files to test modules), the brief's recorded base and the landed merge's sha that sampo lane merge records on the brief (grep 'Landed' and meta keys for the merge sha), git diff-tree on a merge's first parent, the existing fixtures in test_lane_train.TrainCase and test_close_step_times. Speed-up measured: the scenario above, counting the modules the affected step selects before and after (many to 1) and the step's seconds. Likely outcome: closes after a train test only the task's own change; fails if: the brief does not record the merge sha (then find the merge by its subject 'Merge T-ID' on the trunk's first-parent history, and fall back to today's diff when none is found). 2) compute the linked set once at merge time and store it on the brief for the close to read. Likely outcome: no git work at close; fails if: edits made after the merge and before the close are missed (the close must add the files changed since the merge that the task's scope names). 3) do less: leave selection alone and rely on T-4605's reuse of the post-merge full suite. Likely outcome: reuse when that suite is green on the same tree; fails if: the tree moved again or the suite has not finished, which is the common case in a busy hour. Choice 1 (80%). 
## Risks and rollback
Risk: a landed task whose close-time tree holds hand edits made after the merge would miss tests for them; files changed since the merge inside the task's scope are added to its own diff. Rollback: revert the commit.
Blast radius (sampo graph blast): co-changes plugin/tests/test_run.py, docs/map/ops-1.md, plugin/tests/test_run_cache.py, plugin/tests/test_slots.py, plugin/lib/sampo/core.py; past FIXes T-3246.
## Execution prompt
## Steps
1. [x] run the measured scenario on the start tree and record the module count: python3 plugin/tests/run.py test_close_own_change
2. [x] find the affected step's diff source and the merge sha on the brief; failing tests in plugin/tests/test_close_own_change.py for the scenario, the unlanded case and the edit-after-merge case; the change; the count after; map note in docs/map/ops-2.md or files-lib-4.md
## Resume here
<!-- auto -->
- 2026-11-14T08:51:23Z step 2/2: find the affected step's diff source and the merge sha on the brief; failing tests in plugin/tests/test_close_own_change.py for the scenario, the unlanded case and the edit-after-merge case; the change; the count after; map note in docs/map/ops-2.md or files-lib-4.md
- git: worktree-agent-a3116b2132fa87d65; 2 uncommitted: plugin/lib/sampo/core.py, plugin/tests/test_close_own_change.py
- touched since last checkpoint: plugin/tests/test_close_own_change.py, plugin/lib/sampo/core.py
## Docs impact
docs/map/ops-2.md (the landed task's own change note)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_close_own_change 2>&1 | tail -80` → ✗ exit 1 · Ran 7 tests in 25.1s (1 jobs, 8 at a time; slowest: OwnChange 9s; cpu 8.4 s) / FAILED (1 classes: test_close_own_change.OwnChange) [ran] [tree a0649d18b9be] [world c30dcdb9a4] (2026-11-14T08:48:03Z)
- (ac 1) `python3 plugin/tests/run.py test_close_own_change 2>&1 | grep -v "ResourceWarning\|json.load" | tail -60` → ✗ exit 1 · Ran 8 tests in 23.7s (8 jobs, 8 at a time; slowest: OwnChange.test_a_landed_task_is_selected_by_its_merge_not_by_the_code_other_lanes_landed_since_its … ter_the_merge_counts_when_the_task_names_the_file, test_close_own_change.OwnChange.test_a_landed_task_is_selected_by_its_merge_not_by_the_code_other_lanes_landed_since_its_base, test_close_own_change.OwnChange.test_a_lane_that_landed_after_the_task_is_left_out_too, test_close_own_change.OwnChange.test_a_task_committed_directly_is_selected_by_its_own_commits, test_close_own_change.OwnChange.test_an_edit_after_the_merge_is_still_tested, +1 more) [ran] [tree c96d9efb07cc] [world c30dcdb9a4] (2026-11-14T08:50:46Z)
- (ac 1) `python3 plugin/tests/run.py test_close_own_change` → exit 0 · Ran 8 tests in 15.4s (8 jobs, 8 at a time; slowest: OwnChange.test_the_closing_run_runs_only_the_tasks_own_module 3s, OwnChange.test_a_task_committed_directly_is_selected_by_its_own_commits 2s, OwnChange.test_a_lane_that_landed_after_the_task_is_left_out_too 2s; cpu 10.2 s; waited 6 s of 15 s wall for a slot (42%), 23 s summed over jobs) / OK [ran] [tree 78e6a24e0dd4] [world c30dcdb9a4] (2026-11-14T08:53:08Z)
- (step 2) `python3 plugin/tests/run.py test_close_own_change` → exit 0 · Ran 8 tests in 15.4s (8 jobs, 8 at a time; slowest: OwnChange.test_the_closing_run_runs_only_the_tasks_own_module 3s, OwnChange.test_a_task_committed_directly_is_selected_by_its_own_commits 2s, OwnChange.test_a_lane_that_landed_after_the_task_is_left_out_too 2s; cpu 10.2 s; waited 6 s of 15 s wall for a slot (42%), 23 s summed over jobs) / OK [ran] [tree 78e6a24e0dd4] [world c30dcdb9a4] (2026-11-14T08:53:08Z)
- `python3 plugin/tests/run.py test_close_own_change -k a_landed_task_is_selected` → ✗ exit 1 · Ran 1 tests in 9.6s (1 jobs, 8 at a time; slowest: OwnChange 2s; cpu 4.3 s) / FAILED (1 classes: test_close_own_change.OwnChange) (start tree + this task's tests) [ran] [tree ea900920c7d6] [world c30dcdb9a4] (2026-11-14T08:53:28Z)
- `python3 plugin/tests/run.py test_close_own_change -k a_landed_task_is_selected` → ✗ exit 1 · Ran 1 tests in 3.8s (1 jobs, 8 at a time; slowest: OwnChange 2s; cpu 1.2 s) / FAILED (1 classes: test_close_own_change.OwnChange) [ran] [tree ea900920c7d6] [world c30dcdb9a4] (2026-11-14T08:53:28Z)
- (step 1) `python3 plugin/tests/run.py test_close_own_change -k a_landed_task_is_selected` → ✗ exit 1 · Ran 1 tests in 3.1s (1 jobs, 8 at a time; slowest: OwnChange 1s; cpu 1.2 s) / FAILED (1 classes: test_close_own_change.OwnChange) [ran] [tree ea900920c7d6] [world c30dcdb9a4] (2026-11-14T08:53:40Z)
- (step 2) `python3 plugin/tests/run.py test_close_own_change` → exit 0 · Ran 0 tests in 2.8s (0 jobs, 8 at a time; slowest: ; cpu 1.5 s); 8 more green in the cache / OK [ran] [tree 69efd1923002] [world c30dcdb9a4] (2026-11-14T08:53:53Z)
- (audit intent) `read the report, core.landed_change and cli._own_change against the request: for a task the trunk holds (a Merge T-ID commit or commits ending (T-ID) on the first-parent line since its base) the close selects tests from those commits' files plus uncommitted files plus changed files the task touched or claims; an unlanded task, lanes, train and ship callers and the pass cache are unchanged; any git failure keeps the old whole diff` → held: fixture scenario selects 1 module where it selected 5, red first; another task's merge that only mentions the id is not a landing; limits: a committed edit after landing to a file the task neither touched nor claims is not selected, a fast-forwarded lane commit lacking the id could be under-selected [tree 56c00cdaf29e] (2026-11-14T08:59:00Z)
- (audit edge) `read the report, core.landed_change and cli._own_change against the request: for a task the trunk holds (a Merge T-ID commit or commits ending (T-ID) on the first-parent line since its base) the close selects tests from those commits' files plus uncommitted files plus changed files the task touched or claims; an unlanded task, lanes, train and ship callers and the pass cache are unchanged; any git failure keeps the old whole diff` → held: fixture scenario selects 1 module where it selected 5, red first; another task's merge that only mentions the id is not a landing; limits: a committed edit after landing to a file the task neither touched nor claims is not selected, a fast-forwarded lane commit lacking the id could be under-selected [tree 56c00cdaf29e] (2026-11-14T08:59:00Z)
- (audit adversary) `read the report, core.landed_change and cli._own_change against the request: for a task the trunk holds (a Merge T-ID commit or commits ending (T-ID) on the first-parent line since its base) the close selects tests from those commits' files plus uncommitted files plus changed files the task touched or claims; an unlanded task, lanes, train and ship callers and the pass cache are unchanged; any git failure keeps the old whole diff` → held: fixture scenario selects 1 module where it selected 5, red first; another task's merge that only mentions the id is not a landing; limits: a committed edit after landing to a file the task neither touched nor claims is not selected, a fast-forwarded lane commit lacking the id could be under-selected [tree 56c00cdaf29e] (2026-11-14T08:59:01Z)
- (audit intent) `re-read after merging the trunk (T-4612, T-4616, T-4605): a landed task's close selects tests from its own landing commits plus uncommitted and touched or claimed files; unlanded tasks, lanes, train and ship callers and the pass cache unchanged; the merge with T-4605's _pm_green_here beside _cached_pass was clean` → held: fixture scenario 5 modules to 1, red first; any git failure keeps the old diff [tree 9cea926fea31] (2026-11-14T09:33:31Z)
- (audit edge) `re-read after merging the trunk (T-4612, T-4616, T-4605): a landed task's close selects tests from its own landing commits plus uncommitted and touched or claimed files; unlanded tasks, lanes, train and ship callers and the pass cache unchanged; the merge with T-4605's _pm_green_here beside _cached_pass was clean` → held: fixture scenario 5 modules to 1, red first; any git failure keeps the old diff [tree 9cea926fea31] (2026-11-14T09:33:32Z)
- (audit adversary) `re-read after merging the trunk (T-4612, T-4616, T-4605): a landed task's close selects tests from its own landing commits plus uncommitted and touched or claimed files; unlanded tasks, lanes, train and ship callers and the pass cache unchanged; the merge with T-4605's _pm_green_here beside _cached_pass was clean` → held: fixture scenario 5 modules to 1, red first; any git failure keeps the old diff [tree 9cea926fea31] (2026-11-14T09:33:33Z)
- (ac 1) `python3 plugin/tests/run.py test_close_own_change` → exit 0 · Ran 0 tests in 1.3s (0 jobs, 8 at a time; slowest: ; cpu 1.1 s); 8 more green in the cache / OK [ran] [tree d248fc7cd1df] [world c30dcdb9a4] (2026-11-14T10:02:54Z)
- (step 1) `python3 plugin/tests/run.py test_close_own_change -k a_landed_task_is_selected` → exit 0 · Ran 1 tests in 3.6s (1 jobs, 8 at a time; slowest: OwnChange 2s; cpu 1.4 s) / OK [ran] [tree d248fc7cd1df] [world c30dcdb9a4] (2026-11-14T10:02:54Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a50d4f991)` → as recorded before the merge, after lane tip a50d4f991 [tree d248fc7cd1df] (2026-11-14T10:02:54Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a50d4f991)` → as recorded before the merge, after lane tip a50d4f991 [tree d248fc7cd1df] (2026-11-14T10:02:54Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a50d4f991)` → as recorded before the merge, after lane tip a50d4f991 [tree d248fc7cd1df] (2026-11-14T10:02:54Z)
## Log
- 2026-11-14T08:44:46Z created
- 2026-11-14T08:45:25Z planned: it has criteria and steps
- 2026-11-14T08:45:35Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4625.builder.md
- 2026-11-14T08:45:55Z focused
- 2026-11-14T08:45:55Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-14T08:58:46Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-14T10:02:37Z merged worktree-agent-a3116b2132fa87d65 in merge train
- 2026-11-14T10:03:39Z done
- 2026-11-14T10:03:49Z committed 833350260 (1 file)
- 2026-11-14T10:03:53Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a3116b2132fa87d65
- 2026-11-14T10:06:53Z verified: the full suite is green on 24664f508, which contains bd1668b0b
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4596 [FIX M, done, 2 steps] FIX: 55 lanes hold tasks still 'active' though their work is on the trunk: a hand train… — lesson: A step that lands work must close its ta…
- T-4605 [FIX M, active, 1 steps] Find the test that builds a Project with an empty or relative state folder and leaked…
- T-4540 [FIX M, done, 2 steps] FIX: a train that passed its gate is thrown away whole when trunk moved meanwhile… — lesson: A lock that guards one writer is not a guard i…
- decision 2026-11-05: [costly] Parked T-3006 at a one-way, ambiguous step: failing tests with a fake model: the state message, the deliberate trigger, the check-before-ed…
- similar finished tasks took 2–2 steps
## Close fields
CHANGELOG: Closing a task the trunk already holds selects its linked tests from the commits that landed it (plus uncommitted and claimed files), not from every lane merged since its base (T-4625).
TITLE: A landed task's close selects tests from its own landing (T-4625)
LESSON: A diff from a task's recorded base to the tip also holds everything other lanes landed since, so once a task is on the trunk, judge it by its own landing commits.
NUMBERS: linked modules selected for a close in the fixture scenario: 5 → 1 (test_close_own_change, landed-task test)
DOCS: docs/map/ops-2.md (the landed task's own change note)
## Measurements
linked modules selected for a close in the fixture scenario: 5 → 1 (test_close_own_change, landed-task test)
## Lessons
- A diff from a task's recorded base to the tip also holds everything other lanes landed since, so once a task is on the trunk, judge it by its own landing commits.
## Plan gaps
- failed first: step 1 run the measured scenario on the start tree and record the module count: python3 plugin/tests/run.p…
## Files touched
- plugin/tests/test_close_own_change.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/cli.py
- docs/map/ops-2.md
