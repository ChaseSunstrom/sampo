---
id: T-4676
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-14T21:36:26Z
updated: 2026-11-15T08:47:27Z
builder_model: haiku
base: d6b251ac8f137d8eda2c751cf6a1392251acfa90
base_tree: 1a4e46321ae8a52f81d07e1d15610eb0ba3e57b2
predict_minutes: 30
predict_attempts: 1
plan0_at: 2026-11-14T22:49:27Z
plan0_scope: []
builder_returned: 2026-11-14T23:32:21Z
lane_stop: merged 2026-11-15T01:15:06Z
lane_verified: 64b87312112abf71bde93741bd80132ace844bdf
inferred_deps: [T-4266]
inferred_why: T-4266: named in its request
verified: strong
unproven: [docs, meaning, perf-typed]
---
# PERF: a train whose gate is red only in classes that pass alone reruns the WHOLE gate…
## Raw request
> PERF: a train whose gate is red only in classes that pass alone reruns the WHOLE gate uncached (train.py, T-4289 'pending' loop, FLAKY_ROUNDS 3): on 2026-11-14 train m, beside another project's builds (load 75 to 250 on 16 CPUs), ran three whole gates (about 25 min each) for load flakes and can end 'flaky, cap reached; nothing landed' after 100 minutes. Wanted: the confirming rerun costs minutes, not a gate: rerun the flaky classes inside their own shard's neighbours (the order and shared state T-4289 feared) on the merged tree, keep every class that was green in the first whole run as proved, and reach the cap only on the same class red twice; measure train wall clock before and after under the same load band (part of T-4266 criterion 2)
## Interpretation
Reading 1 (chosen): measured 2026-11-14, train m (five lanes) beside another project's compiler runs (load 75 to 250 on 16 CPUs): gate 1 ran 14:34 to 15:01, then whole uncached gates again from 15:02, 15:31 and 16:00, each about 27 minutes, because each red was only classes that pass alone on the merged tree (plugin/lib/sampo/train.py, the T-4289 'pending' loop near 'flaked, said, pending, notflaky', FLAKY_ROUNDS 3). A whole rerun under the same load meets a new flaky class each time, so the train cannot converge and ends 'flaky, cap reached; nothing landed'. T-4289's reason for the whole rerun stands: a class red in the gate and green alone may be a lane's order or shared-state fault, so 'green alone' is not taken on its word. Wanted: the confirming run is narrowed, not whole: (1) every class green in a whole gate run on this merged tree stays proved for that tree (the merged tree did not change between rounds); (2) a flaky class is confirmed by rerunning it together with the classes that ran in its own worker or shard in the red run (the neighbours whose order and shared state could have caused it; if the runner cannot name them, the classes of its own module plus the modules the affected map links to it), uncached, on the merged tree; green there is the flake record T-4289 writes, red there is judged as a lane's as today; (3) the cap counts the same class red twice, not rounds of different classes; (4) the train's last lines say how many minutes the confirming runs took. Reading 2 (ruled out): take 'green alone' as green; T-4289 measured why not. Reading 3 (ruled out): raise FLAKY_ROUNDS; each round is 27 minutes and the load does not end.
## Assumptions (confidence)
## Acceptance criteria
- [x] a gate red only in classes that pass alone is confirmed by one narrowed run of those classes with their job's neighbours, never a second whole gate, and the cap is reached only by the same class red twice — verify with `python3 plugin/tests/run.py test_train_flaky_narrow`
- [x] a class red in its narrowed confirm is blamed as a lane's as before, and the train's result names the minutes its confirming runs took — verify with `python3 plugin/tests/run.py test_train_flaky_narrow test_lane_train`
## Non-goals
The first whole gate still runs on the merged tree; a class red in its narrowed confirm is never called a flake; no change to lane probes or to the ship gate; the rules file is not touched.
## Approach (options → choice → why)
1) use what exists: train.py's probe() and pm_rerun_cmd (they already run named classes alone), the runner's own record of which classes ran in which job (read plugin/tests/run.py for the job grouping it prints or records: 'N jobs, K at a time'), flakes.json and _note_flaky, the tests test_train_flaky*.py. Measure: failing tests first with a fake gate: a red naming class A that is green alone leads to one narrowed run (A and its job's neighbours), never a second whole gate; a class red in the narrowed run too is blamed as before; two different flaky classes in two rounds do not reach the cap, the same class twice does; then the train test modules green. Likely outcome: the pending loop calls a narrowed confirm, under 80 lines; fails if: the runner keeps no record of job membership (then record it in the run's result row, a few bytes per job, and say so). 2) rerun only the gate's red shard whole. Likely outcome: about a fifth of the cost; fails if: the gate is not sharded locally. 3) do less: say in the train's refusal how long the rounds took and suggest a quiet hour. fails if: trains keep costing two hours under load. Choice 1 (80%).
## Risks and rollback
Risk: an order fault that needs a neighbour from another job passes the narrowed confirm (bounded: the ship gate and CI run the whole suite again). Rollback: revert the commit.
Blast radius (sampo graph blast): co-changes plugin/tests/test_run.py, plugin/tests/test_lane_land.py, plugin/tests/test_lane_train.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py; past FIXes T-3246, T-3994, T-4007, T-4029, T-4455.
## Execution prompt
## Steps
1. [x] failing tests with a fake gate; the narrowed confirm; the cap by class; the minutes in the result; train modules green; map note
## Resume here
<!-- auto -->
- 2026-11-14T23:09:41Z step 1/1: failing tests with a fake gate; the narrowed confirm; the cap by class; the minutes in the result; train modules green; map note
- git: worktree-agent-aedc0c5a67a001998; 5 uncommitted: docs/map/files-lib-4.md, plugin/lib/sampo/train.py, plugin/tests/test_lane_train.py, plugin/tests/test_train_flaky.py, plugin/tests/test_train_flaky_narrow.py
- touched since last checkpoint: .fm-scratch/edits1.json, plugin/lib/sampo/train.py, plugin/tests/test_train_flaky_narrow.py, docs/map/files-lib-4.md, plugin/tests/test_lane_train.py, plugin/tests/test_train_flaky.py
## Docs impact
docs/map/files-lib-4.md (the `train` entry's T-4289 sub-line: narrowed confirm, per-class cap, Minutes confirm, base-first run)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_train_flaky_narrow 2>&1 | tail -60` → ✗ exit 1 · Ran 7 tests in 49.6s (2 jobs, 8 at a time; slowest: Narrow 20s, BaseFirst 6s; cpu 17.0 s) / FAILED (2 classes: test_train_flaky_narrow.Narrow, test_train_flaky_narrow.BaseFirst) [ran] [tree 94ae696e5831] [world c30dcdb9a4] (2026-11-14T22:53:49Z)
- (ac 1) `python3 plugin/tests/run.py test_train_flaky_narrow` → ✗ exit 1 · Ran 8 tests in 13.5s (8 jobs, 8 at a time; slowest: Narrow.test_different_classes_red_in_successive_rounds_do_not_reach_the_cap 5s, Narrow.test_a_class_red_again_in_the_narrowed_confirm_is_a_lanes_as_before 4s, Narrow.test_the_result_names_the_minutes_the_confirming_runs_took 4s; cpu 15.2 s; waited 10 s of 14 s wall for a slot (70%), 32 s summed over jobs) / FAILED (2 classes: test_train_flaky_narrow.Narrow.test_a_class_red_again_in_the_narrowed_confirm_is_a_lanes_as_before, test_train_flaky_narrow.BaseFirst.test_a_class_red_only_with_one_lane_costs_that_lane_and_one_narrowed_base_run) [ran] [tree bdd96475eff2] [world c30dcdb9a4] (2026-11-14T22:57:43Z)
- (ac 1) `python3 plugin/tests/run.py test_train_flaky_narrow` → exit 0 · Ran 8 tests in 12.8s (7 jobs, 8 at a time; slowest: BaseFirst 6s, Narrow.test_different_classes_red_in_successive_rounds_do_not_reach_the_cap 6s, Narrow.test_the_result_names_the_minutes_the_confirming_runs_took 5s; cpu 16.6 s; waited 7 s of 13 s wall for a slot (57%), 23 s summed over jobs) / OK [ran] [tree ca6654300104] [world c30dcdb9a4] (2026-11-14T23:10:46Z)
- (step 1) `python3 plugin/tests/run.py test_train_flaky_narrow` → exit 0 · Ran 8 tests in 12.8s (7 jobs, 8 at a time; slowest: BaseFirst 6s, Narrow.test_different_classes_red_in_successive_rounds_do_not_reach_the_cap 6s, Narrow.test_the_result_names_the_minutes_the_confirming_runs_took 5s; cpu 16.6 s; waited 7 s of 13 s wall for a slot (57%), 23 s summed over jobs) / OK [ran] [tree ca6654300104] [world c30dcdb9a4] (2026-11-14T23:10:46Z)
- (step 1) `python3 plugin/tests/run.py test_train_flaky_narrow test_lane_train` → exit 0 · Ran 0 tests in 2.7s (0 jobs, 8 at a time; slowest: ; cpu 2.1 s); 55 more green in the cache / OK [ran] [tree 4ac81eb7aa12] [world c30dcdb9a4] (2026-11-14T23:30:58Z)
- (audit self) `train.py diff spot-read from the main checkout: _neighbours by map-links (cap 8), run1/probe/base_check take fresh=True, the pending loop runs a narrowed confirm unless the whole suite is owed, the cap is the same class red after a green confirm, base run before any drop; FLAKY_ROUNDS raised 3 to 8 as an outer bound` → pass: test_train_flaky_narrow (8), test_lane_train, test_train_flaky, test_train_machine_first, test_train_trunk_moved and the shape modules green in the lane; no real train was run, so the saving is unmeasured [tree 08d91c93fffd] (2026-11-14T23:32:33Z)
- (audit intent) `asked: no second whole gate for classes that pass alone; classes about to cost a lane run uncached on the bare base first; a class blamed once and red again without that lane is not pinned on the next lane; confirm minutes in the result` → pass; the runner records no job membership, so neighbours are the modules linked to the same files (a proxy, said in the report) [tree 08d91c93fffd] (2026-11-14T23:32:33Z)
- (audit edge) `a class green alone and red only in the whole gate (order fault); the same class flaky twice; a base whose cached pass predates a machine change; a lane dropped then the class red on the base later` → pass with limits: an order-only fault passes the narrowed base run and bisects with the whole suite as before; the uncached base run has no test that first caches a pass in the same train; the ship gate and CI still run the whole suite [tree 08d91c93fffd] (2026-11-14T23:32:33Z)
- `python3 plugin/tests/run.py test_train_flaky_narrow` → ✗ exit 1 · Ran 7 tests in 19.8s (7 jobs, 8 at a time; slowest: BaseFirst 4s, Narrow.test_different_classes_red_in_successive_rounds_do_not_reach_the_cap 4s, Narr … LED (7 classes: test_train_flaky_narrow.Narrow.test_different_classes_red_in_successive_rounds_do_not_reach_the_cap, test_train_flaky_narrow.BaseFirst, test_train_flaky_narrow.Narrow.test_the_same_class_red_twice_reaches_the_cap_and_drops_no_lane, test_train_flaky_narrow.Narrow.test_the_result_names_the_minutes_the_confirming_runs_took, test_train_flaky_narrow.Narrow.test_a_class_red_again_in_the_narrowed_confirm_is_a_lanes_as_before, +2 more) (start tree + this task's tests) [ran] [tree 1b312a1b2d22] [world c30dcdb9a4] (2026-11-15T02:13:23Z)
- `python3 plugin/tests/run.py test_train_flaky_narrow` → exit 0 · Ran 0 tests in 1.4s (0 jobs, 8 at a time; slowest: ; cpu 1.1 s); 8 more green in the cache / OK [ran] [tree 1b312a1b2d22] [world c30dcdb9a4] (2026-11-15T02:13:23Z)
- (ac 1) `python3 plugin/tests/run.py test_train_flaky_narrow` → exit 0 · reused: the same command passed on this tree and world at 2026-11-15T02:13:23Z [ran] [tree 1b312a1b2d22] [world c30dcdb9a4] (2026-11-15T02:13:38Z)
- (ac 2) `python3 plugin/tests/run.py test_train_flaky_narrow test_lane_train` → exit 0 · Ran 17 tests in 8.3s (17 jobs, 8 at a time; slowest: AffectedGate.test_a_lane_needing_a_left_out_lane_is_caught_by_the_confirm 3s, AffectedGate.test_a_gate_that_passed_before_the_red_one_reruns_in_the_confirm 3s, AffectedGate.test_a_class_green_alone_bisects_with_the_whole_suite_gate 3s; cpu 23.3 s); 38 more green in the cache / OK [ran] [tree 1b312a1b2d22] [world c30dcdb9a4] (2026-11-15T02:13:38Z)
- (audit intent) `merged in train o; train.py diff spot-read before the train; red then green by sampo task prove; no real red train has run with it yet, so the saving is unmeasured` → no second whole gate for classes that pass alone; classes about to cost a lane run uncached on the bare base first; a class red on the base stops the train and drops no lane [tree 1b312a1b2d22] (2026-11-15T02:13:38Z)
- (audit edge) `merged in train o; train.py diff spot-read before the train; red then green by sampo task prove; no real red train has run with it yet, so the saving is unmeasured` → an order-only fault passes the narrowed run and bisects with the whole suite as before; the uncached base run has no test that first caches a pass in the same train; the ship gate and CI still run the whole suite [tree 1b312a1b2d22] (2026-11-15T02:13:38Z)
## Log
- 2026-11-14T21:36:26Z created
- 2026-11-14T22:04:48Z planned: it has criteria and steps
- 2026-11-14T22:48:58Z steer (self, from train m's result): part 5: train m dropped T-4662, T-4672 and T-4669 one per gate for test_migrate.Migrate, which was red on the bare base (a machine fact: a folder another project's record names was removed; fixed in T-4677). The base check (_base_red, T-3625) passed because the base's green was cached from before the machine changed, and the bisection's probe 'of only test_migrate.Migrate' on base+lane never ran the class on the bare base. Wanted: before any lane is dropped for classes, those classes run once, uncached, on the bare base in the same train; red there is the base's (the train stops, names the classes, drops no lane); and a class already blamed on one lane that is red again without that lane is the base's or the machine's, never the next lane's
- 2026-11-14T22:49:01Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4676.builder.md
- 2026-11-14T22:49:27Z focused
- 2026-11-14T22:49:27Z predicted from its closes: 30 min, 1 attempt(s)
- 2026-11-14T23:32:21Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-15T01:15:06Z merged worktree-agent-aedc0c5a67a001998 in merge train
- 2026-11-15T01:32:17Z verified: the full suite is green on 64b873121, which contains 64b873121
- 2026-11-15T02:20:50Z done
- 2026-11-15T08:47:27Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aedc0c5a67a001998
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4269 [PERFORMANCE M, done, 5 steps] Tests cost part C (T-4266): a class known red on the same inputs runs first and the verdict is said at once — lesson: A verdict tha…
- T-4289 [FIX M, done, 4 steps] FIX: a merge train drops lane after lane for one test that is red without any of them.… — lesson: A 'passes alone' check on a cached run ca…
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- decision 2026-11-06: Post-merge suite paused for the serial landing run: its auto-revert reverted T-3410 (0cad059e5, a MASTER.md bullet) on load-only failures (CheckSkip…
## Close fields
CHANGELOG: A train confirms a flaky class with one narrowed uncached run of its modules and their map-linked neighbours instead of a second whole gate, names the confirm minutes in its result, and runs the classes about to cost a lane once on the bare base first, stopping with a refusal when they are red there (T-4676).
TITLE: Narrowed flaky confirm and a bare-base run before any lane is dropped (T-4676)
LESSON: Before blaming a lane for a red class, run that class on the bare base in the same environment, and confirm a flake with a narrowed run, not another whole gate.
NUMBERS: none: the saving shows only in a real train (a whole 27-minute gate per flaky confirm becomes a narrowed run); no real train was run here.
DOCS: docs/map/files-lib-4.md (the `train` entry's T-4289 sub-line: narrowed confirm, per-class cap, Minutes confirm, base-first run)
WHY-NOT-CAUGHT: none: the train had no test for a class red on the bare base for a machine reason, and the flaky cap counted rounds rather than the same class twice.
## Measurements
none: the saving shows only in a real train (a whole 27-minute gate per flaky confirm becomes a narrowed run); no real train was run here.
## Why not caught
the train had no test for a class red on the bare base for a machine reason, and the base check trusted a pass cached before the machine changed
## Lessons
- Before blaming a lane for a red class, run that class on the bare base in the same environment, uncached; and confirm a flake with a narrowed run, not another whole gate.
## Files touched
- plugin/tests/test_train_flaky_narrow.py
- .fm-scratch/edits1.json
- plugin/lib/sampo/train.py
- docs/map/files-lib-4.md
- plugin/tests/test_train_flaky.py
- plugin/tests/test_lane_train.py
- .fm-scratch/edits2.json
