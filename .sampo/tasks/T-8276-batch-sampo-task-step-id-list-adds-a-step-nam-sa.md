---
id: T-8276
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, plugin/tests/test_cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/serve.py, plugin/lib/sampo/train.py]
depends_on: []
source: discovered
created: 2026-11-29T23:25:03Z
updated: 2026-12-03T05:17:25Z
asked: derived
batch: [T-3869, T-6879, T-6970, T-7222, T-7472, T-7765, T-8024, T-8037]
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_lanes -k SpeedBrief]
base: 33af694c8309a563bf370099a851daf954382d9b
base_tree: 0608cf726c1f75649a03abbdb37c2d9dd5f16550
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-30T02:30:15Z
plan0_scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py]
builder_model: haiku
review_tree: d4120f43c3e7
changes_asked: lane-pilot
changes_asked_at: 2026-11-30T03:44:22Z
changes_asked_tree: de8d3c0b8704
ptier: normal
ptier_why: claimed M; 8 files; 509 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, 2 left out
verified: strong
unproven: [meaning]
pilot_for: 2026-11-30T03:39:49Z
builder_returned: 2026-11-30T03:39:49Z
returned_tip: 7192911097a921dd4a7181f53afa8b46e7b63f98
pilot_tip: 7192911097a921dd4a7181f53afa8b46e7b63f98
pilot_inputs: fc169ed875f4150938fc5679e7ba331113cecbfadcf343079e6c6b6b54846501
pilot_code: 726a5b58a5c8
pilot_ok: [edge:7192911097a921dd4a7181f53afa8b46e7b63f98]
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: 2026-11-30T03:39:49Z
pilot_done_tip: 7192911097a921dd4a7181f53afa8b46e7b63f98
pilot_done_at: 2026-11-30T04:34:03Z
pilot_exc_tip: 6386f85ffc4c23a693590cebd708bb8f32a28350
pilot_exc_tries: 1
pilot_exc_code: c192014a5c17
pilot_exc_at: 2026-11-30T03:44:44Z
run_kept: ~/.claude/foreman.lanes/T-8276
resume_why: the lane pilot asked for changes (intent, adversary with no fix round run) and nothing took them up; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it; its andon: # ANDON: T-8276 intent finding (lanes.py:11086, `sampo lane rm` on a done task with an unmerged lane) (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane); the pilot's findings: changes needed: intent, adversary with no fix round run (the lane holds uncommitted work before the fix session (plugin/lib/sampo/lanepilot.py): the fix commit 
recoveries: [run_unfinished@2026-11-30T04:19:35Z]
deferred_to: T-8577
deferred_tree: de8d3c0b8704
reviewed_tip: 7192911097a921dd4a7181f53afa8b46e7b63f98
accepted_tip: 7192911097a921dd4a7181f53afa8b46e7b63f98
accepted_at: 1796013242.6
lane_stop: merged 2026-11-30T05:22:50Z
---
# Batch: Sampo task step ID list adds a step nam…; Sampo lane rm ignores --dry: 'sampo lan…; T-6925 is status done while …
## Raw request
> T-3869: sampo task step ID list adds a step named 'list' instead of refusing an unknown action (the choices are add, current, done, edit, rm): an unknown action word must be a usage error, never step text
> T-6879: sampo lane rm ignores --dry: 'sampo lane rm T-6871 --dry' removed the lane worktree instead of previewing (branch was kept). A --dry on any destructive lane verb must preview or refuse, never act
> T-6970: FIX: T-6925 is status done while its lane still waits unmerged in the land's hold list; a done task with an unmerged lane should be reopened or its lane landed, never left both
> T-7222: FIX: an andon that sits with no action for hours is a stall: nothing reads an open lane's ANDON.md except andons() in sampo next. A builder that wrote one and stopped (T-6168's, 25.9 h idle, reused lane) should page the lead or block its task after a bound, not wait for a sweep.
> T-7472: FIX: a task closed done inside its lane whose branch never merged has its lane removed and is lost: T-6570 closed done in-lane 2026-11-26 02:40Z, lane_rm 08:45Z kept foreman/T-6570 (2 unmerged commits, 640 behind trunk) and nothing re-queued it for a day. Done with a lane branch not reachable from trunk should stay unlanded (land queue) or reopen, and lane rm should refuse or re-queue it.
> T-7765: FIX: a lane task recorded without lane_branch makes sampo task prove/evidence/finish run silently on the main checkout instead of the lane; the lane verbs must resolve the lane from the worktree or refuse, never fall back to main without saying so
> T-8024: FIX: lanes.lane_new never writes lane_branch, so task_root (prove, evidence) falls back to the main checkout and records trunk's result as the lane's (T-7922, T-8015, T-8020 lacked it). lane_new's give() sets lane_branch=branch; task_root falls back to foreman/<id> when lane is set and lane_branch is missing, like lanes.py's other readers; test in test_lanes next to the T-5517 task_root test
> T-8037: FIX: the headless runner kept a worker running on T-7922 (pid 3633706) after T-7922 had landed on trunk: a worker whose task landed or closed mid-run should be stopped and its slot reused
## Interpretation
Reading 1: do T-3869, T-6879, T-6970, T-7222, T-7472, T-7765, T-8024, T-8037 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8276. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-3869: Sampo task step ID list adds a step named 'list' instead of refusing an unknown action… works — verify with `python3 plugin/tests/run.py test_cli -k UnknownAction`
- [x] T-6879: Sampo lane rm ignores --dry: 'sampo lane rm T-6871 --dry' removed the lane worktree… works — verify with `python3 plugin/tests/run.py test_lanes -k LaneRmDry`
- [x] T-6970: T-6925 is status done while its lane still waits unmerged in the land's hold list; a… works — verify with `python3 plugin/tests/run.py test_lanes -k DoneUnmerged`
- [x] T-7222: FIX: an andon that sits with no action for hours is a stall: nothing reads an open… works — verify with `python3 plugin/tests/run.py test_lanes -k AndonStall`
- [x] T-7472: A task closed done inside its lane whose branch never merged has its lane removed and is… works — verify with `python3 plugin/tests/run.py test_lanes -k UnmergedLaneRm`
- [x] T-7765: FIX: a lane task recorded without lane_branch makes sampo task prove/evidence/finish run… works — verify with `python3 plugin/tests/run.py test_lanes -k LaneBranchMissing`
- [x] T-8024: lanes.lane_new never writes lane_branch, so task_root (prove, evidence) falls back to… works — verify with `python3 plugin/tests/run.py test_lanes -k TaskRootLaneBranch`
- [x] T-8037: The headless runner kept a worker running on T-7922 (pid 3633706) after T-7922 had… works — verify with `python3 plugin/tests/run.py test_lanes -k WorkerStop`
## Non-goals
## Approach (options → choice → why)
1. use what exists: fix each member in the module that already owns its verb (task, lane, land, headless, andon) and reuse the existing helpers there; fails if: a member's owning helper is shared with a verb outside this batch, so the fix changes that verb too. 2. do less: close only the four lane-verb members (T-6879, T-7472, T-7765, T-8024) and leave the rest for later; likely outcome: T-6970, T-7222 and T-8037 stay open and the batch is not closed in one review. 3. one new lane-state guard that every destructive or closing verb calls; fails if: it refuses legitimate verbs that depend on lanes in other states. Choice 1 (60%): each member names its module and verb, so fixing in place keeps each change reviewable against its own criteria.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/core.py, plugin/lib/sampo/train.py, plugin/lib/sampo/hooks.py, plugin/tests/test_audit.py, docs/map/ops-1.md; past FIXes T-5471, T-5472, T-5475, T-5906, T-6188.
## Execution prompt
## Steps
1. [x] T-3869: Sampo task step ID list adds a step named 'list' instead of refusing an unknown action…
2. [x] T-6879: Sampo lane rm ignores --dry: 'sampo lane rm T-6871 --dry' removed the lane worktree…
3. [x] T-6970: T-6925 is status done while its lane still waits unmerged in the land's hold list; a…
4. [x] T-7222: FIX: an andon that sits with no action for hours is a stall: nothing reads an open…
5. [x] T-7472: A task closed done inside its lane whose branch never merged has its lane removed and is…
6. [x] T-7765: FIX: a lane task recorded without lane_branch makes sampo task prove/evidence/finish run…
7. [x] T-8024: lanes.lane_new never writes lane_branch, so task_root (prove, evidence) falls back to…
8. [x] T-8037: The headless runner kept a worker running on T-7922 (pid 3633706) after T-7922 had…
## Resume here
<!-- auto -->
- 2026-11-30T03:08:17Z steps 8/8 done
- git: foreman/T-8276; 7 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/serve.py, plugin/lib/sampo/train.py, plugin/tests/test_cli.py, plugin/tests/test_lanes.py
- touched since last checkpoint: plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py
## Docs impact
none: not stated by the builder
## Verification evidence
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_cli -k UnknownAction 2>&1 | grep -v "^$" | tail -25` → ✗ exit 1 · Ran 1 tests in 2.3s (1 jobs, 16 at a time; slowest: UnknownAction 0s; cpu 1.4 s) / FAILED (1 classes: test_cli.UnknownAction) [ran] [tree ae5336a0bb60] [world c30dcdb9a4] (2026-11-30T02:32:05Z)
- (step 1) `python3 plugin/tests/run.py test_cli -k UnknownAction` → exit 0 · Ran 1 tests in 2.7s (1 jobs, 16 at a time; slowest: UnknownAction 1s; cpu 1.8 s) / OK [ran] [tree 79a623cc86dc] [world c30dcdb9a4] (2026-11-30T02:32:33Z)
- (ac 1) `python3 plugin/tests/run.py test_cli -k UnknownAction` → exit 0 · Ran 1 tests in 2.6s (1 jobs, 16 at a time; slowest: UnknownAction 1s; cpu 1.8 s) / OK [ran] [tree 79a623cc86dc] [world c30dcdb9a4] (2026-11-30T02:32:37Z)
- (ac 2) `timeout 600 python3 plugin/tests/run.py test_lanes -k LaneRmDry 2>&1 | grep -v "^$" | tail -25` → ✗ exit 1 · Ran 1 tests in 43.7s (1 jobs, 16 at a time; slowest: LaneRmDry 1s; cpu 1.9 s; waited 40 s of 44 s wall for a slot (92%), 40 s summed over jobs) / FAILED (1 classes: test_lanes.LaneRmDry) [ran] [tree feb7945f2b9f] [world c30dcdb9a4] (2026-11-30T02:34:25Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k LaneRmDry` → exit 0 · Ran 2 tests in 8.6s (1 jobs, 16 at a time; slowest: LaneRmDry 1s; cpu 1.9 s; waited 6 s of 9 s wall for a slot (67%), 6 s summed over jobs) / OK [ran] [tree e09c6876c235] [world c30dcdb9a4] (2026-11-30T02:35:17Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k LaneRmDry` → exit 0 · Ran 2 tests in 3.4s (1 jobs, 16 at a time; slowest: LaneRmDry 1s; cpu 2.0 s) / OK [ran] [tree e09c6876c235] [world c30dcdb9a4] (2026-11-30T02:35:22Z)
- (ac 3) `timeout 600 python3 plugin/tests/run.py test_lanes -k DoneUnmerged 2>&1 | tail -40` → ✗ exit 1 · Ran 3 tests in 5.9s (1 jobs, 16 at a time; slowest: DoneUnmerged 2s; cpu 2.3 s) / FAILED (1 classes: test_lanes.DoneUnmerged) [ran] [tree 45e22a7de5c0] [world c30dcdb9a4] (2026-11-30T02:37:01Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k DoneUnmerged` → exit 0 · Ran 3 tests in 2.6s (1 jobs, 16 at a time; slowest: DoneUnmerged 1s; cpu 2.0 s) / OK [ran] [tree ccd149b610cb] [world c30dcdb9a4] (2026-11-30T02:37:39Z)
- (step 4) `python3 plugin/tests/run.py test_lanes -k AndonStall` → exit 0 · Ran 2 tests in 2.5s (1 jobs, 16 at a time; slowest: AndonStall 1s; cpu 1.9 s) / OK [ran] [tree da4219a82abc] [world c30dcdb9a4] (2026-11-30T02:38:39Z)
- (step 5) `python3 plugin/tests/run.py test_lanes -k UnmergedLaneRm` → exit 0 · Ran 2 tests in 2.5s (1 jobs, 16 at a time; slowest: UnmergedLaneRm 1s; cpu 1.9 s) / OK [ran] [tree 78ba8020d0de] [world c30dcdb9a4] (2026-11-30T02:39:11Z)
- (step 6) `python3 plugin/tests/run.py test_lanes -k LaneBranchMissing` → exit 0 · Ran 2 tests in 2.2s (1 jobs, 16 at a time; slowest: LaneBranchMissing 1s; cpu 1.7 s) / OK [ran] [tree 8dfe98bddb83] [world c30dcdb9a4] (2026-11-30T02:41:12Z)
- (step 7) `python3 plugin/tests/run.py test_lanes -k TaskRootLaneBranch` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: TaskRootLaneBranch 1s; cpu 1.5 s) / OK [ran] [tree 582d515b3816] [world c30dcdb9a4] (2026-11-30T02:41:28Z)
- (ac 8) `timeout 600 python3 plugin/tests/run.py test_lanes -k WorkerStop 2>&1 | tail -25` → ✗ exit 1 · Ran 3 tests in 5.3s (1 jobs, 16 at a time; slowest: WorkerStop 2s; cpu 2.1 s) / FAILED (1 classes: test_lanes.WorkerStop) [ran] [tree dd3a79f2a44f] [world c30dcdb9a4] (2026-11-30T02:43:23Z)
- (step 8) `python3 plugin/tests/run.py test_lanes -k WorkerStop` → exit 0 · Ran 3 tests in 4.0s (1 jobs, 16 at a time; slowest: WorkerStop 3s; cpu 1.9 s) / OK [ran] [tree 379efc6f78a8] [world c30dcdb9a4] (2026-11-30T02:45:57Z)
- (ac 6) `timeout 600 python3 plugin/tests/run.py test_lanes -k LaneBranchMissing 2>&1 | grep -B2 -A12 "^FAIL\|^ERROR" | head -50` → ✗ exit 1 · Ran 3 tests in 2.7s (1 jobs, 16 at a time; slowest: LaneBranchMissing 1s; cpu 2.0 s) / FAILED (1 classes: test_lanes.LaneBranchMissing) [ran] [tree 728a95bfc81d] [world c30dcdb9a4] (2026-11-30T02:57:30Z)
- (audit intent) `review round 2 applied` → squash-landed lane removable via git cherry; read failures keep the worker; vanished lane folder named; train wording says not merged only when unmerged [tree 2ebda06985bc] (2026-11-30T03:10:20Z)
- (audit edge) `squash, CorruptState, vanished folder, cherry cannot-tell` → red then green: squash test (cherry patch-id), WorkerStop CorruptState, LaneBranchMissing vanished folder, DoneUnmerged train wording; cannot-tell cherry keeps the lane [tree 2ebda06985bc] (2026-11-30T03:10:20Z)
- `python3 plugin/tests/run.py test_lanes -k DoneUnmerged` → ✗ exit 1 · Ran 6 tests in 6.7s (1 jobs, 16 at a time; slowest: DoneUnmerged 1s; cpu 5.4 s) / FAILED (1 classes: test_lanes.DoneUnmerged) (start tree + this task's tests) [ran] [tree 2ebda06985bc] [world c30dcdb9a4] (2026-11-30T03:17:00Z)
- `python3 plugin/tests/run.py test_lanes -k DoneUnmerged` → exit 0 · Ran 6 tests in 2.6s (1 jobs, 16 at a time; slowest: DoneUnmerged 1s; cpu 2.4 s) / OK [ran] [tree 2ebda06985bc] [world c30dcdb9a4] (2026-11-30T03:17:00Z)
- (ac 1) `python3 plugin/tests/run.py test_cli -k UnknownAction` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: UnknownAction 0s; cpu 1.1 s) / OK [ran] [tree 2ebda06985bc] [world c30dcdb9a4] (2026-11-30T03:17:22Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k LaneRmDry` → exit 0 · Ran 4 tests in 1.9s (1 jobs, 16 at a time; slowest: LaneRmDry 1s; cpu 1.7 s) / OK [ran] [tree 2ebda06985bc] [world c30dcdb9a4] (2026-11-30T03:17:22Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k DoneUnmerged` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T03:17:00Z [ran] [tree 2ebda06985bc] [world c30dcdb9a4] (2026-11-30T03:17:22Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k AndonStall` → exit 0 · Ran 3 tests in 1.8s (1 jobs, 16 at a time; slowest: AndonStall 1s; cpu 1.7 s) / OK [ran] [tree 2ebda06985bc] [world c30dcdb9a4] (2026-11-30T03:17:22Z)
- (ac 5) `python3 plugin/tests/run.py test_lanes -k UnmergedLaneRm` → exit 0 · Ran 2 tests in 1.5s (1 jobs, 16 at a time; slowest: UnmergedLaneRm 1s; cpu 1.4 s) / OK [ran] [tree 2ebda06985bc] [world c30dcdb9a4] (2026-11-30T03:17:22Z)
- (ac 6) `python3 plugin/tests/run.py test_lanes -k LaneBranchMissing` → exit 0 · Ran 4 tests in 2.0s (1 jobs, 16 at a time; slowest: LaneBranchMissing 1s; cpu 1.8 s) / OK [ran] [tree 2ebda06985bc] [world c30dcdb9a4] (2026-11-30T03:17:22Z)
- (ac 7) `python3 plugin/tests/run.py test_lanes -k TaskRootLaneBranch` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: TaskRootLaneBranch 0s; cpu 1.1 s) / OK [ran] [tree 2ebda06985bc] [world c30dcdb9a4] (2026-11-30T03:17:22Z)
- (ac 8) `python3 plugin/tests/run.py test_lanes -k WorkerStop` → exit 0 · Ran 4 tests in 3.1s (1 jobs, 16 at a time; slowest: WorkerStop 2s; cpu 1.4 s) / OK [ran] [tree 2ebda06985bc] [world c30dcdb9a4] (2026-11-30T03:17:22Z)
- (ac 1) `python3 plugin/tests/run.py test_cli -k UnknownAction` → exit 0 · Ran 1 tests in 5.7s (1 jobs, 16 at a time; slowest: UnknownAction 1s; cpu 1.9 s) / OK [ran] [tree d4120f43c3e7ca6b790de6ff2970e2e274d5df79] [world c30dcdb9a4] (2026-11-30T03:41:05Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k LaneRmDry` → exit 0 · Ran 4 tests in 5.2s (1 jobs, 16 at a time; slowest: LaneRmDry 2s; cpu 2.6 s) / OK [ran] [tree d4120f43c3e7ca6b790de6ff2970e2e274d5df79] [world c30dcdb9a4] (2026-11-30T03:41:05Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k DoneUnmerged` → exit 0 · Ran 6 tests in 5.5s (1 jobs, 16 at a time; slowest: DoneUnmerged 2s; cpu 2.8 s) / OK [ran] [tree d4120f43c3e7ca6b790de6ff2970e2e274d5df79] [world c30dcdb9a4] (2026-11-30T03:41:05Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k AndonStall` → exit 0 · Ran 3 tests in 3.7s (1 jobs, 16 at a time; slowest: AndonStall 2s; cpu 2.4 s) / OK [ran] [tree d4120f43c3e7ca6b790de6ff2970e2e274d5df79] [world c30dcdb9a4] (2026-11-30T03:41:05Z)
- (ac 5) `python3 plugin/tests/run.py test_lanes -k UnmergedLaneRm` → exit 0 · Ran 2 tests in 3.7s (1 jobs, 16 at a time; slowest: UnmergedLaneRm 1s; cpu 2.0 s) / OK [ran] [tree d4120f43c3e7ca6b790de6ff2970e2e274d5df79] [world c30dcdb9a4] (2026-11-30T03:41:05Z)
- (ac 6) `python3 plugin/tests/run.py test_lanes -k LaneBranchMissing` → exit 0 · Ran 4 tests in 4.7s (1 jobs, 16 at a time; slowest: LaneBranchMissing 2s; cpu 2.3 s) / OK [ran] [tree d4120f43c3e7ca6b790de6ff2970e2e274d5df79] [world c30dcdb9a4] (2026-11-30T03:41:05Z)
- (ac 7) `python3 plugin/tests/run.py test_lanes -k TaskRootLaneBranch` → exit 0 · Ran 1 tests in 2.3s (1 jobs, 16 at a time; slowest: TaskRootLaneBranch 1s; cpu 1.5 s) / OK [ran] [tree d4120f43c3e7ca6b790de6ff2970e2e274d5df79] [world c30dcdb9a4] (2026-11-30T03:41:05Z)
- (ac 8) `python3 plugin/tests/run.py test_lanes -k WorkerStop` → exit 0 · Ran 4 tests in 5.2s (1 jobs, 16 at a time; slowest: WorkerStop 3s; cpu 2.0 s) / OK [ran] [tree d4120f43c3e7ca6b790de6ff2970e2e274d5df79] [world c30dcdb9a4] (2026-11-30T03:41:05Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree d4120f43c3e7] (2026-11-30T03:43:42Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree de8d3c0b8704] (2026-11-30T03:44:25Z)
- (ac 1) `python3 plugin/tests/run.py test_cli -k UnknownAction` → exit 0 · Ran 1 tests in 58.9s (1 jobs, 16 at a time; slowest: UnknownAction 6s; cpu 8.7 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T04:32:36Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k LaneRmDry` → exit 0 · Ran 4 tests in 74.3s (1 jobs, 16 at a time; slowest: LaneRmDry 38s; cpu 13.2 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T04:32:36Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k DoneUnmerged` → exit 0 · Ran 6 tests in 66.1s (1 jobs, 16 at a time; slowest: DoneUnmerged 42s; cpu 13.6 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T04:32:36Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k AndonStall` → exit 0 · Ran 3 tests in 46.0s (1 jobs, 16 at a time; slowest: AndonStall 10s; cpu 12.7 s; waited 16 s of 46 s wall for a slot (36%), 16 s summed over jobs) / OK [ran] [world c30dcdb9a4] (2026-11-30T04:32:36Z)
- (ac 5) `python3 plugin/tests/run.py test_lanes -k UnmergedLaneRm` → exit 0 · Ran 2 tests in 16.4s (1 jobs, 16 at a time; slowest: UnmergedLaneRm 4s; cpu 9.6 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T04:32:36Z)
- (ac 6) `python3 plugin/tests/run.py test_lanes -k LaneBranchMissing` → exit 0 · Ran 4 tests in 45.4s (1 jobs, 16 at a time; slowest: LaneBranchMissing 12s; cpu 11.4 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T04:32:36Z)
- (ac 7) `python3 plugin/tests/run.py test_lanes -k TaskRootLaneBranch` → exit 0 · Ran 1 tests in 9.8s (1 jobs, 16 at a time; slowest: TaskRootLaneBranch 2s; cpu 8.1 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T04:32:36Z)
- (ac 8) `python3 plugin/tests/run.py test_lanes -k WorkerStop` → exit 0 · Ran 4 tests in 12.9s (1 jobs, 16 at a time; slowest: WorkerStop 6s; cpu 9.7 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T04:32:36Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree de8d3c0b8704] (2026-11-30T04:33:51Z)
- (audit intent) `fm audit run (findings deferred to T-8577)` → ok [tree de8d3c0b8704] (2026-11-30T04:33:52Z)
- (audit adversary) `fm audit run (findings deferred to T-8577)` → ok [tree de8d3c0b8704] (2026-11-30T04:33:56Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7192911097)` → as recorded before the merge, after lane tip 7192911097 [tree 7b16c702f0d4] (2026-11-30T09:06:33Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7192911097)` → as recorded before the merge, after lane tip 7192911097 [tree 7b16c702f0d4] (2026-11-30T09:06:33Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7192911097)` → as recorded before the merge, after lane tip 7192911097 [tree 7b16c702f0d4] (2026-11-30T09:06:33Z)
## Log
- 2026-11-29T23:25:03Z created
- 2026-11-30T02:26:01Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T02:26:38Z planning pass: scope plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py
- 2026-11-30T02:30:12Z lane: ~/.claude/foreman.lanes/T-8276 on foreman/T-8276
- 2026-11-30T02:30:15Z focused
- 2026-11-30T02:30:15Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-30T02:30:27Z focused
- 2026-11-30T02:31:53Z set scope=['plugin/lib/sampo/cli.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_cli.py']
- 2026-11-30T02:38:22Z set scope=['plugin/lib/sampo/cli.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_cli.py', 'plugin/lib/sampo/core.py']
- 2026-11-30T02:38:22Z steer: scope widened to core.py for T-7222 (andon_stalls, the stalled-andon line in sampo next)
- 2026-11-30T02:41:24Z T-8024: the fix (give() sets lane_branch; task_root falls back to foreman/<id>) was already on trunk before this batch; this step pins it with TaskRootLaneBranch, green on arrival
- 2026-11-30T02:43:26Z set scope=['plugin/lib/sampo/cli.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_cli.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/serve.py']
- 2026-11-30T02:43:26Z scope widened to plugin/lib/sampo/serve.py: step 8 (T-8037) stops a worker whose task closed with an idle lane; the headless runner's _watch and watch wrapper are there
- 2026-11-30T02:43:43Z hypothesis: _watch gets a landed() look and the wrapper passes the task id; the existing serve tests keep their why values. Testing with WorkerStop then test_serve
- 2026-11-30T02:55:11Z hypothesis (review fix): core.next_for's elif hides a fresh andon while a stall exists; a test with a stalled and a fresh andon shows it, and the fix shows both. Rules out: the andon bound (AndonStall's own tests stay green)
- 2026-11-30T02:55:32Z set scope=['plugin/lib/sampo/cli.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_cli.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/serve.py', 'plugin/lib/sampo/train.py']
- 2026-11-30T02:55:32Z scope widened to plugin/lib/sampo/train.py: T-6970 review fix, the land path said 'merged' for a done task whose lane is not merged (one wording line)
- 2026-11-30T02:57:03Z hypothesis: task prove and check --evidence from main drop the lane-not-used note because they never call _ran_in with the brief; red test added in LaneBranchMissing, then the fix
- 2026-11-30T03:04:56Z fix: DRY_ALLOWED refused lane pilot --dry (a plan that runs nothing), which BuilderChores.test_a_dry_pilot_records_nothing_at_the_return caught in the full run; pilot added to the allowlist
- 2026-11-30T03:06:54Z review round 2 (fm-reviewer): red tests added for CorruptState in the watcher, squash-landed lane removal, train wording for non-branch refusals, vanished lane folder note
- 2026-11-30T03:16:48Z scope: plugin/tests/test_zprobe_tmp.py was a scratch probe from an earlier window; it is not in the lane (no file, not tracked) and nothing ships from it
- 2026-11-30T03:16:48Z follow-ups settled: f-07f0b3a8 captured T-8541
- 2026-11-30T03:17:44Z done
- 2026-11-30T03:17:54Z committed 6386f85ffc (8 files)
- 2026-11-30T03:39:49Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T03:44:44Z lane pilot: changes needed: intent, adversary with no fix round run (the lane holds uncommitted work before the fix session (plugin/lib/sampo/lanepilot.py): the fix commit would take it); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T05:22:50Z merged foreman/T-8276 in merge train
- 2026-11-30T09:06:52Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-30T09:06:58Z done
- 2026-11-30T09:06:58Z land: close commit pending
- 2026-11-30T09:27:52Z land: close committed
- 2026-12-03T05:17:25Z lane removed: ~/.claude/foreman.lanes/T-8276
## Follow-ups captured
- [captured T-8541] FIX: test_serve PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap fails on HEAD (planning fill 1 != 2), not from T-8276 (f-07f0b3a8 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-6620 [FIX M, active, 8 steps] Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py…
- T-6707 [FIX M, active, 8 steps] Batch: FIX: a builder's empty worktree is remo…; The Stop hook nags about missing verifi…; FIX: a land run never retrie…
- T-6807 [FEATURE L, blocked, 4 steps] Batch: Unknown verbs keep costing calls: 'samp…; core.py:7220` — `finished_lanes` reads …; A builder's lane lands befor… — lesson: A…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_baseline_close.py, plugin/test…
## Measurements
none: not measured by the builder
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
many batch tests were green on arrival (T-8024 already on trunk; UnmergedLaneRm); LaneRmDry done-unmerged and DoneUnmerged land-path tests were not seen red before the guard
## Lessons
- a cherry-pick onto a branch that is an ancestor fast-forwards: a squash test needs main to move first
- none: not stated by the builder
## Files touched
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/serve.py
- plugin/lib/sampo/train.py
- plugin/tests/test_cli.py
- plugin/tests/test_lanes.py
