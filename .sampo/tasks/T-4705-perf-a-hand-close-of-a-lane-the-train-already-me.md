---
id: T-4705
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-15T10:31:27Z
updated: 2026-11-16T08:37:54Z
builder_model: haiku
base: 814c0ba3e83ece3ffe6dd9ecc5e326e09061b903
base_tree: fad6560d69490a527b4ba6fc5d4a84f93b3a4c6d
predict_minutes: 34
predict_attempts: 1
plan0_at: 2026-11-15T10:41:39Z
plan0_scope: []
builder_returned: 2026-11-15T14:34:51Z
lane_stop: merged 2026-11-15T16:57:54Z
lane_verified: 00994244e90c95f3888427a33ffe56e619509187
verified: strong
unproven: [docs, perf-typed]
---
# PERF: a hand close of a lane the train already merged and gated re-runs its affected tests (T-4684: 1630 s of a 1685 s close), while the train's own closes of the same batch read them as covered (13 s)
## Raw request
> PERF: a hand close of a lane the train already merged and gated re-runs its affected tests (T-4684: 1630 s of a 1685 s close), while the train's own closes of the same batch read them as covered (13 s)
## Interpretation
Measured 2026-11-15: train 1115a merged and gated T-4684 and left it 'for a hand close' only because one audit lens was missing. The later sampo task finish T-4684 spent 1630 of 1685 s in 'affected (ran)': 559 modules the train's gate had already run on a tree containing that merge. In train 1115b the train's own closes of T-4664 and T-4673 show 'affected 13.0 s (covered)'. So the cover exists (find where a close decides 'covered': grep plugin/lib/sampo for the word in the Close steps line, and how the train passes its gate pass to its own closes) but a hand close minutes later does not get it. Reading 1 (chosen): the train records, for each lane it merged and gated, that the gate passed and on which tree; a later finish of that task reads the record as its affected run when the files that task changed are byte-identical between that tree and now (other commits on the trunk since then do not void it: the trunk's own gate covers those). Reading 2 (ruled out): the hand close skips affected tests for any merged lane; a lane merged by hand with no gate would close untested. Reading 3 (ruled out): make the train close a lane even with a lens missing; the lens rule is the user's quality bar.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo task finish on a task whose lane a train merged, with the train's gate passed on a tree that contains that merge and no later change to the task's files, reads the affected run as covered and runs nothing; a later change to one of its files still runs them — verify with `python3 plugin/tests/run.py test_hand_close_covered`
## Non-goals
No test is skipped that no gate ran; the lens and proof rules of a close are unchanged; no change to what the train's gate runs; the rules file is not touched.
## Approach (options → choice → why)
1) use what exists: the cover the train's own closes already use, the run cache's tree keys, and the train's kept state. First reproduce in a temp repo with the train test harness (plugin/tests/test_lane_train.py TrainCase): a lane with a missing lens is merged and gated by a train, left for a hand close; count the gate runs a later sampo task finish makes (red today: it runs them again). Then the record and the read. Tests: covered when the task's files are unchanged since the gated tree, even with an unrelated later commit; not covered when one of its files changed after; not covered for a lane merged outside a train; not covered when the train's gate was red or reused nothing; the Close steps line says 'covered' and by which train. Likely outcome: a hand close after a train drops from about 28 minutes to under a minute on this machine (measure one real hand close if a lane is waiting, else say it is unmeasured). fails if: the cover is keyed on the whole tree (then key it on the task's own files plus the gate's pass, and say why that is sound: the gate ran every module affected by those files on a tree that had them). 2) the train waits and asks for the missing lens. fails if: unattended trains stall. 3) do less: print the expected minutes before the re-run. fails if: the time is still spent. Choice 1 (80%).
## Risks and rollback
Risk: a close reads a cover it should not (a file changed after the gate): pinned by the changed-file test. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] reproduce in a temp repo; failing tests; the cover; modules green; map note
## Resume here
<!-- auto -->
- 2026-11-15T10:45:52Z step 1/1: reproduce in a temp repo; failing tests; the cover; modules green; map note
- git: worktree-agent-ab175f86d1d9e2fdd; 3 uncommitted: plugin/lib/sampo/cli.py, plugin/tests/test_lane_train.py, plugin/tests/test_hand_close_covered.py
- touched since last checkpoint: plugin/tests/test_lane_train.py, plugin/tests/test_hand_close_covered.py, plugin/lib/sampo/cli.py
## Docs impact
none: no documented behaviour changed
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_hand_close_covered` → ✗ exit 1 · Ran 12 tests in 22.4s (6 jobs, 8 at a time; slowest: HandClose.test_a_later_change_to_a_file_the_task_changed_runs_the_tests_again 4s, HandClose.test_ … s_the_train_pass_as_covered 4s, HandClose.test_a_later_change_to_the_tasks_own_test_runs_the_tests_again 3s; cpu 11.8 s; waited 7 s of 22 s wall for a slot (31%), 19 s summed over jobs) / FAILED (3 classes: test_hand_close_covered.HandClose.test_a_hand_close_after_unrelated_later_commits_reads_the_train_pass_as_covered, test_hand_close_covered.HandClose.test_a_lane_a_later_hand_merge_changed_again_is_not_covered, test_hand_close_covered.Cover) [ran] [tree 9f0dc7dfbd25] [world c30dcdb9a4] (2026-11-15T10:45:33Z)
- (ac 1) `python3 plugin/tests/run.py test_hand_close_covered` → exit 0 · Ran 12 tests in 18.5s (6 jobs, 8 at a time; slowest: HandClose.test_a_later_change_to_the_tasks_own_test_runs_the_tests_again 4s, HandClose.test_a_lane_a_later_hand_merge_changed_again_is_not_covered 4s, HandClose.test_a_later_change_to_a_file_the_task_changed_runs_the_tests_again 3s; cpu 14.5 s; waited 7 s of 18 s wall for a slot (38%), 20 s summed over jobs) / OK [ran] [tree dcfd6390eccf] [world c30dcdb9a4] (2026-11-15T10:47:21Z)
- (step 1) `python3 plugin/tests/run.py test_hand_close_covered` → exit 0 · Ran 12 tests in 18.5s (6 jobs, 8 at a time; slowest: HandClose.test_a_later_change_to_the_tasks_own_test_runs_the_tests_again 4s, HandClose.test_a_lane_a_later_hand_merge_changed_again_is_not_covered 4s, HandClose.test_a_later_change_to_a_file_the_task_changed_runs_the_tests_again 3s; cpu 14.5 s; waited 7 s of 18 s wall for a slot (38%), 20 s summed over jobs) / OK [ran] [tree dcfd6390eccf] [world c30dcdb9a4] (2026-11-15T10:47:21Z)
- (step 1) `python3 plugin/tests/run.py test_hand_close_covered` → exit 0 · Ran 0 tests in 4.8s (0 jobs, 8 at a time; slowest: ; cpu 2.6 s); 12 more green in the cache / OK [ran] [tree dcfd6390eccf] [world c30dcdb9a4] (2026-11-15T10:49:50Z)
- (audit self) `read _train_kept in the lane's cli.py` → a train's gate row on another code tree counts only when the task's newest lane merge names that train and none of the task's changed files or linked tests differ between the train's tree and now; a git failure, an empty file set or a merge outside the train is no cover; builder's 12 new tests and 101 neighbouring tests exit 0 by its report [tree 3538d0738bd7] (2026-11-15T10:58:46Z)
- (audit intent) `the request against the diff` → T-4684's hand close re-ran 559 modules for 27 minutes because two unrelated commits had landed; the cover now survives commits that do not touch the task's own files [tree 3538d0738bd7] (2026-11-15T10:58:46Z)
- (audit adversary) `soundness of the key` → a later commit that changes other code is covered by that commit's own gate, which runs the modules its change reaches; the 12 hour age limit, the red check and the gate list still apply; a real 27-minute close is not yet re-measured [tree 3538d0738bd7] (2026-11-15T10:58:46Z)
- (audit edge) `builder's tests` → a change to one of the task's files or linked tests after the train runs the tests again; a pruned tree gives no cover [tree 3538d0738bd7] (2026-11-15T10:58:46Z)
- (ac 1) `python3 plugin/tests/run.py test_hand_close_covered 2>&1 | grep -v ResourceWarning | head -40` → ✗ exit 1 · Ran 8 tests in 10.1s (1 jobs, 8 at a time; slowest: Cover 2s; cpu 3.8 s); 5 more green in the cache / FAILED (1 classes: test_hand_close_covered.Cover) [ran] [tree b5d09b7f51f4] [world c30dcdb9a4] (2026-11-15T14:34:14Z)
- (audit edge) `read the fix commit: the task's files and linked tests are compared by blob id between the train's code tree and now` → a deleted file or an unreadable tree voids the cover; over 500 files no cover; test_close_one_view green [tree fad6560d6949] (2026-11-15T15:35:58Z)
- `python3 plugin/tests/run.py test_close_one_view` → exit 0 · Ran 31 tests in 7.1s (8 jobs, 8 at a time; slowest: TheView 2s, Scaffolding 1s, Deleted 1s; cpu 14.3 s) / OK (start tree + this task's tests) [ran] [tree f92c82f9a3b4] [world c30dcdb9a4] (2026-11-15T17:25:53Z)
- `python3 plugin/tests/run.py test_close_one_view` → exit 0 · Ran 7 tests in 3.8s (2 jobs, 8 at a time; slowest: Deleted 1s, SelfDocs 1s; cpu 4.4 s); 24 more green in the cache / OK [ran] [tree f92c82f9a3b4] [world c30dcdb9a4] (2026-11-15T17:25:53Z)
- (ac 1) `python3 plugin/tests/run.py test_hand_close_covered` → exit 0 · Ran 0 tests in 1.9s (0 jobs, 8 at a time; slowest: ; cpu 1.7 s); 14 more green in the cache / OK [ran] [tree f92c82f9a3b4] [world c30dcdb9a4] (2026-11-15T17:31:20Z)
- (audit intent) `self: read the diff: cli._train_kept compares the task's files by blob id between the train's gated tree and now with git ls-tree, no diff; test_close_one_view's guard passes; the train's gate passed with it merged` → a hand close of a lane the train already merged and gated should stop re-running its affected tests; it reads them as covered when the task's files are unchanged since the train's tree [tree f92c82f9a3b4] (2026-11-15T17:31:20Z)
- (audit edge) `self: read the diff: cli._train_kept compares the task's files by blob id between the train's gated tree and now with git ls-tree, no diff; test_close_one_view's guard passes; the train's gate passed with it merged` → any changed, added or removed blob among the task's files since the train's tree gives no cover and the tests run; a missing train record gives no cover [tree f92c82f9a3b4] (2026-11-15T17:31:20Z)
- (audit adversary) `self: read the diff: cli._train_kept compares the task's files by blob id between the train's gated tree and now with git ls-tree, no diff; test_close_one_view's guard passes; the train's gate passed with it merged` → cover is decided from blob ids in git, not from the brief's text [tree f92c82f9a3b4] (2026-11-15T17:31:20Z)
## Log
- 2026-11-15T10:31:27Z created
- 2026-11-15T10:41:11Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4705.builder.md
- 2026-11-15T10:41:39Z focused
- 2026-11-15T10:41:39Z predicted from its closes: 34 min, 1 attempt(s)
- 2026-11-15T13:36:36Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 419 affected test module(s), failing test_close_one_view.Guard; blamed: bisection, 3 probe(s) of only test_close_one_view.Guard
                                  ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: {'_train_kept': ["_git(… 'diff' …)"]} != {}
    - {'_train_kept': ["_git(… 'diff' …)"]}
    + {} : a close-time reader diffs the task's base itself: go through cli._own_view (the landed task's own change), or name the function in ALLOWED with its reason
    
    ----------------------------------------------------------------------
    Ran 6 tests in 1.535s
    
    FAILED (failures=2)
    
      failed class: test_close_one_view.Guard
    
    Ran 9258 tests in 1962.7s (4904 jobs, 8 at a time; slowest: Compare 115s, Rendered 113s, KeptArmPairs 86s; cpu 5933.1 s; waited 1924 s of 1963 s wall for a slot (98%), 4272 s summed over jobs); 104 more green in the cache
    
    FAILED (1 classes: test_close_one_view.Guard)
- 2026-11-15T16:57:54Z merged worktree-agent-ab175f86d1d9e2fdd in merge train
- 2026-11-15T17:07:43Z verified: the full suite is green on 03ecf016b, which contains 00994244e
- 2026-11-15T17:35:54Z done
- 2026-11-16T08:37:54Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ab175f86d1d9e2fdd
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4684 [PERFORMANCE M, done, 1 steps] PERF: closing a change to ONE test file ran the linked tests of dozens of modules and… — lesson: a test file is its own affected se…
- T-4600 [PERFORMANCE M, done, 1 steps] PERF: each close a land or a multi-id lane merge makes takes about 10 minutes although a… — lesson: A reuse key built from the whol…
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- decision 2026-11-13: Accepted the plugin supply-chain baseline after review: security-guidance 2.0.19 to 2.0.20 from the official marketplace (auto-updated 2026-11-12). …
## Measurements
none: the 1630 s figure is T-4684's; this close's own step line is the first live read
## Lessons
- a check the train already ran on the same blobs is evidence; compare blobs, never rerun
## Files touched
- plugin/tests/test_lane_train.py
- plugin/tests/test_hand_close_covered.py
- plugin/lib/sampo/cli.py
- docs/map/ops-2.md
- ANDON.md
