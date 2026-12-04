---
id: T-10474
type: PERFORMANCE
tier: M
status: active
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-12-03T17:09:21Z
updated: 2026-12-04T00:31:52Z
asked: derived
builder: 2026-12-03T18:55:21Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
lane: ~/.claude/foreman/.claude/worktrees/wf_f95b21f3-5fb-1
lane_branch: worktree-wf_f95b21f3-5fb-1
base: edfdf46c8314fb0fd09d10b4fb57d0263822e213
base_tree: e7c9c1531afd618580bcf1a82cb45749b7ac1752
predict_minutes: 35
predict_attempts: 1
plan0_at: 2026-12-03T18:56:36Z
plan0_scope: []
lane_started: 2026-12-03T18:56:54Z
reviewed_tip: 173119154b0579e3320ad5a96f4bbc20770bc8b8
ptier: normal
ptier_why: claimed M; 182 changed lines; no linked test for plugin/lib/sampo/train.py
accepted_tip: 173119154b0579e3320ad5a96f4bbc20770bc8b8
accepted_at: 1796325724.0
lane_stop: merged 2026-12-04T00:31:35Z
---
# Train builds its conflict-free lanes first: a lane that clashes with an earlier lane waits for the next train instead of a serial union proof
## Raw request
> Train builds its conflict-free lanes first: a lane that clashes with an earlier lane waits for the next train instead of a serial union proof
## Interpretation
Reading 1 (chosen): on 2026-12-03 a 49-lane live train merged 5 lanes in 42 min because each lane that clashed with an earlier lane of the same train took the union path (train.py _merge_in) and ran a serial _union_proof of the tests its lib files reach (T-8455's alone ran 22 min); a merge-tree simulation found 72 of 119 accepted lanes merge with no conflict at all. Order the train clean-first: before build(), simulate git merge-tree of each lane onto the running tree; lanes that merge clean go first, a lane that clashes only with another lane of the same train is deferred to the next train (logged, not parked) when at least 4 clean lanes remain; a lane that clashes with trunk alone keeps the union path. Reading 2 (ruled out): batch all union proofs into one run at the end of build; a red then still needs per-lane proofs, and the clean majority still waits behind the unions.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A train orders its lanes so each merges cleanly onto the ones before it (git merge-tree), defers a lane that clashes with another lane of the same train to the next train when at least 4 clean lanes remain, and logs the deferral; a lane that clashes with trunk alone still takes the union path — verify with `python3 plugin/tests/run.py test_lane_train -k CleanFirst`
## Non-goals
## Approach (options → choice → why)
Option 1: merge-tree simulation in train.py before build() (clash_shape already wraps _clash/merge-tree), reorder clean-first, defer lane-lane clashes to the next train. likely outcome: trains of clean lanes merge in seconds with no union proof. Option 2: use-what-exists: clash_shape(repo, a, b) and _refused_clash already compute the shape; call them on the running simulated tree. likely outcome: a small change. Option 3: do-less: only sort clean lanes first, still union the rest in the same train. fails if: the unions after the clean lanes still hold the land for hours. Option 4: run union proofs in parallel. fails if: proofs share the scratch tree. Choice 2 with deferral (75%): reuses clash_shape, removes the serial proofs from the common case.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test-first in test_lane_train (class CleanFirst): three lanes where B clashes with A only: A and C merge, B is deferred with a logged reason and trains next; a lane clashing with trunk still unions
2. [ ] In train.py: simulate merge-tree onto the running tree before merge1 (reuse clash_shape), reorder clean-first, defer lane-lane clashes  <- CURRENT
3. [ ] Run test_lane_train -k CleanFirst and test_lane_train -k Union
## Resume here
<!-- auto -->
- 2026-12-03T19:18:49Z step 2/3: In train.py: simulate merge-tree onto the running tree before merge1 (reuse clash_shape), reorder clean-first, defer lane-lane clashes
- git: worktree-wf_f95b21f3-5fb-1; 3 uncommitted: docs/map/files-lib-6.md, plugin/lib/sampo/train.py, plugin/tests/test_lane_train.py
- touched since last checkpoint: .fm-scratch/wire.json, plugin/lib/sampo/train.py
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lane_train -k CleanFirst` → ✗ exit 1 · run.py: no test matches test_lane_train with -k CleanFirst [ran] [world c30dcdb9a4] (2026-12-03T18:55:11Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_lane_train -k CleanFirst` → ✗ exit 1 · Ran 4 tests in 15.4s (1 jobs, 16 at a time; slowest: CleanFirst 9s; cpu 15.7 s) / FAILED (1 classes: test_lane_train.CleanFirst) [ran] [tree 2831d6199a05] [world c30dcdb9a4] (2026-12-03T18:58:22Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_lane_train -k CleanFirst` → ✗ exit 1 · Ran 5 tests in 60.7s (1 jobs, 16 at a time; slowest: CleanFirst 25s; cpu 13.3 s) / FAILED (1 classes: test_lane_train.CleanFirst) [ran] [tree 1b5fe7ee3839] [world c30dcdb9a4] (2026-12-03T19:04:04Z)
- (audit intent) `builder self-review at tip 173119154b; lead check: trunk merged (already up to date), criteria and repo-shape re-run in the lane` → test_lane_train -k CleanFirst: 5 tests OK; clean-first ordering, 4-clean-lane deferral logged, trunk-only clash keeps union path [tree 8717a243f8c7] (2026-12-03T19:21:56Z)
- (audit adversary) `builder self-review at tip 173119154b; lead check: trunk merged, criteria re-run in the lane` → read train.py diff: git argv lists (no shell), merge-tree/commit-tree only on object db, no work-folder writes, simulation failure/timeouts fall back to old order; no guard code touched [tree 8717a243f8c7] (2026-12-03T19:21:57Z)
- (audit edge) `builder self-review at tip 173119154b; lead check: trunk merged, criteria re-run in the lane` → CleanFirst tests cover clean, trunk-clash, lane-lane clash; fewer than 4 clean keeps lane in train; timeout/old-git falls back to prior order [tree 8717a243f8c7] (2026-12-03T19:21:57Z)
## Log
- 2026-12-03T17:09:21Z created
- 2026-12-03T18:54:15Z set priority=urgent
- 2026-12-03T18:55:21Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10474.builder.md
- 2026-12-03T18:56:36Z focused
- 2026-12-03T18:56:36Z predicted from its closes: 35 min, 1 attempt(s)
- 2026-12-03T18:56:49Z focused
- 2026-12-03T19:21:58Z speed note: 3 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/train.py: r = subprocess.run(["git", "-C", repo, "merge-tree", "--write-tree", "-z", "--n…; plugin/lib/sampo/train.py: raise subprocess.TimeoutExpired("git merge-tree", CLEAN_FIRST_S); plugin/lib/sampo/train.py: made = subprocess.run(["git", "-C", repo, "commit-tree", got[0], "-p", running,… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-12-03T22:21:28Z left out of a merge train: its merge turns the repo-shape classes red (test_selfgate.BaseCache)
- 2026-12-04T00:31:35Z merged worktree-wf_f95b21f3-5fb-1 in merge train
- 2026-12-04T00:31:52Z steps settled (land): step 1 took criterion 1's run (python3 plugin/tests/run.py test_lane_train -k CleanFirst)
- 2026-12-04T00:31:52Z steps settled (land): step 2 took criterion 1's run (python3 plugin/tests/run.py test_lane_train -k CleanFirst)
- 2026-12-04T00:31:52Z steps settled (land): step 3 took criterion 1's run (python3 plugin/tests/run.py test_lane_train -k CleanFirst)
- 2026-12-04T00:31:52Z land: close refused: T-10474 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-10474, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lan… @ ee27312d2d26 173119154b 1f72843d51c8
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4349 [FEATURE M, active, 4 steps] FEATURE: sampo lane sync ID [--onto BRANCH]: a finished lane that conflicts with main…
- T-8299 [PERFORMANCE M, done, 7 steps] Batch: PERF: a lane's audits are voided by a m…; Hidden automations: every chore Sampo d…; A task closed inside its lan… — lesson: …
- T-8300 [FIX M, done, 2 steps] Batch: Small correctness notes from builders: …; test_verifying.Independent red on trunk… — lesson: Test a verify path by calling it direct…
- decision 2026-11-18: [costly] [confidence: 75%] [revisit: after 2026-11-19] Train 3 takes 41 lanes with T-4976 (CI red on main) first; T-4938, T-3365, T-3010, T-4968 go …
- similar finished tasks took 2–7 steps
## Measurements
none: ordering logic is proven by the CleanFirst tests; the live-train gain (5 lanes in 42 min before) shows on the next train, not measurable in the lane
