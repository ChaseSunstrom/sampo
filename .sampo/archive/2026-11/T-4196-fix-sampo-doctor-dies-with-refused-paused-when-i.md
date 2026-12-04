---
id: T-4196
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-11T06:45:57Z
updated: 2026-11-11T06:56:45Z
base: 1b693da4bcee5958025b6f6b20a484ddc57a2d1b
base_tree: 32ae5716fc665fbe0afb106c5e28ad7bfcde6d61
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-11T06:45:59Z
plan0_scope: []
verified: strong
---
# FIX: sampo doctor dies with 'refused: paused' when its daily model-pin probe is due on a paused machine, so every full gate run and lane train goes red and nothing can close or land until the pause lifts
## Raw request
> FIX: sampo doctor dies with 'refused: paused' when its daily model-pin probe is due on a paused machine, so every full gate run and lane train goes red and nothing can close or land until the pause lifts
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a paused machine's doctor skips the model-pin probe with a note and stays green — verify with `python3 plugin/tests/run.py test_model_probe -k paused`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red test, then skip the probe while paused (uncached)
## Resume here
## Docs impact
none: a doctor check's behaviour while paused, said in its own PASS line
## Verification evidence
- `python3 plugin/tests/run.py test_model_probe -k paused` → ✗ exit 1 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: ModelProbe 0s; cpu 2.0 s) / FAILED (1 classes: test_model_probe.ModelProbe) (start tree + this task's tests) [ran] [tree 184f5ffc5c48] [world c30dcdb9a4] (2026-11-11T06:46:18Z)
- `python3 plugin/tests/run.py test_model_probe -k paused` → exit 0 · Ran 1 tests in 0.5s (1 jobs, 16 at a time; slowest: ModelProbe 0s; cpu 0.4 s) / OK [ran] [tree 184f5ffc5c48] [world c30dcdb9a4] (2026-11-11T06:46:18Z)
- (step 1) `python3 plugin/tests/run.py test_model_probe` → exit 0 · Ran 0 tests in 1.8s (0 jobs, 16 at a time; slowest: ; cpu 1.5 s); 4 more green in the cache / OK [ran] [tree 184f5ffc5c48] [world c30dcdb9a4] (2026-11-11T06:47:22Z)
- (step 1) `python3 plugin/tests/run.py test_model_probe` → exit 0 · Ran 0 tests in 1.0s (0 jobs, 16 at a time; slowest: ; cpu 0.9 s); 4 more green in the cache / OK [ran] [tree 594d1ad84089] [world c30dcdb9a4] (2026-11-11T06:50:41Z)
- `sampo check: fm doctor; python3 plugin/tests/e2e/roundtrip.py; python3 plugin/tests/bench_hooks.py --runs 20; claude plugin test mods/foreman-ui; python3 plugin/tests/run.py; fm replay` → exit 0 · 6 passed: fm doctor → exit 0 · WARN  core integrity       protected core differs from the last commit: plugin/lib/sampo/doctor.py — commit it through a task, or git checkout it back / fm doctor: OK (64 pass, 15 warn, 0 fail); python3 plugin/tests/e2e/roundtrip.py → exit 0 · PASS  reinstall: identical wiring: {} / roundtrip: 17/17 checks passed; python3 plugin/tests/bench_hooks.py --runs 20 → exit 0 · Notification                25.3    27.8     150  [0] / SessionEnd                  19.9    22.2     150  [0]; claude plugin test mods/foreman-ui → exit 0 · skipped: nothing under mods/fo [ran] [tree 594d1ad84089] [world c30dcdb9a4] (2026-11-11T06:56:25Z)
- (ac 1) `python3 plugin/tests/run.py test_model_probe -k paused` → exit 0 · Ran 1 tests in 0.5s (1 jobs, 16 at a time; slowest: ModelProbe 0s; cpu 0.4 s) / OK [ran] [tree 594d1ad84089] [world c30dcdb9a4] (2026-11-11T06:56:37Z)
- (audit edge) `read the diff; red then green recorded; full gates exit 0 (8291 tests)` → the skip is not cached, so the probe runs the day the pause lifts; claude absent still passes first [tree 594d1ad84089] (2026-11-11T06:56:37Z)
- (audit adversary) `read the diff; red then green recorded; full gates exit 0 (8291 tests)` → my first version of the test lifted the machine's real pause through a late cleanup; removed, T-4198 hardens the harness [tree 594d1ad84089] (2026-11-11T06:56:37Z)
- (audit self) `read the diff; red then green recorded; full gates exit 0 (8291 tests)` → no findings [tree 594d1ad84089] (2026-11-11T06:56:37Z)
## Log
- 2026-11-11T06:45:57Z created
- 2026-11-11T06:45:59Z focused
- 2026-11-11T06:45:59Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-11T06:56:43Z done
- 2026-11-11T06:56:45Z committed 5ec7adb4b (2 files)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3757 [FIX M, done, 4 steps] Performance stays fixed: a CPU regression gate on every merge. The user asked why CPU is… — lesson: A fix that cuts a cost stays fixed only…
- decision 2026-11-06: Post-merge suite back on (supersedes the pause): a close runs only its criteria and affected tests, not the full suite, so the post-merge run is the…
- T-4132 [FIX S, active, 3 steps] FIX: a bare `sampo pause` (no on/off) pauses every project: run as a status check on the…
- decision 2026-11-06: Post-merge suite paused for the serial landing run: its auto-revert reverted T-3410 (0cad059e5, a MASTER.md bullet) on load-only failures (CheckSkip…
- similar past tasks were M: consider --tier M
## Lessons
- A diagnostic that starts a child must degrade, not die, under a pause: one refused probe turned every gate and train red. And a test cleanup registered with addCleanup runs after tearDown restored the real home.
## Files touched
- plugin/tests/test_model_probe.py
- plugin/lib/sampo/doctor.py
