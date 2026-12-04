---
id: T-8413
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/louhi.py, plugin/lib/sampo/louhi_scratch.py, plugin/cards/panel-funnel/gen.py, plugin/lib/sampo/bench.py, plugin/tests/test_leases.py, plugin/tests/test_louhi.py, plugin/tests/test_bench_brier.py, plugin/lib/sampo/bus.py]
depends_on: []
source: discovered
created: 2026-11-29T23:27:47Z
updated: 2026-11-30T19:23:43Z
asked: derived
batch: [T-7341, T-7347, T-7348]
planned_by: run-plan
plan_verify: [python3 -m unittest plugin.tests.test_louhi_models]
base: dc2b5e1edc8ee21134cc504d0eedb2c9e0c14ac0
base_tree: c8313dcc42e378ee3d2be02acc661700fc4f3f52
predict_minutes: 32
predict_attempts: 1
plan0_at: 2026-11-30T13:59:56Z
plan0_scope: [plugin/lib/sampo/louhi.py, plugin/lib/sampo/louhi_scratch.py, plugin/cards/panel-funnel/gen.py, plugin/lib/sampo/bench.py]
builder_model: haiku
review_tree: c3b32df0124e
changes_asked: ade9c8c6223faaf7c
changes_asked_at: 2026-11-30T14:11:11Z
changes_asked_tree: 461ad29f68fe
ptier: normal
ptier_why: claimed M; 5 files; 215 changed lines; no linked test for plugin/lib/sampo/bus.py, plugin/lib/sampo/louhi.py
verified: strong
unproven: [meaning]
pilot_for: tip:03006b2c7eaed02f79d9dd614bed683e5909675f
builder_returned: 2026-11-30T14:32:40Z
returned_tip: fa88cb1366457b8a12f672fbad08c604da97d4e1
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: tip:03006b2c7eaed02f79d9dd614bed683e5909675f
pilot_done_tip: 03006b2c7eaed02f79d9dd614bed683e5909675f
pilot_done_at: 2026-11-30T14:34:24Z
pilot_exc_tip: 03006b2c7eaed02f79d9dd614bed683e5909675f
pilot_exc_tries: 1
pilot_exc_code: 8362c9ca91a0
pilot_exc_at: 2026-11-30T14:34:24Z
deferred_to: T-8859
deferred_tree: c3b32df0124e
reviewed_tip: 277b7d4085fd783c23f99a041cfaa46cef740100
accepted_tip: 277b7d4085fd783c23f99a041cfaa46cef740100
accepted_at: 1796049375.9
lane_stop: merged 2026-11-30T15:23:38Z
---
# Batch: Leases on relative .fm-scratch/... path…; _gen_funnel forces MOONS_LOCAL empty, s…; Bench Brier is judged agains…
## Raw request
> T-7341: Leases on relative .fm-scratch/... paths collide across lanes: a lease key must be the resolved path in its own worktree (T-5965 held T-5972's .fm-scratch/report.txt; another session was denied it too)
> (a follow-up captured on T-2886)
> T-7347: _gen_funnel forces MOONS_LOCAL empty, so a bench_night with local generators still calls cloud Haiku review (louhi.py _gen_funnel; T-2886 review)
> (a follow-up captured on T-2886)
> T-7348: Bench Brier is judged against a flat guess acc*(1-acc), not the rules path or majority: decide what 'Brier no worse' means (T-2886 criterion 6)
> (a follow-up captured on T-2886)
## Interpretation
Reading 1: do T-7341, T-7347, T-7348 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8413. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-7341: Leases on relative .fm-scratch/... paths collide across lanes: a lease key must be the… works — verify with `python3 -m unittest plugin.tests.test_leases -k T7341 2>&1 | grep -qx OK`
- [x] T-7347: _gen_funnel forces MOONS_LOCAL empty, so a bench_night with local generators still calls… works — verify with `python3 -m unittest plugin.tests.test_louhi -k T7347 2>&1 | grep -qx OK`
- [x] T-7348: Bench Brier is judged against a flat guess acc*(1-acc), not the rules path or majority:… works — verify with `python3 -m unittest plugin.tests.test_bench_brier -k T7348 2>&1 | grep -qx OK`
## Non-goals
## Approach (options → choice → why)
1. use what exists: key leases on the resolved path inside each worktree (T-7341), reuse the existing _gen_funnel call path to honour MOONS_LOCAL (T-7347), and compare Brier against the rules path or majority baseline (T-7348), fails if: the lease store has no worktree field; likely outcome: a one-line key change plus a test. 2. do less: key leases on the absolute path only, leave _gen_funnel forcing MOONS_LOCAL empty, and keep the flat Brier guess, fails if: all three defects stay open and the bench still calls cloud Haiku; likely outcome: the follow-ups remain. 3. redesign the lease subsystem, fails if: it touches every lane and delays the batch; likely outcome: scope creep. Choice 1 (60%): each item is a local fix with an existing seam, and the Brier baseline choice needs a decision noted in the plan. Runner: python3 -m unittest form from the listed verify commands; plugin.tests.test_leases, plugin.tests.test_louhi and plugin.tests.test_bench_brier are assumed and must be confirmed on the plan read.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_louhi_models.py, plugin/tests/test_claude_gate.py, plugin/lib/sampo/models.py, CHANGELOG.md, plugin/lib/sampo/cli.py; past FIXes T-8282.
## Execution prompt
## Steps
1. [x] T-7341: Leases on relative .fm-scratch/... paths collide across lanes: a lease key must be the…
2. [x] T-7347: _gen_funnel forces MOONS_LOCAL empty, so a bench_night with local generators still calls…
3. [x] T-7348: Bench Brier is judged against a flat guess acc*(1-acc), not the rules path or majority:…
## Resume here
<!-- auto -->
- 2026-11-30T14:11:11Z steps 3/3 done
- git: foreman/T-8413; 5 uncommitted: plugin/lib/sampo/bus.py, plugin/lib/sampo/louhi.py, plugin/tests/test_bench_brier.py, plugin/tests/test_leases.py, plugin/tests/test_louhi.py
## Docs impact
none: internal lease keying and a bench-row note; no user doc describes either
## Verification evidence
- (step 1) `python3 -m unittest plugin.tests.test_leases -k T7341 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 461ad29f68fe] [world c30dcdb9a4] (2026-11-30T14:07:48Z)
- (step 2) `python3 -m unittest plugin.tests.test_louhi -k T7347 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 461ad29f68fe] [world c30dcdb9a4] (2026-11-30T14:07:48Z)
- (step 3) `python3 -m unittest plugin.tests.test_bench_brier -k T7348 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 461ad29f68fe] [world c30dcdb9a4] (2026-11-30T14:07:49Z)
- (audit intent) `fm-reviewer cold pass` → Criteria met by code and tests. T-7347 test checks mocked call args only; the no-Haiku proof is captured as T-8844. [tree bb798dd66fc8] (2026-11-30T14:15:10Z)
- (audit edge) `fm-reviewer cold pass` → Local judge down: funnel stop reason now reaches the bench row (fixed; test_T7347 local-judge-down). Symlink alias to .fm-scratch keys the same file (fixed; test_T7341 symlink). Unset-MOONS_LOCAL self-judging captured as T-8845. [tree bb798dd66fc8] (2026-11-30T14:15:10Z)
- (audit adversary) `fm-reviewer cold pass` → No new subprocess or destructive sink; MOONS_LOCAL restored on both paths (read). Symlink key bypass closed by realpath. Generator self-judging is pre-existing, captured T-8845. [tree bb798dd66fc8] (2026-11-30T14:15:11Z)
- (step 1) `python3 -m unittest plugin.tests.test_leases -k T7341 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree bb798dd66fc8] [world c30dcdb9a4] (2026-11-30T14:15:23Z)
- (step 2) `python3 -m unittest plugin.tests.test_louhi -k T7347 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree bb798dd66fc8] [world c30dcdb9a4] (2026-11-30T14:15:23Z)
- (step 3) `python3 -m unittest plugin.tests.test_bench_brier -k T7348 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree bb798dd66fc8] [world c30dcdb9a4] (2026-11-30T14:15:24Z)
- (step 1) `python3 -m unittest plugin.tests.test_leases -k T7341` → ✗ exit 1 · Ran 3 tests in 8.4s (1 jobs, 16 at a time; slowest: ScratchLease 2s; cpu 7.6 s) / FAILED (1 classes: test_leases.ScratchLease) (start tree + this task's tests) [ran] [tree bb798dd66fc8] [world c30dcdb9a4] (2026-11-30T14:15:44Z)
- (step 1) `python3 -m unittest plugin.tests.test_leases -k T7341` → exit 0 · Ran 3 tests in 6.1s (1 jobs, 16 at a time; slowest: ScratchLease 1s; cpu 5.5 s) / OK [ran] [tree bb798dd66fc8] [world c30dcdb9a4] (2026-11-30T14:15:44Z)
- (step 2) `python3 -m unittest plugin.tests.test_louhi -k T7347` → ✗ exit 1 · Ran 3 tests in 7.4s (1 jobs, 16 at a time; slowest: GenFunnel 0s; cpu 6.8 s) / FAILED (1 classes: test_louhi.GenFunnel) (start tree + this task's tests) [ran] [tree bb798dd66fc8] [world c30dcdb9a4] (2026-11-30T14:15:55Z)
- (step 2) `python3 -m unittest plugin.tests.test_louhi -k T7347` → exit 0 · Ran 3 tests in 1.8s (1 jobs, 16 at a time; slowest: GenFunnel 0s; cpu 1.4 s) / OK [ran] [tree bb798dd66fc8] [world c30dcdb9a4] (2026-11-30T14:15:55Z)
- (step 3) `python3 -m unittest plugin.tests.test_bench_brier -k T7348` → ✗ exit 1 · Ran 2 tests in 7.2s (1 jobs, 16 at a time; slowest: BrierBar 0s; cpu 6.7 s) / FAILED (1 classes: test_bench_brier.BrierBar) (start tree + this task's tests) [ran] [tree bb798dd66fc8] [world c30dcdb9a4] (2026-11-30T14:16:07Z)
- (step 3) `python3 -m unittest plugin.tests.test_bench_brier -k T7348` → exit 0 · Ran 2 tests in 1.6s (1 jobs, 16 at a time; slowest: BrierBar 0s; cpu 1.3 s) / OK [ran] [tree bb798dd66fc8] [world c30dcdb9a4] (2026-11-30T14:16:07Z)
- (ac 1) `python3 -m unittest plugin.tests.test_leases -k T7341 2>&1 | grep -qx OK` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T14:15:23Z [ran] [tree bb798dd66fc8] [world c30dcdb9a4] (2026-11-30T14:17:07Z)
- (ac 2) `python3 -m unittest plugin.tests.test_louhi -k T7347 2>&1 | grep -qx OK` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T14:15:23Z [ran] [tree bb798dd66fc8] [world c30dcdb9a4] (2026-11-30T14:17:07Z)
- (ac 3) `python3 -m unittest plugin.tests.test_bench_brier -k T7348 2>&1 | grep -qx OK` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T14:15:24Z [ran] [tree bb798dd66fc8] [world c30dcdb9a4] (2026-11-30T14:17:07Z)
- (audit intent) `intent, edge, adversary lenses (fm-reviewer cold pass): 5 findings, 3 fixed, 2 captured (T-8844, T-8845); tests: test_leases, test_louhi, test_bench_brier (criteria), test_louhi_models 59 OK, regression test_bus+test_louhi_loop+test_bench+test_night 240 OK` → criteria met; no-Haiku end-to-end proof captured T-8844 [tree bb798dd66fc8] (2026-11-30T14:17:07Z)
- (audit edge) `intent, edge, adversary lenses (fm-reviewer cold pass): 5 findings, 3 fixed, 2 captured (T-8844, T-8845); tests: test_leases, test_louhi, test_bench_brier (criteria), test_louhi_models 59 OK, regression test_bus+test_louhi_loop+test_bench+test_night 240 OK` → local judge down now reaches the bench row; symlink alias keys the same file [tree bb798dd66fc8] (2026-11-30T14:17:07Z)
- (audit adversary) `intent, edge, adversary lenses (fm-reviewer cold pass): 5 findings, 3 fixed, 2 captured (T-8844, T-8845); tests: test_leases, test_louhi, test_bench_brier (criteria), test_louhi_models 59 OK, regression test_bus+test_louhi_loop+test_bench+test_night 240 OK` → no new subprocess or destructive sink; MOONS_LOCAL restored on both paths; self-judging captured T-8845 [tree bb798dd66fc8] (2026-11-30T14:17:07Z)
- (ac 1) `python3 -m unittest plugin.tests.test_leases -k T7341 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 5d2f818439a745781cf63198a5ed1a231a96314c] [world c30dcdb9a4] (2026-11-30T14:32:43Z)
- (ac 2) `python3 -m unittest plugin.tests.test_louhi -k T7347 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 5d2f818439a745781cf63198a5ed1a231a96314c] [world c30dcdb9a4] (2026-11-30T14:32:43Z)
- (ac 3) `python3 -m unittest plugin.tests.test_bench_brier -k T7348 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 5d2f818439a745781cf63198a5ed1a231a96314c] [world c30dcdb9a4] (2026-11-30T14:32:43Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 5d2f818439a7] (2026-11-30T14:34:13Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 5d2f818439a7] (2026-11-30T14:34:13Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 5d2f818439a7] (2026-11-30T14:34:20Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 5d2f818439a7] (2026-11-30T14:34:21Z)
- (ac 1) `python3 -m unittest plugin.tests.test_leases -k T7341 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree c3b32df0124e0b1fd88f91611a571f6baa464398] [world c30dcdb9a4] (2026-11-30T14:35:31Z)
- (ac 2) `python3 -m unittest plugin.tests.test_louhi -k T7347 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree c3b32df0124e0b1fd88f91611a571f6baa464398] [world c30dcdb9a4] (2026-11-30T14:35:31Z)
- (ac 3) `python3 -m unittest plugin.tests.test_bench_brier -k T7348 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree c3b32df0124e0b1fd88f91611a571f6baa464398] [world c30dcdb9a4] (2026-11-30T14:35:31Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree c3b32df0124e] (2026-11-30T14:35:58Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree c3b32df0124e] (2026-11-30T14:36:01Z)
- (audit edge) `fm audit run (findings deferred to T-8859)` → ok [tree c3b32df0124e] (2026-11-30T14:36:03Z)
- (audit intent) `fm audit run (cached verdict)` → ok [tree c3b32df0124e] (2026-11-30T14:36:12Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree c3b32df0124e] (2026-11-30T14:36:12Z)
- (audit edge) `fm audit run (findings deferred to T-8859)` → ok [tree c3b32df0124e] (2026-11-30T14:36:13Z)
## Log
- 2026-11-29T23:27:47Z created
- 2026-11-30T05:37:16Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T05:37:47Z planning pass: scope plugin/lib/sampo/louhi.py, plugin/lib/sampo/louhi_scratch.py, plugin/cards/panel-funnel/gen.py, plugin/lib/sampo/bench.py
- 2026-11-30T13:59:54Z lane: ~/.claude/foreman.lanes/T-8413 on foreman/T-8413
- 2026-11-30T13:59:56Z focused
- 2026-11-30T13:59:56Z predicted from its closes: 32 min, 1 attempt(s)
- 2026-11-30T14:03:42Z set scope=['plugin/lib/sampo/louhi.py', 'plugin/lib/sampo/louhi_scratch.py', 'plugin/cards/panel-funnel/gen.py', 'plugin/lib/sampo/bench.py', 'plugin/tests/test_leases.py', 'plugin/tests/test_louhi.py', 'plugin/tests/test_bench_brier.py', 'plugin/lib/sampo/bus.py']
- 2026-11-30T14:03:44Z scope widened to the lease store (bus.py) and three test modules for T-7341/T-7347/T-7348: the batch's named defects live there (lease keys, the funnel call, the Brier bar), and each criterion's verify names its own test module
- 2026-11-30T14:17:17Z done
- 2026-11-30T14:17:23Z committed 03006b2c7e (6 files)
- 2026-11-30T14:32:40Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T14:34:25Z lane pilot: tip moved during review (lane was at 03006b2c7eae, now fa88cb136645); nothing accepted, rerun the pilot
- 2026-11-30T15:23:38Z merged foreman/T-8413 in merge train
- 2026-11-30T19:23:43Z lane removed: ~/.claude/foreman.lanes/T-8413
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6748 [CLEAN M, blocked, 3 steps] Batch: CLEAN: the friction digest carries nois…; CLEAN: plugin/tests/run.py joins anothe…; CLEAN: panelkit's layers kin… — lesson: a r…
- T-6725 [FIX M, done, 3 steps] Batch: FIX: sampo lease drop with no arguments…; Sampo lease drop with no arguments drop…; Sampo lease drop <paths> pri… — lesson: A drop's…
- T-8437 [FIX M, blocked, 2 steps] Batch: The intent audit reviewer still Reads t…; Builders and fixers cannot read their b…
- decision 2026-11-30: [costly] [confidence: 80%] T-6606: block the 8-item batch rather than run it as one lane pass; its members T-3041, T-3465, T-3764, T-4110, T-4114, T…
- the similar finished task took 3 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_bench.py, plugin/tests/test_core.py, plugin/tests/test_mint.py, plugin/tests/test_rename_scan.py, plugin/tests/test_selfgate.py
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/louhi.py; re-ground the plan against them before editing
## Why not caught
no lease test ran two lanes on a .fm-scratch file before T-7341; test_leases now does, and test_louhi GenFunnel covers the funnel's MOONS_LOCAL
## Lessons
- A lease key for a git-ignored, per-worktree file must resolve the file first; a relative key made two lanes' report.txt one file
## Files touched
- plugin/tests/test_leases.py
- plugin/tests/test_louhi.py
- plugin/tests/test_bench_brier.py
- plugin/lib/sampo/louhi.py
- plugin/lib/sampo/bus.py
