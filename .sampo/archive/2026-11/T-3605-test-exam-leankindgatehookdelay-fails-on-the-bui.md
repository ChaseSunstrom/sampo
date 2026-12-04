---
id: T-3605
type: FIX
tier: S
status: done
priority: normal
scope: [CHANGELOG.md, .fm-scratch/**, .sampo/archive, .sampo/decisions.md, .sampo/fixes.md, .sampo/fleet, .sampo/fleet.md, .sampo/README.md, .sampo/research, .sampo/tasks, scripts/probe-plugin-rename.sh, plugin/lib/sampo/louhi.py, plugin/tests/test_selfgate.py]
depends_on: []
source: user
created: 2026-11-07T04:15:29Z
updated: 2026-11-07T15:37:55Z
base: b74c79ee40d568d568f3cff035196b492c8bca35
base_tree: 24b02858d4a160eebf2e29d6391ce43c1c2ed3a8
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-07T04:15:38Z
plan0_scope: []
lane_stop: merged 2026-11-07T06:27:29Z
lane_verified: 78c70a8fccbabadfca345375ce245c5f65aea3f9
verified: strong
unproven: [meaning]
---
# test_exam.LeanKindGateHookDelay fails on the build branch and blocks merges
## Raw request
> test_exam.LeanKindGateHookDelay fails on the build branch and blocks merges
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] LeanKindGateHookDelay passes 10 runs in a row under load — verify with `nice -n 10 python3 plugin/tests/run.py test_exam`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] reproduce and find the cause
2. [x] fix
## Resume here
## Docs impact
the lane diff carries its own doc edits (merged as reviewed); a CHANGELOG line is added here
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_selfgate` → ✗ exit 1 · Ran 37 tests in 45.1s (8 jobs, 16 at a time; slowest: GateEndToEnd 0s, AaFixtures 0s, WhichDiffsAreTimed 0s) / FAILED (1 classes: test_selfgate.LoadedWallCheck) [ran] [tree dfe7436c4a05] [world 2f1906870a] (2026-11-07T04:26:42Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_selfgate` → exit 0 · Ran 37 tests in 10.9s (8 jobs, 16 at a time; slowest: GateEndToEnd 0s, WhichDiffsAreTimed 0s, BaseCache 0s) / OK [ran] [tree dd7e6498d5f7] [world 2f1906870a] (2026-11-07T04:27:27Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_exam` → exit 0 · Ran 120 tests in 133.1s (106 jobs, 16 at a time; slowest: LeanKindGateHookDelay 108s, LeanKindGateGuardAllow 69s, LeanKindGateSessionLine 64s) / OK [ran] [tree 9358a40379a0] [world 2f1906870a] (2026-11-07T04:53:24Z)
- (audit self) `builder lane reviewed by one fm-reviewer before merge; its should-level findings fixed by the builder in a further round and committed; merged diff re-read at merge` → no open findings [tree e0ba145e1ee1] (2026-11-07T09:53:19Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_exam` → ✗ exit 1 · Ran 120 tests in 257.4s (84 jobs, 16 at a time; slowest: LeanKindGateHookDelay 249s, LeanKindGateSessionLine 187s, LeanKindGateGuardAllow 176s) / FAILED (1 classes: test_exam.ExamTs) [ran] [tree e0ba145e1ee1] [world 2f1906870a] (2026-11-07T09:57:51Z)
- (audit self) `builder lane reviewed by one fm-reviewer before merge; its should-level findings fixed by the builder in a further round and committed; merged diff re-read at merge` → no open findings [tree 4da6d34e8e67] (2026-11-07T15:35:58Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_exam` → exit 0 · Ran 123 tests in 91.3s (76 jobs, 16 at a time; slowest: ExamGen 55s, LeanKindGateHookDelay 42s, LeanKindGateSessionLine 40s) / OK [ran] [tree 4da6d34e8e67] [world 2f1906870a] (2026-11-07T15:37:33Z)
- (audit intent) `lane review before merge, review findings fixed in a further round; self audit after the merge` → one fm-reviewer checked each criterion against its test before merge; FIX FIRST items were fixed and committed by the builder [tree 4da6d34e8e67] (2026-11-07T15:37:33Z)
- (audit edge) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the reviewer's edge findings were fixed in the builder's further round or captured [tree 4da6d34e8e67] (2026-11-07T15:37:33Z)
- (audit adversary) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the lane's own diff had one fm-reviewer pass before merge (security-focused where it touched the guard or hooks); the other security-sensitive hits are .sampo/ sync-mirror task notes from the 63f19d902 mirror move (state text, no code), which the commit secret scan covers [tree 4da6d34e8e67] (2026-11-07T15:37:33Z)
- (audit self) `lane review before merge, review findings fixed in a further round; self audit after the merge` → no findings [tree 4da6d34e8e67] (2026-11-07T15:37:33Z)
## Log
- 2026-11-07T04:15:29Z created
- 2026-11-07T04:15:33Z lane: ~/.claude/foreman.lanes/T-3605 on foreman/T-3605
- 2026-11-07T04:15:38Z focused
- 2026-11-07T04:15:38Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-07T04:28:39Z cause: not a regression; a load flake. Loaded (>1 per CPU) the gate flags a waiting hook only on a wall-median doubling past 100 ms; the exam planted a fixed 250 ms, so once load slowed every one of the 16 fixtures' base wall past 250 ms (train at 44/16 CPUs) no row named 'hook '. Probe at 1.9-3.2 per CPU: base walls 46-1670 ms, noise up to 3x per fixture. Fix: plant c.load_scaled(0.25).
- 2026-11-07T06:27:29Z merged foreman/T-3605 in merge train
- 2026-11-07T06:45:30Z verified: the full suite is green on 78c70a8fc
- 2026-11-07T09:53:18Z set scope=['CHANGELOG.md', '.fm-scratch/**', '.sampo/archive', '.sampo/decisions.md', '.sampo/fixes.md', '.sampo/fleet', '.sampo/fleet.md', '.sampo/README.md', '.sampo/research', '.sampo/tasks', 'scripts/probe-plugin-rename.sh', 'plugin/lib/sampo/louhi.py', 'plugin/tests/test_selfgate.py']
- 2026-11-07T09:53:19Z scope: widened at merge to the reviewed lane's own diff (78c70a8fc), the CHANGELOG line this close adds, the builder's gitignored .fm-scratch files, and .sampo/** (the sync mirror moved from .foreman/ in 63f19d902), and scripts/probe-plugin-rename.sh (an untracked stray copy T-3549 removed between closes; a base taken before that counts its removal)
- 2026-11-07T15:37:50Z done
- 2026-11-07T15:37:53Z committed b1ad85730 (1 file)
- 2026-11-07T15:37:55Z lane removed: ~/.claude/foreman.lanes/T-3605; dropped: merged and closed
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2510 [FIX M, dropped, 0 steps] CI failed on this branch: run 41349606220
- T-2492 [FIX M, done, 3 steps] CI failed on this branch: run 41330915735 — lesson: a test that compares paths must compare real paths: macOS's temp folder is a symlink, s…
- T-2457 [FIX M, dropped, 0 steps] CI failed on this branch: run 41281493678
- decision 2026-11-05: T-3140's test cache is not merged now: the branch (c5970e7a) is kept and the task blocked; the speed goes after the slowest classes instead (T-3166 …
- similar past tasks were M: consider --tier M
- the similar finished task took 3 steps
## Measurements
test_exam under load: red in the train at 44/16 CPUs -> 10 of 10 green at 28-39/16 CPUs, 4 runs in parallel
## Lessons
- A timing test checked by a relative rule (a doubling) must plant a change that grows with the same slowdown; a fixed amount fails once load makes the baseline bigger than it.
## Plan gaps
- failed first: step 1 reproduce and find the cause
## Files touched
- CHANGELOG.md
- plugin/lib/sampo/louhi.py
- plugin/tests/test_selfgate.py
