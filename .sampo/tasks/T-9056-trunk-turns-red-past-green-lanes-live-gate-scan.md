---
id: T-9056
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/livegate.py, plugin/lib/sampo/greenref.py, plugin/lib/sampo/extras.py, plugin/lib/sampo/train.py, plugin/lib/sampo/big.py, plugin/tests/test_lane_land.py, plugin/tests/test_train.py]
depends_on: []
source: discovered
created: 2026-11-30T20:31:13Z
updated: 2026-12-03T06:40:01Z
asked: derived
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_lanes -k Cache, sampo research show brainstorm-20261130-intelligence]
lane_branch: foreman/T-9056
base: faf1db2b2f04b1f40b475cf6d6c6be1147e2943d
base_tree: a691c33efa10c2a0971557b78a5593c6c0329411
predict_minutes: 38
predict_attempts: 1
plan0_at: 2026-11-30T20:32:16Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/livegate.py, plugin/lib/sampo/greenref.py, plugin/lib/sampo/extras.py, plugin/lib/sampo/train.py]
builder_model: haiku
paused_tree: 5ee0fe6fbc3bf826e6c1ca3cb6f1467ec057c388
run_kept: ~/.claude/foreman.lanes/T-9056
parked_tip: faf1db2b2f04b1f40b475cf6d6c6be1147e2943d
parked_for: T-9789
builder: 2026-12-03T06:29:41Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# Trunk turns red past green lanes: live-gate scan list, unrun extras, base-red forgiveness, conflicting behind-verify reverts
## Raw request
> Trunk turns red past green lanes: live-gate scan list, unrun extras, base-red forgiveness, conflicting behind-verify reverts
## Interpretation
Reading 1: four separate gate defects in train.py and test_lane_land, each needing its own red test before its fix, one criterion per bullet. Reading 2: one redesign of the trunk gate in which the scan list, unrun extras, forgiveness and revert scoping all derive from a single shared manifest. Reading 1 holds: the brief and the four criteria are written per defect, and step 1 requires red tests for all four before any code changes, which a shared-manifest redesign would make hard to keep separate. Reading 2 is ruled out for scope and should be revisited only if the red tests show a shared cause.
## Assumptions (confidence)
## Acceptance criteria
- [ ] every test module that guards repo shape (killguard, context_tax, left_out, docs) runs in the live gate, derived not hand-listed (train.py:7915 LIVE_SCANS) — verify with `python3 plugin/tests/run.py test_train -k live_scans`
- [ ] extras the live wall leaves unrun (112 'wall ran out' lines) run on the next land before any merge, never dropped — verify with `python3 plugin/tests/run.py test_train -k live_unrun`
- [ ] a base-red class that grows (ContextTax 1200 to 1506 bytes) is not forgiven: forgiveness keys on the failure text, not the class name — verify with `python3 plugin/tests/run.py test_train -k base_red_grows`
- [ ] a behind-verify revert that conflicts (T-3923 a24ffcc2a) captures a fixer naming each red class's turning commit and lets merges not touching those classes continue — verify with `python3 plugin/tests/run.py test_lane_land -k revert_conflict`
## Non-goals
## Approach (options → choice → why)
1. use what exists: patch the current LIVE_SCANS literal at train.py:7915 to a glob-derived list and reuse the existing forgiveness and behind-verify code paths; fails if: the glob also matches modules that are not repo-shape guards, or test_train no longer imports cleanly. 2. derive the scan list from a glob of test modules named for killguard, context_tax, left_out and docs, and write unrun extras to a persisted queue that the next land drains before any merge; fails if: the queue file is lost or the land path skips it, which turns extras into silent drops again. 3. key forgiveness on a normalized failure-text signature with digits stripped, so that growth from 1200 to 1506 bytes stays red; likely outcome: forgiveness still matches when the message is unchanged and stops matching when it grows. 4. do less: fix only the scan list and the forgiveness key, and leave the unrun-extras queue and the scoped revert stop as follow-up tickets; likely outcome: two of the four criteria stay red and the trunk stays exposed. 5. for the conflicting revert, scope merge stops to the red classes and name each turning commit; fails if: the checkout has no git history (this one reports it is not a git repository), so turning commits cannot be found and the fixer must report that rather than guess. Choice 1 with 2, 3 and 5 (62%): the code already holds the scan literal, the forgiveness logic and the revert path, so patching them is the smallest change that covers all four criteria. The 62% reflects that train.py has not been read yet, that the criteria reference test_train and test_lane_land runners which this plan has not confirmed exist, and that the missing git history may force option 4 for the revert item.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/tests/test_train.py, plugin/lib/sampo/cli.py, plugin/tests/test_lane_train.py, plugin/lib/sampo/core.py; past FIXes T-5906, T-5907, T-6332, T-6548, T-6745.
## Execution prompt
## Steps
1. [x] Red tests first for all four
2. [x] derive the scan list; carry unrun extras; key forgiveness on text; scoped merge stop
3. [ ] Green: test_train test_lane_land whole  <- CURRENT
## Resume here
<!-- auto -->
- 2026-11-30T20:58:18Z step 3/3: Green: test_train test_lane_land whole
- git: foreman/T-9056; 5 uncommitted: plugin/lib/sampo/big.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/tests/test_lane_land.py, plugin/tests/test_train.py
## Docs impact
## Verification evidence
- (ac 4) `timeout 900 python3 plugin/tests/run.py test_lane_land -k revert_conflict 2>&1 | tail -40` → ✗ exit 1 · Ran 3 tests in 2.5s (1 jobs, 16 at a time; slowest: RevertConflictTurns 0s; cpu 1.4 s) / FAILED (1 classes: test_lane_land.RevertConflictTurns) [ran] [tree 73823458b801] [world c30dcdb9a4] (2026-11-30T20:35:27Z)
- (step 1) `python3 plugin/tests/run.py test_train -k live_scans -k live_unrun -k base_red_grows; python3 plugin/tests/run.py test_lane_land -k revert_conflict` → red as expected (exit 1) · Ran 3 tests in 2.2s (1 jobs, 16 at a time; slowest: RevertConflictTurns 0s; cpu 1.4 s) / FAILED (1 classes: test_lane_land.RevertConflictTurns) [ran] [tree 73823458b801] [world c30dcdb9a4] (2026-11-30T20:35:39Z)
- (step 2) `python3 plugin/tests/run.py test_train -k LiveGate` → exit 0 · Ran 7 tests in 2.3s (3 jobs, 16 at a time; slowest: LiveGateBaseRedGrows 0s, LiveGateScans 0s, LiveGateUnrun 0s; cpu 1.7 s) / OK [ran] [tree 6b11a0f5ba78] [world c30dcdb9a4] (2026-11-30T20:52:45Z)
- (step 2) `python3 plugin/tests/run.py test_lane_land -k RevertConflictTurns` → exit 0 · Ran 3 tests in 1.8s (1 jobs, 16 at a time; slowest: RevertConflictTurns 0s; cpu 1.4 s) / OK [ran] [tree 6b11a0f5ba78] [world c30dcdb9a4] (2026-11-30T20:52:47Z)
- (step 3) `python3 plugin/tests/run.py test_train; python3 plugin/tests/run.py test_lane_land` → ✗ exit 1 · OK / fm: the output reports failing tests but the command exited 0 (a pipe such as | tail hides the exit), so it counts as a failure [ran] [tree 5ee0fe6fbc3b] [world c30dcdb9a4] (2026-11-30T21:07:29Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k live_scans` → ✗ exit 1 · run.py: no test matches test_train with -k live_scans [ran] [world c30dcdb9a4] (2026-12-03T06:26:48Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k live_unrun` → ✗ exit 1 · run.py: no test matches test_train with -k live_unrun [ran] [world c30dcdb9a4] (2026-12-03T06:26:48Z)
- (ac 3) `python3 plugin/tests/run.py test_train -k base_red_grows` → ✗ exit 1 · run.py: no test matches test_train with -k base_red_grows [ran] [world c30dcdb9a4] (2026-12-03T06:26:48Z)
- (ac 4) `python3 plugin/tests/run.py test_lane_land -k revert_conflict` → ✗ exit 1 · run.py: no test matches test_lane_land with -k revert_conflict [ran] [world c30dcdb9a4] (2026-12-03T06:26:48Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k live_scans` → ✗ exit 1 · run.py: no test matches test_train with -k live_scans [ran] [world c30dcdb9a4] (2026-12-03T06:29:08Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k live_unrun` → ✗ exit 1 · run.py: no test matches test_train with -k live_unrun [ran] [world c30dcdb9a4] (2026-12-03T06:29:08Z)
- (ac 3) `python3 plugin/tests/run.py test_train -k base_red_grows` → ✗ exit 1 · run.py: no test matches test_train with -k base_red_grows [ran] [world c30dcdb9a4] (2026-12-03T06:29:08Z)
- (ac 4) `python3 plugin/tests/run.py test_lane_land -k revert_conflict` → ✗ exit 1 · run.py: no test matches test_lane_land with -k revert_conflict [ran] [world c30dcdb9a4] (2026-12-03T06:29:08Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k live_scans` → ✗ exit 1 · run.py: no test matches test_train with -k live_scans [ran] [world c30dcdb9a4] (2026-12-03T06:37:37Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k live_unrun` → ✗ exit 1 · run.py: no test matches test_train with -k live_unrun [ran] [world c30dcdb9a4] (2026-12-03T06:37:37Z)
- (ac 3) `python3 plugin/tests/run.py test_train -k base_red_grows` → ✗ exit 1 · run.py: no test matches test_train with -k base_red_grows [ran] [world c30dcdb9a4] (2026-12-03T06:37:37Z)
- (ac 4) `python3 plugin/tests/run.py test_lane_land -k revert_conflict` → ✗ exit 1 · run.py: no test matches test_lane_land with -k revert_conflict [ran] [world c30dcdb9a4] (2026-12-03T06:37:37Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k live_scans` → ✗ exit 1 · run.py: no test matches test_train with -k live_scans [ran] [world c30dcdb9a4] (2026-12-03T06:40:01Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k live_unrun` → ✗ exit 1 · run.py: no test matches test_train with -k live_unrun [ran] [world c30dcdb9a4] (2026-12-03T06:40:01Z)
- (ac 3) `python3 plugin/tests/run.py test_train -k base_red_grows` → ✗ exit 1 · run.py: no test matches test_train with -k base_red_grows [ran] [world c30dcdb9a4] (2026-12-03T06:40:01Z)
- (ac 4) `python3 plugin/tests/run.py test_lane_land -k revert_conflict` → ✗ exit 1 · run.py: no test matches test_lane_land with -k revert_conflict [ran] [world c30dcdb9a4] (2026-12-03T06:40:01Z)
## Log
- 2026-11-30T20:31:13Z created
- 2026-11-30T20:32:01Z planning pass: wrote interpretation, approach from one model call
- 2026-11-30T20:32:11Z planning pass: scope plugin/lib/sampo/lanes.py, plugin/lib/sampo/livegate.py, plugin/lib/sampo/greenref.py, plugin/lib/sampo/extras.py, plugin/lib/sampo/train.py
- 2026-11-30T20:32:14Z lane: ~/.claude/foreman.lanes/T-9056 on foreman/T-9056
- 2026-11-30T20:32:16Z focused
- 2026-11-30T20:32:16Z predicted from its closes: 38 min, 1 attempt(s)
- 2026-11-30T20:32:27Z focused
- 2026-11-30T20:41:54Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/livegate.py', 'plugin/lib/sampo/greenref.py', 'plugin/lib/sampo/extras.py', 'plugin/lib/sampo/train.py', 'plugin/lib/sampo/big.py', 'plugin/tests/test_lane_land.py', 'plugin/tests/test_train.py']
- 2026-11-30T20:41:56Z scope widened to big.py: its land's _pm_check passes files (the conflict hold is scoped on every land path, one rule); the same edit as lanes._merge_gated
- 2026-11-30T21:07:38Z blocked: Step 3 (green test_train + test_lane_land whole) cannot go green: test_train has 4 failing classes (ExcuseSitesKnownRed, CloseKnownRed x2, StandingShip) and test_lane_train 4 (map_rewrite_on_both_sides, Covered green_owner_probe, map_union_follow_up, live_land_shape_base_red). All 8 fail on base faf1db2b2f too (checked in the earlier base comparison), so they predate T-9056. C1-C4 tests and test_lane_land (125) pass; test_lanes (649), test_accept_shape, test_postmerge are green. Unblock once the 8 pre-existing reds are fixed or excused, then rerun step 3.
- 2026-12-03T06:23:12Z lane removed: ~/.claude/foreman.lanes/T-9056 (branch foreman/T-9056 kept: not merged)
- 2026-12-03T06:24:58Z unblocked
- 2026-12-03T06:29:41Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9056.builder.md
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7666 [FIX M, active, 4 steps] Live land moves trunk on a compile and 6 shape modules: run the whole-tree scan classes and the batch's affected classes, base reds forgi…
- T-5444 [FIX M, blocked, 2 steps] NOW: FIX!: land 100+ finished lanes in under 30 minutes, not days (the user, 2026-11-21:… — lesson: When a later safety net (the behind …
- T-6710 [FEATURE M, active, 8 steps] Batch: Catch it earlier (T-3974): the T-2878 t…; Catch it earlier (T-3119): the train al…; Catch it earlier (T-4029): T… — lesson: A …
- decision 2026-11-30: [confidence: 80%] [revisit: after 2026-12-14] Keep the runner's exclusive hold on lane files under 256 KB (serve.py, lanepilot.py, test_serve.py); s…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
