---
id: T-5982
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-22T21:00:57Z
updated: 2026-11-22T22:20:22Z
asked: derived
builder_model: sonnet
base: ddad024ccb17e5ad04cdeed69e4dd0e0133c29ac
base_tree: 0018d016ea4584a851a47058785257f07993044c
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-22T21:01:20Z
plan0_scope: []
pilot_for: 2026-11-22T21:54:10Z
review_tree: 3eabf26714ed
pilot_tip: 5d21434be635a3eb588ab77645a1fbb3a3f4219d
pilot_done_for: 2026-11-22T21:54:10Z
builder_returned: 2026-11-22T21:54:10Z
reviewed_tip: 5d21434be635a3eb588ab77645a1fbb3a3f4219d
ptier: small
ptier_why: claimed S
accepted_at: 1795384459.5
lane_stop: merged 2026-11-22T22:09:46Z
verified: strong
---
# A lane's own criterion and new tests are never excused as known red at its train gate or close
## Raw request
> A lane's own criterion and new tests are never excused as known red at its train gate or close
## Interpretation
T-5179 landed in the 14:51 live train with its own criterion test (test_moons_ground) failing: run.py reported 'known red again' for it, so the gate passed and trunk went red; the close then refused it. Reading 1 (chosen): when a train gate or a close runs a lane's tests, the lane's own criterion commands and the test files it adds or changes count red as red even if run.py's known-red list holds them; known red excuses only tests the lane did not touch. Reading 2: drop the known-red list; ruled out, pre-existing reds would block every train.
## Assumptions (confidence)
## Acceptance criteria
- [x] a fixture lane whose own new test is on the known-red list is held at the train gate with that test named, while a known-red test it did not touch still passes the gate — verify with `python3 plugin/tests/run.py test_train test_run -k KnownRed`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: the gate already knows the lane's touched tests (affected set) and its criteria; pass them to run.py as never-excused ids. fails if: run.py's known-red handling has no per-call override (add an env or flag). 2) Hold every lane whose close would refuse, before the merge. fails if: closes are slower than gates. 3) Do less: warn on known red in a lane's own tests. fails if: it still lands red. Choice 1 (85%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first with a fixture known-red list; pass the lane's own tests as never-excused
## Resume here
<!-- auto -->
- 2026-11-22T21:39:45Z steps 1/1 done
- git: worktree-agent-a9b97c5d74905de00; 4 uncommitted: plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/tests/test_train.py
- touched since last checkpoint: plugin/lib/sampo/core.py, plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py, plugin/tests/test_train.py, .fm-scratch/probe.py
## Docs impact
none: no documented behaviour changed (code docstrings carry the rule)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_train test_run -k KnownRed` → exit 0 · Ran 28 tests in 34.6s (21 jobs, 16 at a time; slowest: LeftoverKnownRed.test_a_refusal_naming_a_class_that_is_not_red_is_closed_as_before 5s, LeftoverKnownRed.test_a_refusal_that_failed_a_build_or_lint_command_is_closed_though_it_names_a_red_class 5s, LeftoverKnownRed.test_the_skipped_leftover_is_requeued_when_the_classes_go_green 5s; cpu 37.2 s; waited 29 s of 35 s wall for a slot (84%), 407 s summed over jobs; left free slots to others: a priority run 13 s of 35 s wall) / OK [ran] [tree 69d3b9bac72a] [world c30dcdb9a4] (2026-11-22T21:19:13Z)
- (step 1) `python3 plugin/tests/run.py test_train test_run -k KnownRed` → exit 0 · Ran 28 tests in 34.6s (21 jobs, 16 at a time; slowest: LeftoverKnownRed.test_a_refusal_naming_a_class_that_is_not_red_is_closed_as_before 5s, LeftoverKnownRed.test_a_refusal_that_failed_a_build_or_lint_command_is_closed_though_it_names_a_red_class 5s, LeftoverKnownRed.test_the_skipped_leftover_is_requeued_when_the_classes_go_green 5s; cpu 37.2 s; waited 29 s of 35 s wall for a slot (84%), 407 s summed over jobs; left free slots to others: a priority run 13 s of 35 s wall) / OK [ran] [tree 69d3b9bac72a] [world c30dcdb9a4] (2026-11-22T21:19:13Z)
- (step 1) `python3 plugin/tests/run.py test_train test_run -k KnownRed` → exit 0 · Ran 30 tests in 24.6s (13 jobs, 16 at a time; slowest: LeftoverKnownRed 23s, GateKnownRed 5s, CloseKnownRed 4s; cpu 35.4 s) / OK [ran] [tree 425e8df94f50] [world c30dcdb9a4] (2026-11-22T21:24:31Z)
- `python3 plugin/tests/run.py test_train test_run -k KnownRed` → ✗ exit 1 · Ran 30 tests in 8.4s (23 jobs, 16 at a time; slowest: LeftoverKnownRed.test_a_refusal_that_failed_a_build_or_lint_command_is_closed_though_it_names_a_ … red_classes_is_skipped_with_one_line 5s; cpu 39.6 s) / FAILED (7 classes: test_train.LeftoverKnownRed.test_a_leftover_that_changed_the_red_test_itself_is_closed_not_waited_out, test_train.CloseKnownRed, test_train.BehindKnownRed, test_train.GateKnownRed.test_a_lane_that_edits_a_known_red_test_is_held_with_it_named_and_an_untouched_one_passes, test_train.LeftoverKnownRed.test_a_fix_the_refusal_waits_for_never_owns_a_lanes_own_red_test, +2 more) (start tree + this task's tests) [ran] [tree bdd167f8227b] [world c30dcdb9a4] (2026-11-22T21:30:22Z)
- `python3 plugin/tests/run.py test_train test_run -k KnownRed` → exit 0 · Ran 30 tests in 5.7s (23 jobs, 16 at a time; slowest: LeftoverKnownRed.test_the_skipped_leftover_is_requeued_when_the_classes_go_green 5s, LeftoverKnownRed.test_a_leftover_refused_only_on_known_red_classes_is_skipped_with_one_line 5s, LeftoverKnownRed.test_a_refusal_that_failed_a_build_or_lint_command_is_closed_though_it_names_a_red_class 5s; cpu 36.9 s) / OK [ran] [tree bdd167f8227b] [world c30dcdb9a4] (2026-11-22T21:30:22Z)
- (ac 1) `python3 plugin/tests/run.py test_train test_run -k KnownRed 2>&1 | tail -15` → exit 0 · Ran 41 tests in 30.1s (17 jobs, 16 at a time; slowest: LeftoverKnownRed 27s, CloseKnownRed 4s, ExcuseSitesKnownRed 4s; cpu 41.9 s; waited 12 s of 30 s wall for a slot (40%), 95 s summed over jobs) / OK [ran] [tree eb496f1018eb] [world c30dcdb9a4] (2026-11-22T21:42:01Z)
- (step 1) `python3 plugin/tests/run.py test_train test_run -k KnownRed` → exit 0 · Ran 41 tests in 51.4s (26 jobs, 16 at a time; slowest: LeftoverKnownRed.test_the_skipped_leftover_is_requeued_when_the_classes_go_green 6s, LeftoverKnownRed.test_a_refusal_that_failed_a_build_or_lint_command_is_closed_though_it_names_a_red_class 6s, LeftoverKnownRed.test_a_refusal_naming_a_class_that_is_not_red_is_closed_as_before 6s; cpu 45.9 s; waited 48 s of 51 s wall for a slot (92%), 354 s summed over jobs; left free slots to others: a priority run 12 s of 51 s wall) / OK [ran] [tree 3eabf26714ed] [world c30dcdb9a4] (2026-11-22T21:52:07Z)
- `python3 plugin/tests/run.py test_train test_run -k KnownRed` → ✗ exit 1 · Ran 41 tests in 52.3s (26 jobs, 16 at a time; slowest: LeftoverKnownRed.test_the_skipped_leftover_is_requeued_when_the_classes_go_green 6s, LeftoverKn … s: test_train.LeftoverKnownRed.test_a_leftover_that_changed_the_red_test_itself_is_closed_not_waited_out, test_train.ExcuseSitesKnownRed, test_train.CloseKnownRed.test_a_task_that_edits_the_red_test_itself_is_refused_not_excused, test_train.GateKnownRed.test_a_lane_that_edits_a_known_red_test_is_held_with_it_named_and_an_untouched_one_passes, test_train.LeftoverKnownRed.test_a_fix_the_refusal_waits_for_never_owns_a_lanes_own_red_test, +4 more) (start tree + this task's tests) [ran] [tree 3eabf26714ed] [world c30dcdb9a4] (2026-11-22T21:53:48Z)
- `python3 plugin/tests/run.py test_train test_run -k KnownRed` → exit 0 · Ran 41 tests in 44.6s (18 jobs, 16 at a time; slowest: LeftoverKnownRed 34s, ExcuseSitesKnownRed 4s, CloseKnownRed.test_a_task_that_edits_the_red_test_itself_is_refused_not_excused 3s; cpu 43.5 s; waited 20 s of 45 s wall for a slot (45%), 169 s summed over jobs) / OK [ran] [tree 3eabf26714ed] [world c30dcdb9a4] (2026-11-22T21:53:48Z)
- (audit intent) `round-1 fm-reviewer (sonnet) found 2 HIGH + 3 MEDIUM + 1 edge; final fix 5d21434be per builder evidence: KnownRed 41 OK, prove red->green, broad train/postmerge/close, lane_train, left_out, docs, affected pass` → met: a lane's own criterion modules are whole and never excused on gate, shape forgiveness, put-back or behind verify; walker ExcuseSitesKnownRed pins every excuse site [tree 3eabf26714ed] (2026-11-22T21:54:17Z)
- (audit adversary) `round-1 review adversary lens (-k words, :: forms, path injection) plus fix: strict regex keeps test_* names only, files must exist` → ok after fix: command text cannot inject a path; every criterion form parsed (FORMS table) [tree 3eabf26714ed] (2026-11-22T21:54:17Z)
- (audit edge) `round-1 edge finding (unlisted diff blamed innocent lanes) plus fix` → ok after fix: an unlisted lane is held alone with _UNLISTED, no bisect, no other lane blamed [tree 3eabf26714ed] (2026-11-22T21:54:17Z)
- (ac 1) `python3 plugin/tests/run.py test_train test_run -k KnownRed` → exit 0 · Ran 41 tests in 36.4s (18 jobs, 16 at a time; slowest: LeftoverKnownRed 32s, ExcuseSitesKnownRed 5s, CloseKnownRed.test_a_task_that_leaves_the_red_test_alone_is_still_excused_as_the_baselines 2s; cpu 43.5 s) / OK [ran] [tree c760d954188c] [world c30dcdb9a4] (2026-11-22T22:10:43Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5d21434be)` → as recorded before the merge, after lane tip 5d21434be [tree c760d954188c] (2026-11-22T22:10:43Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5d21434be)` → as recorded before the merge, after lane tip 5d21434be [tree c760d954188c] (2026-11-22T22:10:43Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5d21434be)` → as recorded before the merge, after lane tip 5d21434be [tree c760d954188c] (2026-11-22T22:10:43Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5d21434be)` → as recorded before the merge, after lane tip 5d21434be [tree c760d954188c] (2026-11-22T22:10:43Z)
## Log
- 2026-11-22T21:00:57Z created
- 2026-11-22T21:01:03Z set priority=urgent
- 2026-11-22T21:01:07Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5982.builder.md
- 2026-11-22T21:01:20Z focused
- 2026-11-22T21:01:20Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-22T21:08:13Z steer: widen to the class — every way a red reaches trunk through the live train. Evidence 15:01 land: test_moons_ground (known-red excuse), test_map_room (known red), test_lane_land -k stale (not marked known red: the train gate never ran it, so an affected-set or cull miss) -> T-5981/T-5983/T-5984. Sweep known-red excuses, affected-set selection for combined batches, and the repo-shape cull.
- 2026-11-22T21:30:43Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-22T21:34:38Z lane pilot: pilot could not run: no JSON answer
- 2026-11-22T21:54:10Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-22T21:55:30Z lane pilot: pilot could not run: no JSON answer
- 2026-11-22T22:09:46Z merged worktree-agent-a9b97c5d74905de00 in merge train
- 2026-11-22T22:11:00Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T22:11:05Z done
- 2026-11-22T22:11:05Z land: close commit pending
- 2026-11-22T22:20:21Z committed 44361973e (1 file)
- 2026-11-22T22:20:22Z land: close committed
- 2026-11-22T22:20:22Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a9b97c5d74905de00
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5912 [PERFORMANCE M, done, 2 steps] The land never spends its train time re-closing leftovers that fail on a known trunk red: those wait until trunk goes green, and th…
- T-5518 [FIX M, done, 3 steps] FIX: one red behind-verify whose automatic revert conflicted stopped every land for… — lesson: A gate that blocks all work must be able to …
- T-5506 [FIX M, done, 3 steps] Trunk is red in five places, which makes every lane's run noisy and starts bisects:… — lesson: A red trunk class that every builder notices…
- decision 2026-11-22: [costly] Parked T-5736 at a one-way, ambiguous step: Add the cpu_per_lane measure in measure.py from the run cache, close records, train ledger and …
## Close fields
CHANGELOG: A lane's own criterion commands and the tests it adds or changes count as red at the train gate, the close, the leftover sweep and the behind verify, and the live train's behind run always runs the modules a landed lane's criteria name, so a red there no longer reaches trunk under a base-red, baseline or inherited excuse (T-5982).
TITLE: A lane's own tests are never excused as known red, and the live behind run always runs its criterion modules (T-5982)
LESSON: An excuse for a red (base-red, inherited, baseline) may cover only tests the lane did not touch; where no gate runs, the later run must be told the lane's own modules, since no map link or cache class ties them to its diff.
NUMBERS: none: a behaviour fix, no metric
DOCS: none: no documented behaviour changed (code docstrings carry the rule)
WHY-NOT-CAUGHT: no test had a lane whose own criterion module was linked to nothing it changed, landed on the live train; the behind run's partial selection (T-5936) was only ever tested over map-linked modules
LENSES: cost: one `find_brief` and an own-modules parse per landed lane per behind run x ~100 agents, plus the named modules run whole; error: an unreadable brief or a failed diff names no module (behind run) or counts every test as the lane's (gate, close), failing closed; races: the brief is read at run time, a lane removed meanwhile adds nothing; test: `test_train.BehindKnownRed.test_a_landed_lanes_own_criterion_module_runs_though_nothing_links_it_to_the_change`; input: criterion command text is parsed to `test_*` module names only and mapped to `plugin/tests/<mod>.py`, and a path is added only if the file exists.
## Measurements
none: a behaviour fix, no metric
## Why not caught
no test had a lane whose own criterion module was linked to nothing it changed, landed on the live train; the behind run's partial selection (T-5936) was only ever tested over map-linked modules
## Lessons
- An excuse for a red (base-red, inherited, baseline) may cover only tests the lane did not touch; where no gate runs, the later run must be told the lane's own modules, since no map link or cache class ties them to its diff.
## Files touched
- plugin/lib/sampo/core.py
- plugin/lib/sampo/train.py
- plugin/tests/test_train.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/lanes.py
- plugin/tests/test_lane_train.py
- plugin/tests/test_train_flaky_narrow.py
- .fm-scratch/probe.py
