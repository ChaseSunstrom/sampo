---
id: T-2933
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/doctor.py, plugin/tests/test_doctor.py, plugin/tests/test_perf_cost.py, CHANGELOG.md, .fm-scratch/**, .sampo/archive, .sampo/decisions.md, .sampo/fixes.md, .sampo/fleet, .sampo/fleet.md, .sampo/README.md, .sampo/research, .sampo/tasks, scripts/probe-plugin-rename.sh]
depends_on: []
source: discovered
created: 2026-11-04T08:30:24Z
updated: 2026-11-08T17:52:17Z
trigger: did-not-hold
trigger_key: d9b7abe3c2d7a06d
base: 594e3403aaf7e5d4ca1a3a48c6acff56625f350f
base_tree: 82097f790409983e47cb4e6e8eec9beeb04c5edb
predict_minutes: 2
predict_attempts: 1
plan0_at: 2026-11-06T09:32:35Z
plan0_scope: [plugin/lib/sampo/doctor.py, plugin/tests/test_doctor.py, CHANGELOG.md]
builder_returned: 2026-11-06T09:59:27Z
lane_stop: merged 2026-11-07T13:50:53Z
verified: strong
unproven: [meaning]
---
# fm doctor's hook SLO judges PreToolUse runs taken under 0.5 load per CPU, where the hooks' own speed shows, not runs up to 1.5 that measure the machine
## Raw request
> Fix did not hold: T-2798
> did-not-hold T-2798 e8e5d23829be
> (the failure fm doctor fail hook slo: pretooluse p0 0 ms over the last 0 runs > the 0 ms slo (bench_hooks' budget); over since 0.0.0… hit 2026-11-04 after T-2798 closed: read T-2798's evidence for what it missed and fix the cause, not the symptom)
## Interpretation
T-2798 filtered at LOAD_BAR (1.5/CPU, the lane-start bar), which still lets runs at 0.5-1.5 in, where p95 is 174-269 ms vs 150 SLO; and counted load-less events as calm. Fix: a calm bar SLO_LOAD=0.5 for the SLO row only; unknown load is not calm.
## Assumptions (confidence)
## Acceptance criteria
- [x] check_hook_slo counts only hook_ms runs with load under SLO_LOAD = 0.5 per CPU (measured 2026-11-05 over 7,420 runs: p95 103 ms under 0.25, 121 ms at 0.25-0.5, 174-269 ms at 0.5-1.5, against the 150 ms SLO), says how many it left out and why, and with fewer than 20 such runs reports 'not judged' as a pass; LOAD_BAR's other uses are unchanged — verify with `python3 plugin/tests/run.py test_doctor`
## Non-goals
## Approach (options → choice → why)
Add doctor.SLO_LOAD=0.5; judge only events with recorded load <= it; reword row; under 20 calm samples PASS 'not judged'. Hooks already record load. Rejected: lowering core.LOAD_BAR (other uses).
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing test: 200 runs at load 0.3 under budget and 200 at load 1.2 over it pass; 200 at load 0.3 over budget warn
2. [x] SLO_LOAD in doctor.check_hook_slo
## Resume here
## Docs impact
the lane diff carries its own doc edits (merged as reviewed); a CHANGELOG line is added here
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_perf_cost.HookSlo` → exit 0 · Ran 4 tests in 186.9s (1 jobs, 16 at a time; slowest: HookSlo 1s) / OK [ran] [tree bae70221342e] [world 2f1906870a] (2026-11-06T09:36:46Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_doctor test_left_out test_models test_perf_cost test_rename_scan && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 174 tests across 6 files. [15.19s] [ran] [tree bae70221342e] [world 2f1906870a] (2026-11-06T09:42:24Z)
- (step 1) `python3 plugin/tests/run.py test_perf_cost.HookSlo` → exit 0 · Ran 4 tests in 12.3s (1 jobs, 16 at a time; slowest: HookSlo 0s) / OK [ran] [tree 698321386936] [world 2f1906870a] (2026-11-06T09:57:11Z)
- (audit self) `builder lane reviewed by one fm-reviewer before merge; its should-level findings fixed by the builder in a further round and committed; merged diff re-read at merge` → no open findings [tree 63a9e9259980] (2026-11-07T13:52:40Z)
- `python3 plugin/tests/run.py test_perf_cost` → ✗ exit 1 · ^^^^^^^^^^^^^^^^ / AttributeError: module 'sampo.core' has no attribute 'load_factor' (start tree + this task's tests) [ran] [tree 63a9e9259980] [world 2f1906870a] (2026-11-07T13:52:47Z)
- `python3 plugin/tests/run.py test_perf_cost` → exit 0 · Ran 18 tests in 1.4s (8 jobs, 16 at a time; slowest: StepCompact 1s, DegradeOnPace 1s, ModelLog 0s) / OK [ran] [tree 63a9e9259980] [world 2f1906870a] (2026-11-07T13:52:47Z)
- (ac 1) `python3 plugin/tests/run.py test_doctor` → exit 0 · Ran 127 tests in 4.9s (47 jobs, 16 at a time; slowest: ViewsRepair 4s, LockProbe 2s, Command 2s) / OK [ran] [tree 63a9e9259980] [world 2f1906870a] (2026-11-07T13:52:55Z)
- (step 2) `python3 plugin/tests/run.py test_doctor` → exit 0 · Ran 127 tests in 4.9s (47 jobs, 16 at a time; slowest: ViewsRepair 4s, LockProbe 2s, Command 2s) / OK [ran] [tree 63a9e9259980] [world 2f1906870a] (2026-11-07T13:52:55Z)
- (audit intent) `lane review before merge, review findings fixed in a further round; self audit after the merge` → one fm-reviewer checked each criterion against its test before merge; FIX FIRST items were fixed and committed by the builder [tree 63a9e9259980] (2026-11-07T13:52:55Z)
- (audit edge) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the reviewer's edge findings were fixed in the builder's further round or captured [tree 63a9e9259980] (2026-11-07T13:52:55Z)
- (audit adversary) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the lane's own diff had one fm-reviewer pass before merge (security-focused where it touched the guard or hooks); the other security-sensitive hits are .sampo/ sync-mirror task notes from the 63f19d902 mirror move (state text, no code), which the commit secret scan covers [tree 63a9e9259980] (2026-11-07T13:52:55Z)
- (audit self) `lane review before merge, review findings fixed in a further round; self audit after the merge` → no findings [tree 63a9e9259980] (2026-11-07T13:52:55Z)
## Log
- 2026-11-04T08:30:24Z created
- 2026-11-05T03:48:23Z planned from capture
- 2026-11-05T03:48:23Z set approved=True
- 2026-11-05T03:48:24Z set scope=['plugin/lib/sampo/doctor.py', 'plugin/tests/test_doctor.py', 'CHANGELOG.md']
- 2026-11-05T03:48:24Z blocked: approved; waits for a builder slot (or the main thread after T-3131 closes)
- 2026-11-06T03:53:24Z unblocked
- 2026-11-06T09:32:25Z focused
- 2026-11-06T09:32:35Z predicted from its closes: 2 min, 1 attempt(s)
- 2026-11-06T09:33:37Z set scope=['plugin/lib/sampo/doctor.py', 'plugin/tests/test_doctor.py', 'plugin/tests/test_perf_cost.py', 'CHANGELOG.md']
- 2026-11-07T13:50:53Z merged worktree-agent-adaffb74a41ffae35 in merge train
- 2026-11-07T13:52:39Z set scope=['plugin/lib/sampo/doctor.py', 'plugin/tests/test_doctor.py', 'plugin/tests/test_perf_cost.py', 'CHANGELOG.md', '.fm-scratch/**', '.sampo/archive', '.sampo/decisions.md', '.sampo/fixes.md', '.sampo/fleet', '.sampo/fleet.md', '.sampo/README.md', '.sampo/research', '.sampo/tasks', 'scripts/probe-plugin-rename.sh']
- 2026-11-07T13:52:40Z scope: widened at merge to the reviewed lane's own diff (49be1e2a4), the CHANGELOG line this close adds, the builder's gitignored .fm-scratch files, and .sampo/** (the sync mirror moved from .foreman/ in 63f19d902), and scripts/probe-plugin-rename.sh (an untracked stray copy T-3549 removed between closes; a base taken before that counts its removal)
- 2026-11-07T13:53:12Z done
- 2026-11-07T13:53:14Z committed 45987510c (1 file)
- 2026-11-08T17:52:17Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-adaffb74a41ffae35
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2798 [FIX M, done, 2 steps] fm doctor's hook SLO judges only PreToolUse runs taken at normal host load: each hook_ms event records load per CPU, and runs above LOAD_BA…
- T-2763 [CLEAN S, done, 2 steps] fm friction's slow-gates line names machine load instead of reporting it as a regression: check_run records the load per core, a gate slo…
- T-3297 [PERFORMANCE L, done, 4 steps] PERF part 1: one slot pool for every test run on the machine, a fork server for the tests' fm calls, a perf bench, and a builder ce…
- decision 2026-10-30: [cites: the user's steer 2026-10-30 (seventh): STANDING INTENT] [check: pending T-2191] The user's standing intent (on top of every earlier steer, u…
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_doctor.py
## Preflight
Changed in scope since this was planned (2026-11-04): CHANGELOG.md, plugin/lib/sampo/doctor.py, plugin/tests/test_doctor.py; re-ground the plan against them before editing
## Lessons
- none: a reviewed builder lane; its lessons are in the builder's report and the review findings
## Files touched
- plugin/tests/test_perf_cost.py
- plugin/lib/sampo/doctor.py
- CHANGELOG.md
- plugin/tests/test_doctor.py
