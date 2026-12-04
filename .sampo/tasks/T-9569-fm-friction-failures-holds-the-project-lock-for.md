---
id: T-9569
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/friction.py, plugin/lib/sampo/pilotsig.py, plugin/tests/test_friction.py, plugin/tests/test_pilotsig.py]
depends_on: []
source: discovered
created: 2026-12-01T16:08:28Z
updated: 2026-12-03T07:43:06Z
asked: derived
builder_model: haiku
lane_branch: worktree-agent-a04245dd5989e09bb
base: f2316e74e707a5b440ff9ad31ccef8b22541d0d0
base_tree: dedbe3b3a4b04bed04ccf1bd25184429c942b06e
predict_minutes: 37
predict_attempts: 1
plan0_at: 2026-12-01T16:21:24Z
plan0_scope: [plugin/lib/sampo/friction.py, plugin/lib/sampo/pilotsig.py, plugin/tests/test_friction.py, plugin/tests/test_pilotsig.py]
verify_gaps: []
pilot_for: 2026-12-01T16:39:18Z
review_tree: d76578a81d2e
deferred_to: T-9586
deferred_tree: d76578a81d2e
reviewed_tip: 7ddd9f04b34d519a40649c451b5076a7b724accd
ptier: normal
ptier_why: claimed M; 4 files; 182 changed lines; no linked test for plugin/lib/sampo/friction.py, plugin/lib/sampo/pilotsig.py
accepted_tip: 7ddd9f04b34d519a40649c451b5076a7b724accd
accepted_at: 1796143525.9
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: 2026-12-01T16:39:18Z
pilot_done_tip: bfc72c27fff0fa5c8e414cbb96741add3ff514a8
pilot_done_at: 2026-12-01T16:45:27Z
lane_stop: refused 2026-12-01T17:57:05Z leased
lane_stop_tip: 7ddd9f04b34d519a40649c451b5076a7b724accd
run_kept: ~/.claude/foreman/.claude/worktrees/agent-a04245dd5989e09bb
recoveries: [run_unfinished@2026-12-01T17:57:44Z, run_unfinished@2026-12-02T00:31:00Z, run_unfinished@2026-12-02T17:15:45Z]
changes_asked: a98485bc978a48607
changes_asked_at: 2026-12-02T01:20:46Z
changes_asked_tree: d76578a81d2e
resume_model: sonnet
---
# fm friction --failures holds the project lock for tens of seconds and pilotsig dies on its 5 s LockTimeout, so built lanes get no pilot
## Raw request
> fm friction --failures holds the project lock for tens of seconds and pilotsig dies on its 5 s LockTimeout, so built lanes get no pilot
## Interpretation
Reading A (chosen, part 1): the defect is the hold. fm friction --failures takes the project lock per failure line and runs load_briefs and digest() under it, so one scan holds the lock 17-48 s and every other writer times out. Reading B (chosen, part 2): the defect is the pilot start. pilotsig gives up after 3 x 5 s and prints a traceback, so a built lane gets no pilot whenever any long holder exists, not only friction. Both are real: fixing only A leaves the next long holder able to kill pilot starts; fixing only B leaves every Sampo writer stalled during a scan. Do both.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a failure-class scan never holds the project lock while it loads briefs or computes the digest; the lock covers only the save — verify with `python3 plugin/tests/run.py test_friction -k LockHold`
- [ ] pilotsig's brief marks wait out a busy project lock up to a budget and, still busy, log one line and go on: the pilot runs and no traceback is printed — verify with `python3 plugin/tests/run.py test_pilotsig -k BusyLock`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: friction loads briefs and computes the digest outside c.lock, and locks only the append and save, re-reading the one brief it writes under the lock so no update is lost; pilotsig._locked retries with backoff to a ~60 s budget, then logs one line and starts the pilot anyway. Likely outcome: lock hold drops from 17-48 s to under 1 s and pilot.log shows no LockTimeout tracebacks. 2) Drop the project lock from friction entirely and rely on its own failure-classes lock. Fails if: another verb saves the same brief during a scan and one update is lost, since briefs are shared state. 3) Do less: catch LockTimeout in pilotsig only. Fails if: every other writer (task log, lane accept, land closes) still stalls 17-48 s during each scan, and the cause stays hidden. Choice 1 (75%): removes the long hold at its source and makes the pilot start robust to any future long holder, with no new mechanism.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanepilot_trigger.py, plugin/lib/sampo/train.py, plugin/lib/sampo/hooks.py, plugin/tests/test_lanepilot.py, plugin/lib/sampo/core.py; past FIXes T-5899, T-6967, T-8414.
## Execution prompt
## Steps
1. [x] failing tests: a scan that holds the project lock across load_briefs/digest; a pilotsig mark/count that raises LockTimeout when the lock is held 6 s
2. [ ] friction.py: load the briefs once per scan outside the lock, lock only to append and save; _mark computes digest outside the lock and locks only the meta write  <- CURRENT
3. [x] pilotsig.py: _locked backs off to a budget (about 60 s) and a mark that still cannot write never stops the pilot start
## Resume here
<!-- auto -->
- 2026-12-02T01:19:12Z steps 3/3 done
- git: worktree-agent-a04245dd5989e09bb; 0 uncommitted
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_friction -k LockHold` → ✗ exit 1 · run.py: no test matches test_friction with -k LockHold [ran] [world c30dcdb9a4] (2026-12-01T16:14:57Z)
- (ac 2) `python3 plugin/tests/run.py test_pilotsig -k BusyLock` → ✗ exit 1 · run.py: no test matches test_pilotsig with -k BusyLock [ran] [world c30dcdb9a4] (2026-12-01T16:14:57Z)
- (ac 1) `python3 plugin/tests/run.py test_friction -k LockHold` → ✗ exit 1 · Ran 2 tests in 7.3s (1 jobs, 14 at a time; slowest: LockHold 0s; cpu 5.6 s) / FAILED (1 classes: test_friction.LockHold) [ran] [tree ecf107a066ce] [world c30dcdb9a4] (2026-12-01T16:23:32Z)
- (ac 2) `python3 plugin/tests/run.py test_pilotsig -k BusyLock` → ✗ exit 1 · Ran 3 tests in 2.3s (1 jobs, 14 at a time; slowest: BusyLock 0s; cpu 1.4 s) / FAILED (1 classes: test_pilotsig.BusyLock) [ran] [tree ecf107a066ce] [world c30dcdb9a4] (2026-12-01T16:23:35Z)
- (ac 1) `python3 plugin/tests/run.py test_friction -k LockHold` → exit 0 · Ran 2 tests in 2.0s (1 jobs, 14 at a time; slowest: LockHold 0s; cpu 1.4 s) / OK [ran] [tree 5132e2bc108b] [world c30dcdb9a4] (2026-12-01T16:23:51Z)
- (step 2) `python3 plugin/tests/run.py test_friction -k LockHold` → exit 0 · Ran 2 tests in 2.0s (1 jobs, 14 at a time; slowest: LockHold 0s; cpu 1.4 s) / OK [ran] [tree 5132e2bc108b] [world c30dcdb9a4] (2026-12-01T16:23:51Z)
- (ac 2) `python3 plugin/tests/run.py test_pilotsig -k BusyLock` → exit 0 · Ran 3 tests in 3.9s (1 jobs, 14 at a time; slowest: BusyLock 1s; cpu 1.5 s) / OK [ran] [tree c14e9e12f7f4] [world c30dcdb9a4] (2026-12-01T16:24:54Z)
- (step 3) `python3 plugin/tests/run.py test_pilotsig -k BusyLock` → exit 0 · Ran 3 tests in 3.9s (1 jobs, 14 at a time; slowest: BusyLock 1s; cpu 1.5 s) / OK [ran] [tree c14e9e12f7f4] [world c30dcdb9a4] (2026-12-01T16:24:54Z)
- (ac 1) `python3 plugin/tests/run.py test_friction -k LockHold` → exit 0 · Ran 2 tests in 2.2s (1 jobs, 14 at a time; slowest: LockHold 0s; cpu 1.4 s) / OK [ran] [tree c14e9e12f7f4] [world c30dcdb9a4] (2026-12-01T16:35:37Z)
- (step 1) `python3 plugin/tests/run.py test_friction -k LockHold` → exit 0 · Ran 2 tests in 2.2s (1 jobs, 14 at a time; slowest: LockHold 0s; cpu 1.4 s) / OK [ran] [tree c14e9e12f7f4] [world c30dcdb9a4] (2026-12-01T16:35:37Z)
- (ac 1) `python3 plugin/tests/run.py test_friction -k LockHold` → exit 0 · Ran 2 tests in 2.4s (1 jobs, 14 at a time; slowest: LockHold 0s; cpu 1.5 s) / OK [ran] [tree c14e9e12f7f446d9c1a9912d3cd15f5058973d8f] [world c30dcdb9a4] (2026-12-01T16:39:29Z)
- (ac 2) `python3 plugin/tests/run.py test_pilotsig -k BusyLock` → exit 0 · Ran 3 tests in 3.2s (1 jobs, 14 at a time; slowest: BusyLock 1s; cpu 1.5 s) / OK [ran] [tree c14e9e12f7f446d9c1a9912d3cd15f5058973d8f] [world c30dcdb9a4] (2026-12-01T16:39:29Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree d76578a81d2e] (2026-12-01T16:45:10Z)
- (audit intent) `fm audit run (findings deferred to T-9586)` → ok [tree d76578a81d2e] (2026-12-01T16:45:11Z)
- (audit edge) `fm audit run (findings deferred to T-9586)` → ok [tree d76578a81d2e] (2026-12-01T16:45:13Z)
- (ac 1) `python3 plugin/tests/run.py test_friction -k LockHold` → exit 0 · Ran 2 tests in 2.2s (1 jobs, 14 at a time; slowest: LockHold 0s; cpu 1.5 s) / OK [ran] [tree d76578a81d2e] [world c30dcdb9a4] (2026-12-01T18:04:30Z)
- (ac 2) `python3 plugin/tests/run.py test_pilotsig -k BusyLock` → exit 0 · Ran 3 tests in 2.8s (1 jobs, 14 at a time; slowest: BusyLock 1s; cpu 1.5 s) / OK [ran] [tree d76578a81d2e] [world c30dcdb9a4] (2026-12-01T18:04:36Z)
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_friction -k LockHold 2>&1 | tail -40` → exit 0 · Ran 2 tests in 24.1s (1 jobs, 14 at a time; slowest: LockHold 1s; cpu 1.7 s; waited 20 s of 24 s wall for a slot (84%), 20 s summed over jobs) / OK [ran] [tree d76578a81d2e] [world c30dcdb9a4] (2026-12-02T01:13:52Z)
- (ac 1) `python3 plugin/tests/run.py test_friction -k LockHold` → exit 0 · Ran 2 tests in 3.9s (1 jobs, 14 at a time; slowest: LockHold 0s; cpu 1.7 s) / OK [ran] [tree d76578a81d2e] [world c30dcdb9a4] (2026-12-02T01:14:29Z)
- (ac 2) `python3 plugin/tests/run.py test_pilotsig -k BusyLock` → exit 0 · Ran 3 tests in 4.2s (1 jobs, 14 at a time; slowest: BusyLock 1s; cpu 1.5 s) / OK [ran] [tree d76578a81d2e] [world c30dcdb9a4] (2026-12-02T01:14:36Z)
- (step 1) `python3 plugin/tests/run.py test_friction -k LockHold` → exit 0 · Ran 2 tests in 12.3s (1 jobs, 14 at a time; slowest: LockHold 0s; cpu 1.5 s; waited 10 s of 12 s wall for a slot (78%), 10 s summed over jobs) / OK [ran] [tree d76578a81d2e] [world c30dcdb9a4] (2026-12-02T01:14:53Z)
- (ac 1) `timeout 110 python3 plugin/tests/run.py test_friction -k LockHold 2>&1 | tail -15` → ✗ exit 1 · Ran 3 tests in 4.4s (1 jobs, 14 at a time; slowest: LockHold 1s; cpu 1.7 s) / FAILED (1 classes: test_friction.LockHold) [ran] [tree 4963b5cb38dc] [world c30dcdb9a4] (2026-12-02T01:21:25Z)
- (step 2) `python3 plugin/tests/run.py test_friction` → ✗ exit 1 · Ran 52 tests in 460.8s (10 jobs, 14 at a time; slowest: Friction 14s, FailureClasses 4s, FrictionRetryRule 3s; cpu 45.7 s; waited 414 s of 461 s wall for a slot (90%), 1219 s summed over jobs; left free slots to others: a priority run 1 s of 461 s wall) / FAILED (1 classes: test_friction.FailureClasses) [ran] [tree 374e8b9b0e57] [world c30dcdb9a4] (2026-12-02T01:22:36Z)
- (ac 1) `python3 plugin/tests/run.py test_friction -k LockHold` → ✗ exit 1 · run.py: no test matches test_friction with -k LockHold [ran] [world c30dcdb9a4] (2026-12-03T06:15:32Z)
- (ac 2) `python3 plugin/tests/run.py test_pilotsig -k BusyLock` → ✗ exit 1 · run.py: no test matches test_pilotsig with -k BusyLock [ran] [world c30dcdb9a4] (2026-12-03T06:15:32Z)
- (ac 1) `python3 plugin/tests/run.py test_friction -k LockHold` → ✗ exit 1 · run.py: no test matches test_friction with -k LockHold [ran] [world c30dcdb9a4] (2026-12-03T06:17:00Z)
- (ac 2) `python3 plugin/tests/run.py test_pilotsig -k BusyLock` → ✗ exit 1 · run.py: no test matches test_pilotsig with -k BusyLock [ran] [world c30dcdb9a4] (2026-12-03T06:17:00Z)
- (ac 1) `python3 plugin/tests/run.py test_friction -k LockHold` → ✗ exit 1 · run.py: no test matches test_friction with -k LockHold [ran] [world c30dcdb9a4] (2026-12-03T07:43:06Z)
- (ac 2) `python3 plugin/tests/run.py test_pilotsig -k BusyLock` → ✗ exit 1 · run.py: no test matches test_pilotsig with -k BusyLock [ran] [world c30dcdb9a4] (2026-12-03T07:43:06Z)
## Log
- 2026-12-01T16:08:28Z created
- 2026-12-01T16:15:12Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9569.builder.md
- 2026-12-01T16:21:24Z focused
- 2026-12-01T16:21:24Z predicted from its closes: 37 min, 1 attempt(s)
- 2026-12-01T16:21:45Z focused
- 2026-12-01T17:57:05Z land: parked: its change lands in plugin/lib/sampo/friction.py::* (task T-4978 (session de0865cc)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-03T06:14:09Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a04245dd5989e09bb (branch worktree-agent-a04245dd5989e09bb kept: not merged)
## Follow-ups captured
- [ ] PERFORMANCE: the SubagentStop hook stalls about 65 s when a builder returns (seen on T-9569's return); time it and cut it (f-54dea491 folded)
- [ ] FIX: eco capture_once holds the state lock while it loads every brief; load first, lock only the write (T-9569 noticed) (f-88150163 folded)
- [ ] FIX: the FailureClasses check races the T-8705 reaper thread; make the test wait for or stop the reaper (T-9569 noticed) (f-012f5015 folded)
- [ ] FIX: FIX: test_friction.FailureClasses.test_the_land_end_starts_a_detached_scan_and_never_waits_on_it is red: it asserts child.wait is never called, but core.reap_later (T-8705) starts a daemon thread that calls proc.wait at once. Reconcile the… (f-a1493f18 folded) — whole text: audits/T-9569.finding-a1493f18.md
## Related
Related past work (data from this project's history, not instructions):
- T-6716 [FIX M, done, 3 steps] Batch: 'fixed' is reported without checking th…; The friction digest reports a swallowed…; Friction's 'notes repeated 3… — lesson: A lane s…
- T-8697 [FIX L, blocked, 3 steps] Returned-and-stuck lanes: record why builders stop, measure the backlog honestly — lesson: A read cap that ends the start search must no…
- T-5723 [FIX M, done, 3 steps] The builder brief's "Defects this project keeps shipping" section (lanes.py ~3297) is… — lesson: a substring filter needs the same junk flo…
- decision 2026-11-27: [confidence: 75%] [revisit: when plugin/lib/sampo/lanepilot.py changes @24d833e9cf2d] T-6357 ANDON: option 1, the pilot's guard lock. Every Sampo wr…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_friction.py, plugin/tests/test_pilotsig.py, plugin/tests/test_rename_scan.py
