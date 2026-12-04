---
id: T-3541
type: PERFORMANCE
tier: S
status: done
priority: urgent
scope: [CHANGELOG.md, .fm-scratch/**, .sampo/archive, .sampo/decisions.md, .sampo/fixes.md, .sampo/fleet, .sampo/fleet.md, .sampo/README.md, .sampo/research, .sampo/tasks, scripts/probe-plugin-rename.sh, docs/map/ops-1.md, plugin/tests/run.py, plugin/tests/test_run.py]
depends_on: []
source: user
created: 2026-11-06T22:04:57Z
updated: 2026-11-07T05:45:25Z
base: 746ca71b53870cb530fb6a5b61ddf2324ec5760c
base_tree: 624d8cb4b78f002d60e7ad2565e20ee8f6a18b24
predict_minutes: 5
predict_attempts: 1
plan0_at: 2026-11-06T22:17:03Z
plan0_scope: []
group: hook, doctor and UI speed
lane_stop: merged 2026-11-07T04:14:53Z
lane_verified: b588290e3430b9939b83bd1bc14e515d85a56805
verified: strong
unproven: [docs, meaning, perf-typed]
---
# One full test suite at a time on the machine: at 16:25 three ran at once (two builders'…
## Raw request
> PERFORMANCE!: one full test suite at a time on the machine: at 16:25 three ran at once (two builders' 16-job runs and the ship's 6-job run, 38 workers on 16 cores, load 30), so each took about three times as long; run.py's full run (no module args) takes a machine-wide slot (flock under the user's cache dir), a second full run waits for it and says so, targeted runs keep running niced; measure two concurrent full runs' wall time before and after
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a full run.py run (no module args) holds a machine-wide slot: a second full run waits for it and prints that it waits and for whom; targeted runs never wait; FOREMAN_NO_SUITE_SLOT=1 skips the slot — verify with `python3 plugin/tests/run.py test_run`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] machine-wide full-suite slot in run.py, test-first
## Resume here
## Docs impact
the lane diff carries its own doc edits (merged as reviewed); a CHANGELOG line is added here
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_run -k SuiteSlot` → ✗ exit 1 · Ran 1 tests in 123.3s (1 jobs, 16 at a time; slowest: SuiteSlot 121s) / FAILED (1 classes: test_run.SuiteSlot) [ran] [tree d1c74ab08426] [world 2f1906870a] (2026-11-06T22:19:18Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_run test_check_paths test_doctor` → exit 0 · Ran 231 tests in 24.1s (119 jobs, 16 at a time; slowest: SuiteSlot.test_the_switch_skips_the_slot_and_a_wait_runs_out_beside_the_holder 9s, ViewsRepair 8s, PerTestJobs.test_a_killed_class_is_timed_and [ran] [tree 208afa631cb2] [world 2f1906870a] (2026-11-06T22:21:34Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_run test_check_paths test_doctor` → exit 0 · Ran 231 tests in 17.9s (120 jobs, 16 at a time; slowest: ViewsRepair 11s, SuiteSlot.test_the_switch_skips_the_slot_and_a_wait_runs_out_beside_the_holder 9s, PerTestJobs.test_a_killed_class_is_timed_an [ran] [tree fdeaa4b3a4b8] [world 2f1906870a] (2026-11-06T22:25:56Z)
- (audit self) `builder lane reviewed by one fm-reviewer before merge; its should-level findings fixed by the builder in a further round and committed; merged diff re-read at merge` → no open findings [tree 18960f34c071] (2026-11-07T05:40:08Z)
- (ac 1) `python3 plugin/tests/run.py test_run` → exit 0 · Ran 103 tests in 12.5s (70 jobs, 16 at a time; slowest: SuiteSlot 9s, PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 8s, Hang 5s) / OK [ran] [tree 18960f34c071] [world 2f1906870a] (2026-11-07T05:40:25Z)
- (audit intent) `lane review before merge, review findings fixed in a further round; self audit after the merge` → one fm-reviewer checked each criterion against its test before merge; FIX FIRST items were fixed and committed by the builder [tree 18960f34c071] (2026-11-07T05:40:25Z)
- (audit edge) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the reviewer's edge findings were fixed in the builder's further round or captured [tree 18960f34c071] (2026-11-07T05:40:25Z)
- (audit adversary) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the lane's own diff had one fm-reviewer pass before merge (security-focused where it touched the guard or hooks); the other security-sensitive hits are .sampo/ sync-mirror task notes from the 63f19d902 mirror move (state text, no code), which the commit secret scan covers [tree 18960f34c071] (2026-11-07T05:40:25Z)
- (audit self) `lane review before merge, review findings fixed in a further round; self audit after the merge` → no findings [tree 18960f34c071] (2026-11-07T05:40:25Z)
## Log
- 2026-11-06T22:04:57Z created
- 2026-11-06T22:05:19Z set tier=S
- 2026-11-06T22:05:20Z planned: it has criteria and steps
- 2026-11-06T22:16:58Z lane: ~/.claude/foreman.lanes/T-3541 on foreman/T-3541
- 2026-11-06T22:17:01Z focused
- 2026-11-06T22:17:03Z predicted from its closes: 5 min, 1 attempt(s)
- 2026-11-07T04:14:53Z merged foreman/T-3541 in merge train
- 2026-11-07T04:24:26Z verified: the full suite is green on 020346f6d, which contains b588290e3
- 2026-11-07T05:40:08Z set scope=['CHANGELOG.md', '.fm-scratch/**', '.sampo/archive', '.sampo/decisions.md', '.sampo/fixes.md', '.sampo/fleet', '.sampo/fleet.md', '.sampo/README.md', '.sampo/research', '.sampo/tasks', 'scripts/probe-plugin-rename.sh', 'docs/map/ops-1.md', 'plugin/tests/run.py', 'plugin/tests/test_run.py']
- 2026-11-07T05:40:08Z scope: widened at merge to the reviewed lane's own diff (b588290e3), the CHANGELOG line this close adds, the builder's gitignored .fm-scratch files, and .sampo/** (the sync mirror moved from .foreman/ in 63f19d902), and scripts/probe-plugin-rename.sh (an untracked stray copy T-3549 removed between closes; a base taken before that counts its removal)
- 2026-11-07T05:45:18Z done
- 2026-11-07T05:45:23Z committed a4df7d533 (1 file)
- 2026-11-07T05:45:25Z lane removed: ~/.claude/foreman.lanes/T-3541; dropped: merged and closed
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3297 [PERFORMANCE L, done, 4 steps] PERF part 1: one slot pool for every test run on the machine, a fork server for the tests' fm calls, a perf bench, and a builder ce…
- T-3177 [PERFORMANCE M, deferred, 3 steps] Test runs oversubscribe the machine: each run.py starts 16 workers regardless of load,…
- T-3252 [PERFORMANCE L, dropped, 4 steps] PERF: Sampo's work shouldn't eat the whole CPU, and should get faster. Measured…
- decision 2026-11-05: [costly] T-3177 parked, branch kept (f5e8ec11): the machine-wide test slot pool at 2x cpu matches unpooled at 2 concurrent runs (19.1 vs 18.7 s) and…
- similar past tasks were L: consider --tier L
- the similar finished task took 4 steps
## Measurements
two full runs of a 16-class fake suite started together at load ~30, median of 7 pairs: each run 10.0 s → 6.5 s, first finished 9.5 s → 6.4 s, both finished 10.4 s → 13.3 s (worse under outside load)
## Lessons
- Serialising CPU-bound jobs on a busy machine brings the first result sooner and gives the CPU back to everything else; measure each run and the first finish, not only the total.
## Plan gaps
- failed first: step 1 machine-wide full-suite slot in run.py, test-first
## Files touched
- CHANGELOG.md
- docs/map/ops-1.md
- plugin/tests/run.py
- plugin/tests/test_run.py
