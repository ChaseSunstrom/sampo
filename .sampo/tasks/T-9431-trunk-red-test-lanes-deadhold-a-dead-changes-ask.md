---
id: T-9431
type: FIX
tier: S
status: done
priority: urgent
scope: [plugin/lib/sampo/train.py, plugin/tests/test_lanes.py, plugin/lib/sampo/lanes.py]
depends_on: []
source: discovered
created: 2026-12-01T12:14:23Z
updated: 2026-12-03T17:39:37Z
asked: derived
builder_model: haiku
builder_local: jarvis
base: 10d0c1a4043a538184e08270e73ab49f1c2dbf39
base_tree: aa8752d16f7da6dd6c2c87fdef29c1c464b33760
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-12-01T12:14:50Z
plan0_scope: [plugin/lib/sampo/train.py, plugin/tests/test_lanes.py, plugin/lib/sampo/lanes.py]
recoveries: [run_unfinished@2026-12-01T12:20:57Z]
run_kept: ~/.claude/foreman.lanes/T-9431
reviewed_tip: 3ea2f487a453ab1ed0451df91f600161e6da528b
ptier: small
ptier_why: claimed S
accepted_tip: 3ea2f487a453ab1ed0451df91f600161e6da528b
accepted_at: 1796128102.3
lane_stop: merged 2026-12-01T13:38:34Z
verified: strong
---
# Trunk red: test_lanes.DeadHold: a dead changes ask is named again on every land run (train.py dead_said lives in one process)
## Raw request
> Trunk red: test_lanes.DeadHold: a dead changes ask is named again on every land run (train.py dead_said lives in one process)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] test_lanes.DeadHold passes: a second land run does not name a dead changes ask it already named at the same tip — verify with `python3 plugin/tests/run.py test_lanes -k DeadHold`
- [x] the land's other hold tests stay green — verify with `python3 plugin/tests/run.py test_lanes -k Hold`
## Non-goals
## Approach (options → choice → why)
Persist a dead_ask_said=<tip> stamp on the brief (chosen: survives land processes, a new tip re-names); alternatives: a land-state file keyed by lane (more state to clean), or drop the test's second-run claim (hides the per-pass noise T-9372 set out to cut)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Persist the named state on the brief: when sort() holds a lane with DEAD_ASK_HELD, print it only if meta dead_ask_said differs from the lane tip, then stamp dead_ask_said=<tip> and save the brief; a new tip names it again
2. [x] Keep the per-run dead_said set as the in-process fast path; run test_lanes -k DeadHold and -k Hold
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes -k DeadHold` → ✗ exit 1 · Ran 2 tests in 6.3s (1 jobs, 14 at a time; slowest: DeadHold 1s; cpu 5.8 s) / FAILED (1 classes: test_lanes.DeadHold) [ran] [world c30dcdb9a4] (2026-12-01T12:14:39Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k Hold` → ✗ exit 1 · Ran 5 tests in 2.5s (2 jobs, 14 at a time; slowest: DeadHold 1s, HoldOnChangesAsked 1s; cpu 3.1 s) / FAILED (1 classes: test_lanes.DeadHold) [ran] [world c30dcdb9a4] (2026-12-01T12:14:39Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k DeadHold` → exit 0 · Ran 2 tests in 4.5s (1 jobs, 14 at a time; slowest: DeadHold 3s; cpu 2.5 s) / OK [ran] [tree 8442e6241baf] [world c30dcdb9a4] (2026-12-01T12:16:06Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k Hold` → exit 0 · Ran 5 tests in 4.7s (2 jobs, 14 at a time; slowest: DeadHold 3s, HoldOnChangesAsked 2s; cpu 3.9 s) / OK [ran] [tree 8442e6241baf] [world c30dcdb9a4] (2026-12-01T12:16:12Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k DeadHold` → exit 0 · Ran 3 tests in 3.6s (1 jobs, 14 at a time; slowest: DeadHold 2s; cpu 2.8 s) / OK [ran] [tree 2a113a32cfa1] [world c30dcdb9a4] (2026-12-01T12:19:02Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k Hold` → exit 0 · Ran 6 tests in 6.9s (2 jobs, 14 at a time; slowest: DeadHold 3s, HoldOnChangesAsked 1s; cpu 4.1 s) / OK [ran] [tree 2a113a32cfa1] [world c30dcdb9a4] (2026-12-01T12:19:10Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k DeadHold` → exit 0 · Ran 3 tests in 3.2s (1 jobs, 14 at a time; slowest: DeadHold 2s; cpu 2.6 s) / OK [ran] [tree 2a113a32cfa1] [world c30dcdb9a4] (2026-12-01T12:21:27Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k Hold` → exit 0 · Ran 6 tests in 3.4s (2 jobs, 14 at a time; slowest: DeadHold 2s, HoldOnChangesAsked 1s; cpu 3.9 s) / OK [ran] [tree 2a113a32cfa1] [world c30dcdb9a4] (2026-12-01T12:21:32Z)
- (ac 1) `cd ~/.claude/foreman.lanes/T-9431 && env FOREMAN_NO_TEST_CACHE=1 timeout 300 python3 plugin/tests/run.py test_lanes -k DeadHold 2>&1 | tail -4` → exit 0 · OK / Shell cwd was reset to ~/.claude/foreman [ran] [tree 8b32f444761e] [world c30dcdb9a4] (2026-12-01T12:26:12Z)
- (ac 2) `cd ~/.claude/foreman.lanes/T-9431 && env FOREMAN_NO_TEST_CACHE=1 timeout 400 python3 plugin/tests/run.py test_lanes -k Hold 2>&1 | tail -3` → exit 0 · OK / Shell cwd was reset to ~/.claude/foreman [ran] [tree 8b32f444761e] [world c30dcdb9a4] (2026-12-01T12:26:25Z)
- `python3 plugin/tests/run.py test_lanes -k DeadHold` → ✗ exit 1 · Ran 3 tests in 6.5s (1 jobs, 14 at a time; slowest: DeadHold 2s; cpu 5.9 s) / FAILED (1 classes: test_lanes.DeadHold) (start tree + this task's tests) [ran] [tree 8b32f444761e] [world c30dcdb9a4] (2026-12-01T12:26:38Z)
- `python3 plugin/tests/run.py test_lanes -k DeadHold` → exit 0 · Ran 3 tests in 2.8s (1 jobs, 14 at a time; slowest: DeadHold 2s; cpu 2.3 s) / OK [ran] [tree 8b32f444761e] [world c30dcdb9a4] (2026-12-01T12:26:38Z)
- (audit intent) `read the task (trunk red test_lanes.DeadHold) against the lane diff: named_dead in _land_trains, both hold sites and the two DeadHold tests` → a dead changes ask is named once per lane tip across land runs and again at a new tip, which is what the failing class asserts; DeadHold 3 OK, Hold 6 OK, proved red on the start tree [tree 8b32f444761e] (2026-12-01T12:28:19Z)
- (audit edge) `probed the stamp's write path: a concurrent writer, a busy project lock, a nested take, an unwritable brief` → the stamp goes on a fresh read under c.lock(timeout 5) so a newer write is never undone; LockTimeout and OSError only skip the stamp with a stderr line, the land goes on [tree 8b32f444761e] (2026-12-01T12:28:19Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k DeadHold` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T12:26:38Z [ran] [tree 8b32f444761e] [world c30dcdb9a4] (2026-12-01T13:39:04Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k Hold` → exit 0 · Ran 6 tests in 8.6s (2 jobs, 14 at a time; slowest: DeadHold 5s, HoldOnChangesAsked 4s; cpu 4.8 s) / OK [ran] [tree 8b32f444761e] [world c30dcdb9a4] (2026-12-01T13:39:04Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3ea2f487a4)` → as recorded before the merge, after lane tip 3ea2f487a4 [tree 8b32f444761e] (2026-12-01T13:39:04Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3ea2f487a4)` → as recorded before the merge, after lane tip 3ea2f487a4 [tree 8b32f444761e] (2026-12-01T13:39:04Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3ea2f487a4)` → as recorded before the merge, after lane tip 3ea2f487a4 [tree 8b32f444761e] (2026-12-01T13:39:04Z)
## Log
- 2026-12-01T12:14:23Z created
- 2026-12-01T12:14:28Z set priority=urgent
- 2026-12-01T12:14:48Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9431.builder.md
- 2026-12-01T12:14:48Z lane: ~/.claude/foreman.lanes/T-9431 on foreman/T-9431
- 2026-12-01T12:14:50Z focused
- 2026-12-01T12:14:50Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-12-01T12:15:00Z focused
- 2026-12-01T13:38:34Z merged foreman/T-9431 in merge train
- 2026-12-01T13:39:16Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-12-01T13:39:25Z done
- 2026-12-01T13:39:25Z land: close commit pending
- 2026-12-01T14:04:15Z committed 33cc4f5bbd (1 file)
- 2026-12-01T14:04:17Z land: close committed
- 2026-12-01T14:04:18Z lane removed: ~/.claude/foreman.lanes/T-9431
- 2026-12-03T17:39:37Z includes T-9399: Review findings left on T-9372 after its fix rounds
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6710 [FEATURE M, active, 8 steps] Batch: Catch it earlier (T-3974): the T-2878 t…; Catch it earlier (T-3119): the train al…; Catch it earlier (T-4029): T… — lesson: A …
- T-7666 [FIX M, active, 4 steps] Live land moves trunk on a compile and 6 shape modules: run the whole-tree scan classes and the batch's affected classes, base reds forgi…
- T-5796 [FIX S, active, 1 steps] Trunk shape reds after the night trains: alias shims (fmpulse, fmtargets, fmdeadfeatures, fmpilotsig), unclassified env names (LANE_PILOT…
- decision 2026-11-27: ExcuseSitesKnownRed allow-lists _land_trains and retry_left
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Files touched
- plugin/lib/sampo/train.py
- plugin/tests/test_lanes.py
