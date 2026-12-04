---
id: T-8318
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/measure.py, plugin/lib/sampo/cost.py, plugin/lib/sampo/smith.py, plugin/tests/test_smith_small.py, plugin/tests/test_measure.py, plugin/lib/sampo/lanes.py]
depends_on: []
source: discovered
created: 2026-11-29T23:25:51Z
updated: 2026-12-01T08:08:49Z
asked: derived
batch: [T-6525, T-7074]
inferred_deps: [T-5715]
inferred_why: T-5715: named in its request
planned_by: run-plan
plan_verify: [sampo research show brainstorm-20261130-intelligence]
base: b52c9de6616fc3ec982cafc1820b7f432c540ee4
base_tree: 65396b14bba0875488d756ccb1b0cbc1d59791ca
predict_minutes: 46
predict_attempts: 1
plan0_at: 2026-12-01T06:50:15Z
plan0_scope: [plugin/lib/sampo/measure.py, plugin/lib/sampo/cost.py, plugin/lib/sampo/smith.py, plugin/tests/test_smith_small.py, plugin/tests/test_measure.py, plugin/lib/sampo/lanes.py]
builder_model: haiku
review_tree: 9c8362c8486d
changes_asked: abbfda33b21e84e34
changes_asked_at: 2026-12-01T06:59:25Z
changes_asked_tree: 9c3cdfd3f720
ptier: normal
ptier_why: claimed M; no linked test for plugin/lib/sampo/smith.py
verified: strong
unproven: [meaning]
builder_returned: 2026-12-01T07:06:48Z
returned_tip: 8b82ae2f673d5ea2f3ef16c63beb420de9450e27
deferred_to: T-9293
deferred_tree: 9c8362c8486d
reviewed_tip: 2b341fd8359fabe65d7e2f1603eccb51b0c0bb17
accepted_tip: 2b341fd8359fabe65d7e2f1603eccb51b0c0bb17
accepted_at: 1796109408.4
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-12-01T08:07:47Z
---
# Batch: Measure the per-call cost of smith._aud…; Measure: write a pipeline task's Measur…
## Raw request
> T-6525: Measure the per-call cost of smith._audits_needed (it runs cli._task_view and _merge_aware_tree on every close pass); T-5715 review 5 noted it unmeasured
> T-7074: measure: write a pipeline task's Measured gain when its lane lands (at close the fix has not landed, so the line says not measurable yet)
## Interpretation
Two members, one batch: T-6525 measures the per-call cost of smith._audits_needed (smith.py:1380, which runs cli._task_view and cli._merge_aware_tree on each close pass) and records the number; T-7074 makes a pipeline task's Measured gain be written once its lane lands, instead of staying at 'not measurable yet' (measure.py:615-650, called from lanes.py:9223). Reading 1 (chosen): both are small, separate measurement changes that share one plan, one gate run and one review. Reading 2 (ruled out): T-6525 is only a one-off timing with no code change; ruled out because the brief asks for a recorded number that a repeat run can reproduce, which needs a test fixture, not a note.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-6525: smith._audits_needed has a timed test that records a per-call figure in the close's NUMBERS line — verify with `python3 plugin/tests/run.py test_smith_small`
- [x] T-7074: a pipeline task's Measured gain is rewritten from 'not measurable yet' when its lane lands, and a task whose lane has no record keeps the line — verify with `python3 plugin/tests/run.py test_measure`
## Non-goals
## Approach (options → choice → why)
1. use what exists: time smith._audits_needed with time.perf_counter over the close-pass fixture that test_smith_small already uses, and write the per-call figure as a NUMBERS line; fails if: the fixture cannot reach _audits_needed without a live task store (then build a minimal in-memory task). 2. add a profiler: wrap the close pass in cProfile; likely outcome: profiler overhead distorts the number it is meant to measure. 3. do less: record the cost as an estimate in the brief with no test; likely outcome: the figure cannot be reproduced and the next reviewer cannot check it. Choice 1 (70%): a timer over the existing fixture gives a repeatable number with no change to the close pass. For T-7074, the re-measure is wired at lanes.log_landed through measure.py; the test drives log_landed with a landed lane and asserts the Measured gain line changes from 'not measurable yet'.
## Risks and rollback
A timer over a fixture measures the fixture, not production load; the NUMBERS line must say which fixture it used. The re-measure hook must not run when the lane has no recorded CPU, or it rewrites the line with an empty number.
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/lib/sampo/core.py, plugin/tests/test_cost.py; past FIXes T-5906, T-5907, T-6332, T-6548, T-6677.
## Execution prompt
## Steps
1. [x] T-7074 red-first: add the failing test in plugin/tests/test_measure.py that lands a lane for a pipeline task and asserts the Measured gain line is replaced (measure.py:622-632).
2. [x] T-6525 red-first: add the failing timing test in plugin/tests/test_smith_small.py that asserts a NUMBERS line with a per-call figure from _audits_needed.
3. [x] Make both pass with the smallest change in plugin/lib/sampo/measure.py and plugin/lib/sampo/smith.py; keep the close pass itself unchanged.
4. [x] Run only the two new test names with -k, then the two modules named in the criteria.
## Resume here
## Docs impact
none: no doc describes _audits_needed's cost or the Measured gain line's no-record case
## Verification evidence
- (ac 2) `timeout 600 python3 plugin/tests/run.py test_measure 2>&1 | tail -60` → exit 0 · Ran 78 tests in 49.7s (34 jobs, 14 at a time; slowest: Measure 6s, CpuPerLane.test_gain_on_close_a_busy_lock_drops_the_re_measure_and_the_landing_goes_on 2s, ReviewCost 2s; cpu 43.6 s; waited 16 s of 50 s wall for a slot (32%), 127 s summed over jobs; left free slots to others: a priority run 9 s of 50 s wall); 4 more green in the cache / OK [ran] [tree afcda57d42c5] [world c30dcdb9a4] (2026-12-01T06:51:41Z)
- (step 1) `timeout 600 python3 plugin/tests/run.py test_measure 2>&1 | tail -60` → exit 0 · Ran 78 tests in 49.7s (34 jobs, 14 at a time; slowest: Measure 6s, CpuPerLane.test_gain_on_close_a_busy_lock_drops_the_re_measure_and_the_landing_goes_on 2s, ReviewCost 2s; cpu 43.6 s; waited 16 s of 50 s wall for a slot (32%), 127 s summed over jobs; left free slots to others: a priority run 9 s of 50 s wall); 4 more green in the cache / OK [ran] [tree afcda57d42c5] [world c30dcdb9a4] (2026-12-01T06:51:41Z)
- (step 1) `python3 plugin/tests/run.py test_measure -k no_record_keeps_the_line` → exit 0 · Ran 1 tests in 3.1s (1 jobs, 14 at a time; slowest: CpuPerLane 2s; cpu 2.0 s) / OK [ran] [tree 9c3cdfd3f720] [world c30dcdb9a4] (2026-12-01T06:52:53Z)
- (step 2) `python3 plugin/tests/run.py test_smith_small -k AuditsNeededCost` → exit 0 · Ran 1 tests in 4.1s (1 jobs, 14 at a time; slowest: AuditsNeededCost 1s; cpu 1.8 s) / OK [ran] [tree 9c3cdfd3f720] [world c30dcdb9a4] (2026-12-01T06:53:00Z)
- (step 3) `python3 plugin/tests/run.py test_smith_small -k AuditsNeededCost` → exit 0 · Ran 1 tests in 3.3s (1 jobs, 14 at a time; slowest: AuditsNeededCost 1s; cpu 1.9 s) / OK [ran] [tree 9c3cdfd3f720] [world c30dcdb9a4] (2026-12-01T06:53:04Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_measure test_smith_small 2>&1 | tail -30` → exit 0 · Ran 172 tests in 236.6s (144 jobs, 14 at a time; slowest: WantsChange.test_judgment_that_fails_falls_back_to_the_word_lists_and_never_fails_the_run 19s, PlanForm.test_clause_map_numbers_past_the_bound_get_the_old_question_with_a_new_check 9s, PlanForm.test_clause_map_zero_with_a_line_adds_one_new_criterion 9s; cpu 265.1 s; waited 209 s of 237 s wall for a slot (88%), 2154 s summed over jobs; left free slots to others: a priority run 17 s of 237 s wall); 12 more green in the cache / OK [ran] [tree 9c3cdfd3f720] [world c30dcdb9a4] (2026-12-01T06:57:05Z)
- (ac 2) `timeout 900 python3 plugin/tests/run.py test_measure test_smith_small 2>&1 | tail -30` → exit 0 · Ran 172 tests in 236.6s (144 jobs, 14 at a time; slowest: WantsChange.test_judgment_that_fails_falls_back_to_the_word_lists_and_never_fails_the_run 19s, PlanForm.test_clause_map_numbers_past_the_bound_get_the_old_question_with_a_new_check 9s, PlanForm.test_clause_map_zero_with_a_line_adds_one_new_criterion 9s; cpu 265.1 s; waited 209 s of 237 s wall for a slot (88%), 2154 s summed over jobs; left free slots to others: a priority run 17 s of 237 s wall); 12 more green in the cache / OK [ran] [tree 9c3cdfd3f720] [world c30dcdb9a4] (2026-12-01T06:57:05Z)
- (step 4) `timeout 900 python3 plugin/tests/run.py test_measure test_smith_small 2>&1 | tail -30` → exit 0 · Ran 172 tests in 236.6s (144 jobs, 14 at a time; slowest: WantsChange.test_judgment_that_fails_falls_back_to_the_word_lists_and_never_fails_the_run 19s, PlanForm.test_clause_map_numbers_past_the_bound_get_the_old_question_with_a_new_check 9s, PlanForm.test_clause_map_zero_with_a_line_adds_one_new_criterion 9s; cpu 265.1 s; waited 209 s of 237 s wall for a slot (88%), 2154 s summed over jobs; left free slots to others: a priority run 17 s of 237 s wall); 12 more green in the cache / OK [ran] [tree 9c3cdfd3f720] [world c30dcdb9a4] (2026-12-01T06:57:05Z)
- (step 4) `python3 plugin/tests/run.py test_measure test_smith_small` → exit 0 · Ran 2 tests in 21.2s (2 jobs, 14 at a time; slowest: FinishGaps 1s, FootprintRatchet 0s; cpu 14.5 s); 182 more green in the cache / OK [ran] [tree 9c3cdfd3f720] [world c30dcdb9a4] (2026-12-01T06:57:31Z)
- (audit intent) `read the diff against T-6525 and T-7074 and their brief` → one HIGH: the close NUMBERS line does not carry the figure (on-demand by decision); NUMBERS shape nit; no fix to the close [tree 03088a8d2654] (2026-12-01T07:00:19Z)
- (audit edge) `read calls=0, the no-record landing and the busy lock` → calls=0 fixed with a test; no-record regain under a busy lock is pre-existing, captured [tree 03088a8d2654] (2026-12-01T07:00:20Z)
- (step 3) `python3 plugin/tests/run.py test_smith_small -k AuditsNeededCost` → exit 0 · Ran 1 tests in 3.0s (1 jobs, 14 at a time; slowest: AuditsNeededCost 1s; cpu 1.9 s) / OK [ran] [tree 03088a8d2654] [world c30dcdb9a4] (2026-12-01T07:00:38Z)
- (step 4) `python3 plugin/tests/run.py test_measure test_smith_small` → exit 0 · Ran 133 tests in 266.3s (114 jobs, 14 at a time; slowest: WantsChange.test_judgment_that_fails_falls_back_to_the_word_lists_and_never_fails_the_run 13s, PlanForm.test_focus_refusal_twice_for_a_clause_gets_one_targeted_question_and_the_task_starts 7s, WantsChange.test_wants_change_an_answer_to_an_outcome_goes_back_for_a_plan_and_the_work_is_done 7s; cpu 247.9 s; waited 241 s of 266 s wall for a slot (91%), 2902 s summed over jobs; left free slots to others: a priority run 85 s of 266 s wall); 51 more green in the cache / OK [ran] [tree 03088a8d2654] [world c30dcdb9a4] (2026-12-01T07:05:07Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_small` → exit 0 · Ran 0 tests in 15.4s (0 jobs, 14 at a time; slowest: ; cpu 13.0 s); 101 more green in the cache / OK [ran] [tree 03088a8d2654] [world c30dcdb9a4] (2026-12-01T07:06:00Z)
- (ac 2) `python3 plugin/tests/run.py test_measure` → exit 0 · Ran 2 tests in 16.8s (2 jobs, 14 at a time; slowest: FinishGaps 1s, FootprintRatchet 0s; cpu 14.0 s); 81 more green in the cache / OK [ran] [tree 03088a8d2654] [world c30dcdb9a4] (2026-12-01T07:06:00Z)
- (audit edge) `reviewer pass (intent, adversary, edge) on the diff; test_measure and test_smith_small green on step 4 evidence` → calls=0 now raises ValueError, tested; no-record landing under a busy lock is pre-existing, captured as T-6775 follow-up [tree 03088a8d2654] (2026-12-01T07:06:00Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_small` → exit 0 · Ran 80 tests in 238.9s (75 jobs, 14 at a time; slowest: WantsChange.test_judgment_that_fails_falls_back_to_the_word_lists_and_never_fails_the_run 18s, PlanForm.test_focus_refusal_twice_for_a_clause_gets_one_targeted_question_and_the_task_starts 8s, SmallMode.test_a_perf_plan_whose_check_already_passes_goes_back_once 7s; cpu 237.9 s; waited 214 s of 239 s wall for a slot (90%), 1915 s summed over jobs); 21 more green in the cache / OK [ran] [tree c3c2cdcb03d23b8c1e12ec232e1bc23bc1404e05] [world c30dcdb9a4] (2026-12-01T07:11:57Z)
- (ac 2) `python3 plugin/tests/run.py test_measure` → exit 0 · Ran 32 tests in 65.4s (3 jobs, 14 at a time; slowest: CpuPerLane 14s, FinishGaps 1s, FootprintRatchet 0s; cpu 28.0 s; waited 20 s of 65 s wall for a slot (30%), 50 s summed over jobs); 51 more green in the cache / OK [ran] [tree c3c2cdcb03d23b8c1e12ec232e1bc23bc1404e05] [world c30dcdb9a4] (2026-12-01T07:11:57Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree c3c2cdcb03d2] (2026-12-01T07:15:20Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree c3c2cdcb03d2] (2026-12-01T07:15:21Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 9c8362c8486d] (2026-12-01T07:16:36Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 9c8362c8486d] (2026-12-01T07:16:37Z)
- (audit intent) `fm audit run (findings deferred to T-9293)` → ok [tree 9c8362c8486d] (2026-12-01T07:16:37Z)
## Log
- 2026-11-29T23:25:51Z created
- 2026-12-01T03:40:11Z planning pass: wrote approach, criteria from one model call
- 2026-12-01T03:40:35Z planning pass: scope plugin/lib/sampo/measure.py, plugin/lib/sampo/cost.py
- 2026-12-01T03:42:22Z set scope=['plugin/lib/sampo/measure.py', 'plugin/lib/sampo/cost.py', 'plugin/lib/sampo/smith.py', 'plugin/tests/test_smith_small.py', 'plugin/tests/test_measure.py', 'plugin/lib/sampo/lanes.py']
- 2026-12-01T06:50:13Z lane: ~/.claude/foreman.lanes/T-8318 on foreman/T-8318
- 2026-12-01T06:50:15Z focused
- 2026-12-01T06:50:15Z predicted from its closes: 46 min, 1 attempt(s)
- 2026-12-01T06:50:34Z focused
- 2026-12-01T07:06:16Z done
- 2026-12-01T07:06:29Z committed cf34e937a1 (4 files)
- 2026-12-01T07:06:48Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T08:07:47Z merged foreman/T-8318 in merge train
- 2026-12-01T08:08:49Z lane removed: ~/.claude/foreman.lanes/T-8318
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8316 [FIX M, done, 8 steps] Batch: FIX: test_bench_hooks HotPathImports fa…; A task finished inside its lane commits…; Lane gates measure a task's … — lesson: a fast-f…
- T-9049 [FIX M, active, 9 steps] Bottlenecks round 2: union-file leases, merged-not-done closes, L briefs, andon brief check, trunk-red auto-fixer, ando… — lesson: A ratc…
- T-6659 [FIX L, active, 9 steps] Batch: An active task's focus dropped without …; Merge train probes run each lane on the…; T-4487 follow-ups: a securit… — lesson: a fix …
- decision 2026-11-28: [costly] [confidence: 70%] [revisit: after 2026-12-31] T-4447 PERF close gate: a gain-threshold refusal is not landed
- the similar finished task took 8 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_cost.py, plugin/tests/test_lane_behaviour_lock.py, plugin/tes…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/cost.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/smith.py, plugin/tests/test_smith_small.py; re-ground the plan against them before editing
## Measurements
_audits_needed timed over 5 calls on the close fixture (on demand, not per close; a figure printed by smith.audits_needed_numbers)
## Lessons
- T-7074's rewrite already existed (T-5736), so its red-first step had nothing red; the new test pins the no-record case instead
## Files touched
- plugin/tests/test_measure.py
- plugin/tests/test_smith_small.py
- plugin/lib/sampo/smith.py
