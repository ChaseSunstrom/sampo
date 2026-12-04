---
id: T-3338
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/tests/run.py, plugin/tests/test_run.py, plugin/lib/sampo/core.py, plugin/tests/test_core.py, CHANGELOG.md, .fm-scratch/**, .sampo/archive, .sampo/decisions.md, .sampo/fixes.md, .sampo/README.md, .sampo/research, .sampo/tasks]
depends_on: []
source: discovered
created: 2026-11-06T05:03:01Z
updated: 2026-11-06T08:51:01Z
base: 792cda230e7a4b41751afe3833ffc4ffeba59635
base_tree: d2f4f33cdc600c06b48a64d5d7e91a5eacc69141
predict_minutes: 2
predict_attempts: 1
plan0_at: 2026-11-06T05:56:01Z
plan0_scope: [plugin/tests/run.py, plugin/tests/test_run.py]
lane_stop: merged 2026-11-06T08:39:05Z
verified: ok
unproven: [meaning]
---
# Test runner under load: run.py scales each class's timer with busy_factor (the --deadline clamp unchanged) and records a killed class's time as at least SPLIT_S, so the next run splits it instead of killing Lanes/Proof at 480 s every rerun
## Raw request
> Load-proof the timing tests: at host load 90 every builder's affected check goes red on timing alone and builders burn ~1 h rerunning. Named tonight: test_hooks.NoTaskGate/NoTaskGateMulti (3 s fm task new timeout), test_lanes.LaneRecovery stall window FM_STALL_MIN=0.02, test_doctor.Checks busy() reads live load, test_demo 20 s wall check, test_docs.Fences 2 s panel budget, test_cli.CaptureAndIntake parallel captures, test_proof 480 s class timer. Each: scale with helpers.busy_factor() or use a controlled clock or stubbed load, never the live machine. Related T-3305, T-3308
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a hanging class killed with --timeout 1 shows up in the times file and is split next run; the class timer scales with load — verify with `python3 plugin/tests/run.py test_run`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test with nested(): a killed class is recorded
2. [x] scale the class timer; record killed classes (run.py ~451-454)
## Resume here
<!-- auto -->
- 2026-11-06T08:39:18Z step 2/2: scale the class timer; record killed classes (run.py ~451-454)
- git: foreman/build; 2 uncommitted: CHANGELOG.md, scripts/
- touched since last checkpoint: CHANGELOG.md
## Docs impact
the builder updated MASTER.md and docs/map for user-visible behaviour; CHANGELOG line added here
## Verification evidence
- (step 2) `python3 plugin/tests/run.py test_run` → ✗ exit 1 · Ran 94 tests in 284.7s (68 jobs, 16 at a time; slowest: PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 175s, UnknownNames.test_a_red_runs_last_line_names_the_failing_class 126s, DiffGates (ran] (tree d1e4477fc1e0] (world 2f1906870a] (2026-11-06T06:23:15Z)
- (step 2) `python3 plugin/tests/run.py test_check_paths.CheckSkip test_run.PerTestJobs` → ✗ exit 1 · Ran 20 tests in 638.9s (14 jobs, 16 at a time; slowest: CheckSkip 635s, PerTestJobs.test_a_k_run_keeps_a_whole_class_time_and_a_full_run_records_it 454s, PerTestJobs.test_a_split_class_runs_as_one_job (ran] (tree 6e7f444796ce] (world 2f1906870a] (2026-11-06T06:34:08Z)
- (audit self) `builder lane reviewed by one fm-reviewer before merge; its should-level findings fixed by the builder in a further round and committed; merged diff re-read at merge` → no open findings [tree 1e30d1a5a46b] (2026-11-06T08:39:13Z)
- (audit self) `builder lane reviewed by one fm-reviewer before merge; its should-level findings fixed by the builder in a further round and committed; merged diff re-read at merge` → no open findings [tree 1e30d1a5a46b] (2026-11-06T08:43:37Z)
- `python3 plugin/tests/run.py test_core test_run` → ✗ exit 1 · Ran 228 tests in 301.5s (78 jobs, 16 at a time; slowest: PerTestJobs 288s, CheckSkip 51s, UnknownNames 30s) / FAILED (1 classes: test_run.PerTestJobs) (start tree + this task's tests) [ran] [tree 1e30d1a5a46b] [world 2f1906870a] (2026-11-06T08:48:51Z)
- `python3 plugin/tests/run.py test_core test_run` → exit 0 · Ran 240 tests in 9.7s (96 jobs, 16 at a time; slowest: PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 9s, PerTestJobs.test_a_k_run_keeps_a_whole_class_time_and_a_full_run_records_it 9s, P [ran] [tree 1e30d1a5a46b] [world 2f1906870a] (2026-11-06T08:48:51Z)
- (step 2) `python3 plugin/tests/run.py test_run` → exit 0 · Ran 95 tests in 54.6s (64 jobs, 16 at a time; slowest: PerTestJobs.test_a_split_class_runs_as_one_job_per_test_and_a_failure_names_the_test 52s, PerTestJobs.test_a_k_run_keeps_a_whole_class_time_and_a [ran] [tree 1e30d1a5a46b] [world 2f1906870a] (2026-11-06T08:49:46Z)
- (ac 1) `python3 plugin/tests/run.py test_run` → exit 0 · reused: the same command passed on this tree and world at 2026-11-06T08:49:46Z [ran] [tree 1e30d1a5a46b] [world 2f1906870a] (2026-11-06T08:49:48Z)
- (step 1) `python3 plugin/tests/run.py test_run` → exit 0 · reused: the same command passed on this tree and world at 2026-11-06T08:49:46Z [ran] [tree 1e30d1a5a46b] [world 2f1906870a] (2026-11-06T08:49:48Z)
- (audit intent) `lane review before merge, review findings fixed in a further round; self audit after the merge` → one fm-reviewer checked each criterion against its test before merge; FIX FIRST items were fixed and committed by the builder [tree 1e30d1a5a46b] (2026-11-06T08:49:48Z)
- (audit edge) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the reviewer's edge findings were fixed in the builder's further round or captured [tree 1e30d1a5a46b] (2026-11-06T08:49:48Z)
- (audit adversary) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the lane's own diff had one fm-reviewer pass before merge (security-focused where it touched the guard or hooks); the other security-sensitive hits are .sampo/ sync-mirror task notes from the 63f19d902 mirror move (state text, no code), which the commit secret scan covers [tree 1e30d1a5a46b] (2026-11-06T08:49:48Z)
- (audit self) `lane review before merge, review findings fixed in a further round; self audit after the merge` → no findings [tree 1e30d1a5a46b] (2026-11-06T08:49:48Z)
## Log
- 2026-11-06T05:03:01Z created
- 2026-11-06T05:55:33Z planned from capture
- 2026-11-06T05:55:59Z focused
- 2026-11-06T05:56:01Z predicted from its closes: 2 min, 1 attempt(s)
- 2026-11-06T06:54:03Z set scope=['plugin/tests/run.py', 'plugin/tests/test_run.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_core.py']
- 2026-11-06T08:39:05Z merged worktree-agent-a5eff0ac64e71ebfe (4 file(s))
- 2026-11-06T08:39:06Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a5eff0ac64e71ebfe
- 2026-11-06T08:39:07Z focused
- 2026-11-06T08:39:12Z set scope=['plugin/tests/run.py', 'plugin/tests/test_run.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_core.py', 'CHANGELOG.md', '.fm-scratch/**', '.sampo/archive', '.sampo/decisions.md', '.sampo/fixes.md', '.sampo/README.md', '.sampo/research', '.sampo/tasks']
- 2026-11-06T08:39:12Z scope: widened at merge to the reviewed lane's own diff (19cf45dc0), the CHANGELOG line this close adds, the builder's gitignored .fm-scratch files, and .sampo/** (the sync mirror moved from .foreman/ in 63f19d902)
- 2026-11-06T08:43:35Z focused
- 2026-11-06T08:48:41Z not reverted: test_check_paths.CheckSkip, test_cli.AffectedPairs, test_close_gates.CloseGates, test_docs.MapShards, test_docs.PluginFiles already fail on 19cf45dc0's first parent
- 2026-11-06T08:50:59Z done
- 2026-11-06T08:51:01Z committed 3d1fb1b45 (1 file)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3367 [FIX S, planned, 1 steps] Six timing tests stop depending on the machine: test_lanes stall test sets the mtime ahead (not now), test_doctor stubs os.cpu_count (cl…
- T-3174 [FIX S, done, 2 steps] A full sampo check's suite gate never times out just because the machine is loaded: its deadline scales with load like targeted runs (load_…
- T-2797 [FIX M, done, 3 steps] Gates under machine load wait or stretch instead of failing: fm lane brief holds a new lane past 1.5 load per core, and fm task finish, fm …
- decision 2026-11-05: [costly] T-3177 parked, branch kept (f5e8ec11): the machine-wide test slot pool at 2x cpu matches unpooled at 2 concurrent runs (19.1 vs 18.7 s) and…
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx
## Preflight
Changed in scope since this was planned (2026-11-06): .sampo/README.md, .sampo/archive/2026-09/T-0001-phase-3-hooks-one-dispatcher-per-event-guard-sto.md, .sampo/archive/2026-09/T-0002-phase-4-skills-rules-agents-visibility-layer-por.md, .sampo/archive/…; re-ground the plan against them before editing
## Lessons
- none: a reviewed builder lane; its lessons are in the builder's report and the review findings
## Plan gaps
- failed first: step 2 scale the class timer; record killed classes (run.py ~451-454)
## Files touched
- .fm-scratch/e.json
- plugin/tests/run.py
- plugin/tests/test_run.py
- .fm-scratch/t.json
- plugin/tests/test_core.py
- .fm-scratch/c.json
- plugin/lib/sampo/core.py
- CHANGELOG.md
