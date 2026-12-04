---
id: T-10409
type: FIX
tier: M
status: active
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-12-03T15:17:34Z
updated: 2026-12-04T00:31:47Z
asked: derived
builder_model: sonnet
lane_branch: worktree-wf_afbce2dc-c93-11
base: edfdf46c8314fb0fd09d10b4fb57d0263822e213
base_tree: e7c9c1531afd618580bcf1a82cb45749b7ac1752
predict_minutes: 57
predict_attempts: 1
plan0_at: 2026-12-03T15:20:16Z
plan0_scope: []
reviewed_tip: 7c2c57a79557405b83e51e05f525e7630c8c3e03
ptier: normal
ptier_why: claimed M; 254 changed lines
accepted_tip: 7c2c57a79557405b83e51e05f525e7630c8c3e03
accepted_at: 1796315912.3
builder: 2026-12-03T16:24:16Z
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
lane: ~/.claude/foreman/.claude/worktrees/wf_afbce2dc-c93-11
lane_started: 2026-12-03T16:24:47Z
lane_stop: merged 2026-12-04T00:31:33Z
---
# Shape-cull and gate blame consult known trunk-red classes, the base cache and just-merged lanes' new tests before parking a lane
## Raw request
> Shape-cull and gate blame consult known trunk-red classes, the base cache and just-merged lanes' new tests before parking a lane
## Interpretation
Reading 1 (chosen): the shape-cull and gate blame park lanes for classes that are already red on trunk or were turned red by a lane merged earlier in the same train (mined: 365 lane_train_red events across 263 lanes, 43% of train time on retrain rounds; a merged lane's own new test parked 8 unrelated lanes for 22.5 h). Before parking a lane, consult the known trunk-red set, the base cache and the new tests of just-merged lanes, and read one flake source. Reading 2 (ruled out): disable shape-cull; it is what keeps real reds off trunk.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A lane is never parked for a class already red on trunk, nor for a just-merged lane's new test — verify with `python3 plugin/tests/run.py test_train -k ShapeCullKnownRed`
## Non-goals
## Approach (options → choice → why)
Option 1: one blame filter in train.py used by shape-cull and gate blame that subtracts known-red classes and just-merged lanes' new tests. likely outcome: innocent lanes stop parking. Option 2: use-what-exists: core's known trunk-red set (trunk_red tasks) and the base shape cache already exist; read them in the cull. likely outcome: a small change. Option 3: do-less: only the known trunk-red set. fails if: a just-merged lane's new red test still parks later lanes. Option 4: retrain instead of park. fails if: it loops on a real red. Choice 2 plus the just-merged filter (75%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] Test-first in test_train (class ShapeCullKnownRed): a class in the known trunk-red set or red in the base cache is not blamed on the batch; a new test added by a lane merged earlier in the same train is not blamed on later lanes; one flake source is read
2. [x] Change the shape-cull and gate-blame paths in train.py to read the known trunk-red set and base cache
3. [x] Run test_train -k ShapeCullKnownRed and test_train -k Shape
## Resume here
<!-- auto -->
- 2026-12-03T15:29:25Z step 3/3: Run test_train -k ShapeCullKnownRed and test_train -k Shape
- git: worktree-wf_3b344b6a-e89-6; 2 uncommitted: plugin/lib/sampo/train.py, plugin/tests/test_train.py
- touched since last checkpoint: plugin/tests/test_train.py, plugin/lib/sampo/train.py
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_train -k ShapeCullKnownRed` → ✗ exit 1 · run.py: no test matches test_train with -k ShapeCullKnownRed [ran] [world c30dcdb9a4] (2026-12-03T15:19:51Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_train -k ShapeCullKnownRed 2>&1 | tail -25` → ✗ exit 1 · Ran 10 tests in 6.4s (1 jobs, 16 at a time; slowest: ShapeCullKnownRed 0s; cpu 5.8 s) / FAILED (1 classes: test_train.ShapeCullKnownRed) [ran] [tree f124244e4fea] [world c30dcdb9a4] (2026-12-03T15:26:10Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_train -k ShapeCullKnownRed 2>&1 | tail -30` → exit 0 · Ran 10 tests in 2.0s (1 jobs, 16 at a time; slowest: ShapeCullKnownRed 0s; cpu 1.6 s) / OK [ran] [tree 6b8e850ae7fd] [world c30dcdb9a4] (2026-12-03T15:27:20Z)
- (step 2) `nice -n 15 python3 plugin/tests/run.py test_train -k ShapeCullKnownRed 2>&1 | tail -30` → exit 0 · Ran 10 tests in 2.0s (1 jobs, 16 at a time; slowest: ShapeCullKnownRed 0s; cpu 1.6 s) / OK [ran] [tree 6b8e850ae7fd] [world c30dcdb9a4] (2026-12-03T15:27:20Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_train -k ShapeCullKnownRed` → exit 0 · Ran 11 tests in 1.7s (1 jobs, 16 at a time; slowest: ShapeCullKnownRed 0s; cpu 1.4 s) / OK [ran] [tree 206e70479dbd] [world c30dcdb9a4] (2026-12-03T15:31:03Z)
- (step 3) `nice -n 15 python3 plugin/tests/run.py test_train -k ShapeCullKnownRed` → exit 0 · Ran 11 tests in 1.7s (1 jobs, 16 at a time; slowest: ShapeCullKnownRed 0s; cpu 1.4 s) / OK [ran] [tree 206e70479dbd] [world c30dcdb9a4] (2026-12-03T15:31:03Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_3b344b6a-e89-6 && nice -n 15 python3 plugin/tests/run.py test_train -k ShapeCullKnownRed 2>&1 | tail -8` → exit 0 · Ran 11 tests in 1.6s (1 jobs, 16 at a time; slowest: ShapeCullKnownRed 0s; cpu 1.4 s) / OK [ran] [tree 206e70479dbd] [world c30dcdb9a4] (2026-12-03T15:32:27Z)
- (step 1) `cd ~/.claude/foreman/.claude/worktrees/wf_3b344b6a-e89-6 && nice -n 15 python3 plugin/tests/run.py test_train -k ShapeCullKnownRed 2>&1 | tail -8` → exit 0 · Ran 11 tests in 1.6s (1 jobs, 16 at a time; slowest: ShapeCullKnownRed 0s; cpu 1.4 s) / OK [ran] [tree 206e70479dbd] [world c30dcdb9a4] (2026-12-03T15:32:27Z)
- `nice -n 15 python3 plugin/tests/run.py test_train -k ShapeCullKnownRed` → ✗ exit 1 · Ran 11 tests in 7.1s (1 jobs, 16 at a time; slowest: ShapeCullKnownRed 0s; cpu 6.6 s) / FAILED (1 classes: test_train.ShapeCullKnownRed) (start tree + this task's tests) [ran] [tree 206e70479dbd] [world c30dcdb9a4] (2026-12-03T15:32:50Z)
- `nice -n 15 python3 plugin/tests/run.py test_train -k ShapeCullKnownRed` → exit 0 · Ran 11 tests in 1.6s (1 jobs, 16 at a time; slowest: ShapeCullKnownRed 0s; cpu 1.4 s) / OK [ran] [tree 206e70479dbd] [world c30dcdb9a4] (2026-12-03T15:32:50Z)
- (audit intent) `builder self-review at tip fc2f2e1ba1; lead check: trunk merged (already up to date), criteria re-run in the lane` → nice -n 15 python3 plugin/tests/run.py test_train -k ShapeCullKnownRed: 11 tests OK; task prove: red on start tree, green now; diff matches the criterion [tree 206e70479dbd] (2026-12-03T15:32:56Z)
- (audit adversary) `builder self-review at tip fc2f2e1ba1; lead check: diff read, train.py only, no guard/ward/consent code touched` → read train.py diff: git log read-only on base, unreadable sources fail closed (empty set, exception logged, lane judged as before); no secret or injection surface; no secfindings section for T-10409 [tree 206e70479dbd] (2026-12-03T15:32:57Z)
- (audit edge) `builder self-review at tip fc2f2e1ba1; lead check: trunk merged, criteria re-run in the lane` → ShapeCullKnownRed 11 OK; edge: unreadable base gives no known set, known-source exception falls back to prior blame, all-red-known gate raises without dropping lanes [tree 206e70479dbd] (2026-12-03T15:32:57Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k ShapeCullKnownRed` → ✗ exit 1 · run.py: no test matches test_train with -k ShapeCullKnownRed [ran] [world c30dcdb9a4] (2026-12-03T16:15:13Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k ShapeCullKnownRed` → ✗ exit 1 · run.py: no test matches test_train with -k ShapeCullKnownRed [ran] [world c30dcdb9a4] (2026-12-03T16:24:07Z)
- (audit intent) `builder self-review at tip 7c2c57a795; lead check: trunk merged (already up to date), criteria re-run in the lane` → test_train -k ShapeCullKnownRed OK (11 tests); criterion met: known trunk-red and just-merged tests not blamed [tree de171c1a0992] (2026-12-03T16:38:26Z)
- (audit adversary) `builder self-review at tip 7c2c57a795; lead check: trunk merged, criteria re-run in the lane` → diff touches train.py, lanes.py and tests only; no guard/exec/secret code, no new subprocess or eval; secfindings has no T-10409 section [tree de171c1a0992] (2026-12-03T16:38:26Z)
- (audit edge) `builder self-review at tip 7c2c57a795; lead check: trunk merged, criteria re-run in the lane` → test_train ShapeCullKnownRed 11 OK; ExcuseSitesKnownRed 5 OK; test_lane_train Train. 110 OK [tree de171c1a0992] (2026-12-03T16:38:27Z)
## Log
- 2026-12-03T15:17:34Z created
- 2026-12-03T15:17:54Z set priority=urgent
- 2026-12-03T15:20:00Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10409.builder.md
- 2026-12-03T15:20:16Z focused
- 2026-12-03T15:20:16Z predicted from its closes: 57 min, 1 attempt(s)
- 2026-12-03T15:20:28Z focused
- 2026-12-03T16:13:04Z left out of a merge train: its merge turns the repo-shape classes red (test_lane_train.Train, test_train.ExcuseSitesKnownRed)
- 2026-12-03T16:14:57Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_3b344b6a-e89-6 (branch worktree-wf_3b344b6a-e89-6 kept: not merged)
- 2026-12-03T16:15:22Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10409.builder.md
- 2026-12-03T16:15:38Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_afbce2dc-c93-5: its start point is now this checkout's (was edfdf46c8); work done in the other is not in this diff
- 2026-12-03T16:15:38Z focused
- 2026-12-03T16:15:49Z focused
- 2026-12-03T16:23:55Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_afbce2dc-c93-5 (branch worktree-wf_afbce2dc-c93-5 kept: not merged)
- 2026-12-03T16:24:16Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10409.builder.md
- 2026-12-03T16:24:31Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_afbce2dc-c93-11: its start point is now this checkout's (was edfdf46c8); work done in the other is not in this diff
- 2026-12-03T16:24:31Z focused
- 2026-12-03T16:24:42Z focused
- 2026-12-03T22:21:26Z left out of a merge train: its merge turns the repo-shape classes red (test_selfgate.BaseCache)
- 2026-12-04T00:31:33Z merged worktree-wf_afbce2dc-c93-11 in merge train
- 2026-12-04T00:31:47Z land: close refused: T-10409 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-10409, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lan… @ a4d445782a94 7c2c57a795 1f72843d51c8
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7666 [FIX M, blocked, 4 steps] Live land moves trunk on a compile and 6 shape modules: run the whole-tree scan classes and the batch's affected classes, base reds forg…
- T-6673 [FIX M, active, 8 steps] Batch: Sampo lane merge (single lane) has no f…; A merge train's 'criterion N is red in …; Sampo check --affected cuts … — lesson: A flak…
- T-5098 [PERFORMANCE M, planned, 1 steps] One verb flags reach only the classes that parsed that verb — lesson: a carried-forward label must default to shared for stateme…
- decision 2026-11-22: Re-queue the 16 lanes the 10:05 shape cull parked for test_fast_equiv.Passthrough (a flaky class, not their fault) once the running 7-lane train lan…
