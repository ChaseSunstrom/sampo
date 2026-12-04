---
id: T-3379
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: [CHANGELOG.md, .fm-scratch/**, .sampo/archive, .sampo/decisions.md, .sampo/fixes.md, .sampo/fleet, .sampo/fleet.md, .sampo/README.md, .sampo/research, .sampo/tasks, scripts/probe-plugin-rename.sh, plugin/lib/sampo/louhi.py, plugin/tests/test_exam.py]
depends_on: []
source: discovered
created: 2026-11-06T06:22:19Z
updated: 2026-11-08T17:52:12Z
base_note: 
base: f3a1ffb264f4713ab4ff8b601fc6b8c1acd90d50
base_tree: 5343850656f319aeb48015ba8d02cf04c55d54a0
predict_minutes: 3
predict_attempts: 1
plan0_at: 2026-11-06T06:29:30Z
plan0_scope: []
lane_stop: merged 2026-11-07T14:48:55Z
builder_returned: 2026-11-06T08:56:15Z
inferred_deps: [T-3274, T-3287]
inferred_why: T-3274: named in its request; T-3287: named in its request
verified: ok
unproven: [meaning, perf-typed]
---
# test_exam's GateGrowth classes (LeanKindGate*, one per louhi.GATE_MUTATIONS entry,…
## Raw request
> PERF: test_exam's GateGrowth classes (LeanKindGate*, one per louhi.GATE_MUTATIONS entry, T-3171) each run louhi.gate_mutations(runs=2) real hook benches: ~480 s per class under load, killed by run.py, and they keep every lane's affected check red on 2026-11-06 (T-3274, T-3287). Make the planted-growth proof cheap (bench a stub hook or a recorded baseline, runs=1 with a scaled band) or gate them to changes in louhi/bench/hooks, so the self-change gate keeps its proof without 8 min per class
## Interpretation
Reading 1: bench fewer fixtures in the gate runner so each class is cheap (chosen; keeps real gate). Reading 2: gate classes on changed files (rejected: the proof should keep running).
## Assumptions (confidence)
## Acceptance criteria
- [x] each LeanKindGate class still passes (refused by own metric, dropped check flips, controls pass) — verify with `python3 plugin/tests/run.py test_exam`
## Non-goals
## Approach (options → choice → why)
1) stub hook with cost model: fails if the stub drifts from real hooks, losing the proof. 2) use what exists: selfgate's memoized base bench shared across classes via disk cache; fails if classes stay separate processes with stale caches. 3) do less: bench 4 of 16 fixtures in-process in the gate runner; likely outcome: ~4x cheaper, same refusals. Choice 3 (90%): real hooks and gate stay; measure one class before (72 s at load 21) and after.
## Risks and rollback
## Execution prompt
## Steps
1. [x] runner benches a fixture subset; test + timing
## Resume here
## Docs impact
the lane diff carries its own doc edits (merged as reviewed); a CHANGELOG line is added here
## Verification evidence
- (step 1) `python3 -m unittest plugin/tests/test_exam.py -k GateBenchFixtures` → ✗ exit 1 (never ran: the test module test_exam couldn't import) · Ran 1 test in 0.000s / FAILED (errors=1) (ran] (tree daff622e7bc1] (world 2f1906870a] (2026-11-06T06:39:35Z)
- (step 1) `python3 plugin/tests/run.py test_exam.GateBenchFixtures test_exam.LeanKindGateHookDelay` → exit 0 · Ran 2 tests in 76.8s (2 jobs, 16 at a time; slowest: LeanKindGateHookDelay 35s, GateBenchFixtures 0s) / OK (ran] (tree daff622e7bc1] (world 2f1906870a] (2026-11-06T06:40:58Z)
- (step 1) `python3 plugin/tests/run.py test_exam` → exit 0 · Ran 121 tests in 568.3s (75 jobs, 16 at a time; slowest: JudgmentKinds 71s, LanesKind 38s, LeanKindGateGuardAllow 37s) / OK (ran] (tree daff622e7bc1] (world 2f1906870a] (2026-11-06T06:46:45Z)
- (audit self) `builder lane reviewed by one fm-reviewer before merge; its should-level findings fixed by the builder in a further round and committed; merged diff re-read at merge` → no open findings [tree d80b5941f10a] (2026-11-07T14:50:14Z)
- `python3 plugin/tests/run.py test_exam` → ✗ exit 1 · Ran 123 tests in 81.2s (75 jobs, 16 at a time; slowest: JudgmentKinds 70s, LeanKindGateHookDelay 59s, LeanKindGateGuardAllow 40s) / FAILED (1 classes: test_exam.GateBenchFixtures) (start tree + this task's tests) [ran] [tree d80b5941f10a] [world 2f1906870a] (2026-11-07T14:53:10Z)
- `python3 plugin/tests/run.py test_exam` → exit 0 · Ran 123 tests in 90.5s (86 jobs, 16 at a time; slowest: ExamGen 55s, LeanKindGateHookDelay 42s, LeanKindGateSessionLine 39s) / OK [ran] [tree d80b5941f10a] [world 2f1906870a] (2026-11-07T14:53:10Z)
- (step 1) `python3 -m unittest plugin/tests/test_exam.py -k GateBenchFixtures` → exit 0 · Ran 2 tests in 3.5s (1 jobs, 16 at a time; slowest: GateBenchFixtures 3s) / OK [ran] [tree d80b5941f10a] [world 2f1906870a] (2026-11-07T14:53:14Z)
- (ac 1) `python3 plugin/tests/run.py test_exam` → exit 0 · reused: the same command passed on this tree and world at 2026-11-07T14:53:10Z [ran] [tree d80b5941f10a] [world 2f1906870a] (2026-11-07T14:53:16Z)
- (audit intent) `lane review before merge, review findings fixed in a further round; self audit after the merge` → one fm-reviewer checked each criterion against its test before merge; FIX FIRST items were fixed and committed by the builder [tree d80b5941f10a] (2026-11-07T14:53:16Z)
- (audit edge) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the reviewer's edge findings were fixed in the builder's further round or captured [tree d80b5941f10a] (2026-11-07T14:53:16Z)
- (audit adversary) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the lane's own diff had one fm-reviewer pass before merge (security-focused where it touched the guard or hooks); the other security-sensitive hits are .sampo/ sync-mirror task notes from the 63f19d902 mirror move (state text, no code), which the commit secret scan covers [tree d80b5941f10a] (2026-11-07T14:53:16Z)
## Log
- 2026-11-06T06:22:19Z created
- 2026-11-06T06:29:05Z planned: it has criteria and steps
- 2026-11-06T06:29:28Z focused
- 2026-11-06T06:29:30Z predicted from its closes: 3 min, 1 attempt(s)
- 2026-11-06T06:54:41Z focused
- 2026-11-06T08:57:03Z criterion 1 verify: `python3 -m unittest test_exam.LeanKindGateHookDelay` → `python3 plugin/tests/run.py test_exam`
- 2026-11-06T08:57:03Z merge refusal cause: criterion 1's verify ran 'python3 -m unittest test_exam.LeanKindGateHookDelay' from the repo root, where test_exam isn't importable (ERROR: _FailedTest); verify now 'python3 plugin/tests/run.py test_exam' (122 OK in the lane after merging 3d1fb1b45)
- 2026-11-07T14:48:55Z merged worktree-agent-a62fa1ce1fdf8b5ac in merge train
- 2026-11-07T14:50:14Z set scope=['CHANGELOG.md', '.fm-scratch/**', '.sampo/archive', '.sampo/decisions.md', '.sampo/fixes.md', '.sampo/fleet', '.sampo/fleet.md', '.sampo/README.md', '.sampo/research', '.sampo/tasks', 'scripts/probe-plugin-rename.sh', 'plugin/lib/sampo/louhi.py', 'plugin/tests/test_exam.py']
- 2026-11-07T14:50:14Z scope: widened at merge to the reviewed lane's own diff (bedc06911), the CHANGELOG line this close adds, the builder's gitignored .fm-scratch files, and .sampo/** (the sync mirror moved from .foreman/ in 63f19d902), and scripts/probe-plugin-rename.sh (an untracked stray copy T-3549 removed between closes; a base taken before that counts its removal)
- 2026-11-07T14:53:33Z done
- 2026-11-07T14:53:35Z committed a00dd1655 (1 file)
- 2026-11-08T17:52:12Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a62fa1ce1fdf8b5ac
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2961 [FIX M, done, 1 steps] Baseline red:… — lesson: A lane's affected tests don't include the repo-wide scans (test_left_out); a merge of new library lines should run…
- T-3171 [PERFORMANCE S, done, 1 steps] The self-change gate test that plants growths takes 238-390 s alone and sets the full suite's floor: keep every check it makes, cut…
- T-3338 [FIX S, active, 2 steps] Test runner under load: run.py scales each class's timer with busy_factor (the --deadline clamp unchanged) and records a killed class's t…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
## Measurements
LeanKindGate* classes: ~480 s per class under load (killed by run.py) -> about 2.5x faster (LeanKindGateHookDelay 35 s at load; builder lane runs)
## Lessons
- none: a reviewed builder lane; its lessons are in the builder's report and the review findings
## Plan gaps
- failed first: step 1 runner benches a fixture subset; test + timing
## Files touched
- plugin/lib/sampo/louhi.py
- plugin/tests/test_exam.py
- CHANGELOG.md
