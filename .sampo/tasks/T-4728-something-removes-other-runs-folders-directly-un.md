---
id: T-4728
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-15T16:16:41Z
updated: 2026-11-16T08:37:56Z
builder_model: haiku
base: efe3bb20014b66be59187c612b4e8593d28095bc
base_tree: f92c82f9a3b46cc2254a47df4f20a7bfa3184e87
predict_minutes: 76
predict_attempts: 1
plan0_at: 2026-11-15T16:40:53Z
plan0_scope: []
builder_returned: 2026-11-15T17:24:21Z
lane_stop: merged 2026-11-15T18:08:31Z
lane_verified: 6f14e963717b5678a663b28b5479c884674f4694
verified: strong
unproven: [meaning]
---
# Something removes other runs' folders directly under /tmp while they are in use:…
## Raw request
> Something removes other runs' folders directly under /tmp while they are in use: 2026-11-15 between about 15:40 and 15:56 UTC a merge train's scratch worktree (/tmp/sampo-train-*) vanished before its base probe (the train was refused 'base probe inconclusive ... exit 127 ... No such file or directory', 20 minutes lost, and the refusal did not say the worktree was gone), and three builders' test runs lost /tmp/fm-test-repo-*, /tmp/fm-test-* and tmpXXXX folders mid-run (11 classes red, green on rerun). Two builders whose code removes things (T-4717, T-4720) read their tests and say every removal root was a test-owned folder. Not yet known: which process does it (another project's session cleaning /tmp is possible). A watcher is armed (~/.cache/claude-ops/scripts/watch_train_wt.sh) that records young processes when a train folder goes. Wanted: (a) find the remover; (b) the train checks its worktree exists before each probe and says 'the train's scratch worktree was removed by something else' and rebuilds it once instead of reading exit 127 as an inconclusive base; (c) tests' shared templates and scratch live under one per-run folder (run.py's own fmtest-<pid>- prefix or a per-run TMPDIR) so no run depends on a bare /tmp name; consider a private /tmp per builder test run (sandbox.py already has a tmpfs mode).
## Interpretation
2026-11-15, about 15:40 to 15:56 UTC: a merge train's scratch worktree (a mkdtemp folder with the prefix sampo-train- under the temp root, train.py near line 698) was gone before its base probe; the train was refused as 'base probe inconclusive ... ended 127 ... could not run bash: No such file or directory', which names neither the cause nor the folder's loss. In the same minutes three builders' test runs, each in its own lane, lost folders directly under the temp root that their own run had made (fm-test-repo-* template repos, fm-test-* folders, plain tmpXXXX folders): 11 classes red in one run, green on rerun. So some code removes temp-root folders that belong to another live run. Two builders whose changes delete things read their tests and found every removal root test-owned. Suspects to check by reading, in this order: helpers in plugin/tests (helpers.py and run.py) that make shared template folders under the temp root and remove them at exit or when 'stale' (a run that ends removes a template another run still uses); tests that call real cleanup code (git worktree remove or prune, lanes.remove, stale, tidy --apply, train's finally blocks) with a root that can resolve outside the test's own folder when an env var is unset or a helper is mocked; any atexit or tearDownModule that removes by prefix. Wanted: the remover found and fixed with a test that fails before; the train checks that its worktree exists before each probe and gate run, and when it is gone says 'the train's scratch worktree was removed by something else' and rebuilds it once (re-merging what it had) instead of calling the base inconclusive; and no test folder shared between runs lives at a bare temp-root name that another run's cleanup can match. Reading two (ruled out): another project's session cleaned the temp root; possible, but the losses were all Sampo-made names during Sampo test runs, so Sampo's own code is checked first; if the reading finds no Sampo remover, say so and keep the worktree check and the per-run folders. Reading three (ruled out): only the train's message; the tests would still lose folders.
## Assumptions (confidence)
## Acceptance criteria
- [x] the code that removed another run's temp-root folder is named and fixed, pinned by a test with two runs sharing the temp root; or the report lists every remover read and why none can — verify with `python3 plugin/tests/run.py test_tmp_shared_runs`
- [x] a train whose scratch worktree is gone before a probe says so, rebuilds it once and goes on; a second loss stops it with that message — verify with `python3 plugin/tests/run.py test_train_worktree_gone`
- [x] the code that removed another run's temp-root folder is named and fixed, pinned by a test with two runs sharing the temp root; or the report lists every remover read and why none can — verify with `python3 plugin/tests/run.py test_tmp_shared_runs`
- [x] a train whose scratch worktree is gone before a probe says so, rebuilds it once and goes on; a second loss stops it with that message — verify with `python3 plugin/tests/run.py test_train_worktree_gone`
## Non-goals
No private mount namespace for test runs in this task (capture it if the reading shows it is the only real fix); no change to what tests assert; nothing outside the temp root or the test folders is removed by new code.
## Approach (options → choice → why)
Option A: use what exists: run.py's per-run fmtest- folder and its clear_folder, helpers.py's template-repo maker, train.py's worktree build and its probe; read first, then fix. List every place under plugin/tests and plugin/lib/sampo that removes a folder (rmtree, rmdir, worktree remove, prune) and for each say what its root can be; name the one or ones that can hit another run's folder, with the input that does it. Failing tests first: for the remover found, two runs sharing the temp root where one ends or sweeps while the other's folder is in use (red today); for the train, a worktree removed between the build and the probe gives the clear message and one rebuild, and a second loss stops the train with that message (red today: 'inconclusive'). Likely outcome: one helper fixed to keep its templates under the run's own fmtest-<pid>- folder or to hold a lock while in use, 40 lines in train.py, two test modules. fails if: no Sampo remover exists (then report the list of removers read and why each is safe, and ship the train's check and the per-run folders). Option B: only the train's check and rebuild. Likely outcome: trains survive. fails if: tests keep failing at random under parallel runs. Option C: do less: a doctor note. fails if: nothing changes. Choice A (80%).
## Risks and rollback
Risk: a rebuilt worktree hides a repeated external removal (one rebuild only, logged as an event with the folder name). Rollback: revert the commits.
## Execution prompt
## Steps
1. [x] read every remover and name the cause; failing tests; the fixes; modules green; map note
2. [x] read every remover and name the cause; failing tests; the fixes; modules green; map note
## Resume here
<!-- auto -->
- 2026-11-15T17:16:37Z steps 2/2 done
- git: worktree-agent-af4eb0c773628e300; 4 uncommitted: plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/tests/test_lanes.py, plugin/tests/test_train_worktree_gone.py
- touched since last checkpoint: plugin/lib/sampo/train.py, plugin/tests/test_lanes.py, plugin/tests/test_train_worktree_gone.py, plugin/lib/sampo/lanes.py
## Docs impact
none: behaviour covered by tests and docstrings
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_tmp_shared_runs` → exit 0 · Ran 0 tests in 1.7s (0 jobs, 8 at a time; slowest: ; cpu 1.3 s); 6 more green in the cache / OK [ran] [tree c862fec0a044] [world c30dcdb9a4] (2026-11-15T16:50:24Z)
- (step 2) `python3 plugin/tests/run.py test_train_worktree_gone` → exit 0 · Ran 0 tests in 1.8s (0 jobs, 8 at a time; slowest: ; cpu 1.4 s); 3 more green in the cache / OK [ran] [tree 4bc1b9029ede] [world c30dcdb9a4] (2026-11-15T16:52:03Z)
- (step 2) `python3 plugin/tests/run.py test_train_worktree_gone test_lane_train` → exit 0 · Ran 4 tests in 5.0s (1 jobs, 8 at a time; slowest: RedNames 0s; cpu 4.7 s); 46 more green in the cache / OK [ran] [tree 9ef73bd5895b] [world c30dcdb9a4] (2026-11-15T16:57:56Z)
- (step 3) `python3 plugin/tests/run.py test_train_worktree_gone test_tmp_shared_runs` → exit 0 · Ran 0 tests in 1.8s (0 jobs, 8 at a time; slowest: ; cpu 1.6 s); 31 more green in the cache / OK [ran] [tree c4b86d9bce76] [world c30dcdb9a4] (2026-11-15T17:24:05Z)
- (audit intent) `one reviewer pass on the diff, then the builder's round on its six findings` → the ask was the remover found, or every remover listed, plus a train that survives the loss: no Sampo remover of the train's tree was found (list in the report); the train's own tree, the base probe, the lane probe, the batch tree and the verify trees now read a vanished tree as a loss, rebuild once and say so; no lane blamed, base not called red, no merge reverted [tree f92c82f9a3b4] (2026-11-15T17:36:20Z)
- (audit adversary) `reviewer pressed on the rebuild and the sweeper` → the rebuild is at the commit the train had reached, one per train, a second loss stops with nothing landed; the sweeper removes a dead-pid folder only when its lock is free, skips symlinks, stays under its root; worktree prune dropped [tree f92c82f9a3b4] (2026-11-15T17:36:21Z)
- (audit edge) `reviewer findings on windows and coverage` → a window remains between mkdtemp and the lock; a second batch-tree loss checks each lane alone instead of stopping; the live incident is not reproduced and its cause is unknown; the watcher saw only tests' own train folders go [tree f92c82f9a3b4] (2026-11-15T17:36:21Z)
- `python3 plugin/tests/run.py test_train_worktree_gone test_tmp_shared_runs` → ✗ exit 1 · Ran 31 tests in 8.1s (23 jobs, 8 at a time; slowest: WorktreeGone 2s, SideTrees.test_a_lane_needing_a_left_out_lane_is_caught_by_the_confirm 2s, SideT … e.WorktreeGone, test_train_worktree_gone.SideTrees.test_a_probe_tree_lost_once_is_rebuilt_and_the_lane_is_not_blamed, test_train_worktree_gone.SideTrees.test_a_base_probe_tree_lost_once_is_rebuilt_and_the_base_is_not_called_red, test_train_worktree_gone.SideTrees.test_a_probe_tree_lost_twice_stops_the_train_and_leaves_the_lane_in, test_train_worktree_gone.SideTrees.test_a_base_probe_tree_lost_twice_stops_the_train_calling_nothing_red, +1 more) (start tree + this task's tests) [ran] [tree d2ebd1790acd] [world c30dcdb9a4] (2026-11-15T18:50:20Z)
- `python3 plugin/tests/run.py test_train_worktree_gone test_tmp_shared_runs` → exit 0 · Ran 31 tests in 6.0s (23 jobs, 8 at a time; slowest: WorktreeGone 2s, SideTrees.test_a_lane_needing_a_left_out_lane_is_caught_by_the_confirm 2s, SideTrees.test_a_gate_that_passed_before_the_red_one_reruns_in_the_confirm 2s; cpu 25.4 s) / OK [ran] [tree d2ebd1790acd] [world c30dcdb9a4] (2026-11-15T18:50:20Z)
- (ac 1) `python3 plugin/tests/run.py test_tmp_shared_runs` → exit 0 · Ran 7 tests in 1.1s (1 jobs, 8 at a time; slowest: SharedTempRoot 0s; cpu 0.9 s) / OK [ran] [tree d2ebd1790acd] [world c30dcdb9a4] (2026-11-15T18:50:29Z)
- (ac 2) `python3 plugin/tests/run.py test_train_worktree_gone` → exit 0 · Ran 0 tests in 1.9s (0 jobs, 8 at a time; slowest: ; cpu 1.7 s); 24 more green in the cache / OK [ran] [tree d2ebd1790acd] [world c30dcdb9a4] (2026-11-15T18:50:29Z)
- (ac 3) `python3 plugin/tests/run.py test_tmp_shared_runs` → exit 0 · Ran 7 tests in 1.1s (1 jobs, 8 at a time; slowest: SharedTempRoot 0s; cpu 0.9 s) / OK [ran] [tree d2ebd1790acd] [world c30dcdb9a4] (2026-11-15T18:50:29Z)
- (ac 4) `python3 plugin/tests/run.py test_train_worktree_gone` → exit 0 · Ran 0 tests in 1.9s (0 jobs, 8 at a time; slowest: ; cpu 1.7 s); 24 more green in the cache / OK [ran] [tree d2ebd1790acd] [world c30dcdb9a4] (2026-11-15T18:50:29Z)
- (audit intent) `self: one reviewer pass (approve with nits; its should-fix was the incident's own path, the base probe), then the builder's round; the train's gate passed with it merged` → the remover was to be found or every remover listed: none in Sampo can remove a train's tree (list in the builder's report); the train's tree, the base probe, the lane probe, the batch tree and the verify trees now read a vanished tree as a loss, rebuild once and say so [tree d2ebd1790acd] (2026-11-15T18:50:29Z)
- (audit edge) `self: one reviewer pass (approve with nits; its should-fix was the incident's own path, the base probe), then the builder's round; the train's gate passed with it merged` → a window remains between mkdtemp and the lock; a second batch-tree loss checks each lane alone; the live loss is not reproduced [tree d2ebd1790acd] (2026-11-15T18:50:29Z)
- (audit adversary) `self: one reviewer pass (approve with nits; its should-fix was the incident's own path, the base probe), then the builder's round; the train's gate passed with it merged` → a rebuild is at the commit the train had reached, one per train; the sweeper removes a dead-pid folder only when its lock is free and stays under its root [tree d2ebd1790acd] (2026-11-15T18:50:29Z)
## Log
- 2026-11-15T16:16:41Z created
- 2026-11-15T16:39:01Z planned: it has criteria and steps
- 2026-11-15T16:40:29Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4728.builder.md
- 2026-11-15T16:40:53Z focused
- 2026-11-15T16:40:53Z predicted from its closes: 76 min, 1 attempt(s)
- 2026-11-15T16:58:09Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-15T17:24:21Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-15T18:08:31Z merged worktree-agent-af4eb0c773628e300 in merge train
- 2026-11-15T18:10:44Z land: close refused: T-4728 not finished, nothing ran:; no red→green proof: sampo task prove T-4728 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4728 --run "<test cmd>", both times), or say why there is none (sampo task set T-4728 --section "Regression test" --text "none: <why>"); its lane is kept @ d26ce312c513 39bc491ea 01db2c8e4fd9
- 2026-11-15T18:35:18Z verified: the full suite is green on 178fdfa34, which contains 6f14e9637
- 2026-11-15T18:50:36Z done
- 2026-11-16T08:37:56Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-af4eb0c773628e300
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research T-4720-review: Verdict:** changes needed. One cheap fix (finding 1) should land before merge. The rest do not block.
- T-4720 [FIX M, active, 1 steps] Leftover processes of a test's temp folder outlive the test: on 2026-11-15, 325…
- T-4268 [PERFORMANCE M, done, 5 steps] Tests cost part B (T-4266): a red run leaves a record; the per-class times are shared by every worktree — lesson: A record shared a…
- decision 2026-11-13: [confidence: 90%] Snapshot before a one-way step: failing tests in plugin/tests/test_disk_pressure.py (doctor thresholds with a patched disk reading…
- the similar finished task took 5 steps
## Close fields
CHANGELOG: Test runs sharing /tmp now hold a lock their sweeper honours, and a merge train whose scratch worktree vanishes rebuilds it once and names the cause (T-4728).
TITLE: Lock-guarded shared test folders; train rebuilds a lost scratch worktree once (T-4728)
LESSON: A new helper name inside a long function can silently shadow or be shadowed by a local; grep the function for the name before adding a closure.
NUMBERS: none: robustness fix; the loss was not reproduced
DOCS: none: no behaviour documented outside the code and tests
WHY-NOT-CAUGHT: none: the cause is unknown; sweep's pid-only liveness had no test across pid namespaces.
## Measurements
none: robustness fix; the cause is unknown and tracked as T-4735
## Why not caught
none: the cause is unknown; sweep's pid-only liveness had no test across pid namespaces.
## Lessons
- a run in a vanished folder ends 127 and reads as red: check the folder before and after the run, and judge liveness by a lock, not a pid
## Files touched
- plugin/tests/test_tmp_shared_runs.py
- plugin/tests/run.py
- plugin/tests/helpers.py
- plugin/tests/forkcli.py
- plugin/tests/test_train_worktree_gone.py
- plugin/lib/sampo/train.py
- plugin/lib/sampo/lanes.py
- plugin/tests/test_lanes.py
