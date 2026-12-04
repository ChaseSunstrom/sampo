---
id: T-4459
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-12T09:14:16Z
updated: 2026-11-12T16:54:32Z
base: 132d868443976defd89a1fb6ed11db91e4235d75
base_tree: 19d3ff50d6e178beb041337437006d394b2702a8
predict_minutes: 26
predict_attempts: 1
plan0_at: 2026-11-12T09:14:38Z
plan0_scope: []
lane_stop: merged 2026-11-12T16:33:45Z
lane_stop_tip: 2c16465437a204f0b1a9eb65c0eaa401cc5b9cae
accepted_at: 1794499707.1
verified: strong
unproven: [docs]
lane_verified: df79399fb10269dbc75c7cf35fc60579aac15727
---
# FIX: sampo code's keep check counts the work's own new failing tests as the project's tests turned red: on migrate-inventory-v4 (pilot1d) step 1 was 'write failing tests', the suite's discovery ran the new file, the step could never be done and the whole run (130 turns) ended there, restored to the start: 0 of 16. A red keep check that is green without the files the work itself created is green, and says which files
## Raw request
> FIX: sampo code's keep check counts the work's own new failing tests as the project's tests turned red: on migrate-inventory-v4 (pilot1d) step 1 was 'write failing tests', the suite's discovery ran the new file, the step could never be done and the whole run (130 turns) ended there, restored to the start: 0 of 16. A red keep check that is green without the files the work itself created is green, and says which files
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a keep check red only because of a file the run created is taken as green with the file named; a red that stays without the file is still refused — verify with `python3 plugin/tests/run.py test_smith_survey -k own_new`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing tests in test_smith_survey
2. [x] keep_own: rerun in a scratch copy without the created files
## Resume here
## Docs impact
docs/map/ops-3.md
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_smith_survey -k own_new` → exit 0 · Ran 2 tests in 3.6s (2 jobs, 16 at a time; slowest: OwnNew.test_own_new_file_beside_a_broken_old_test_is_still_refused 3s, OwnNew.test_own_new_failing_test_file_does_not_hold_the_step_and_is_named 2s; [ran] [tree 6d030cfd5cb5] [world c30dcdb9a4] (2026-11-12T09:24:45Z)
- (step 2) `python3 plugin/tests/run.py test_smith_survey -k own_new` → exit 0 · Ran 2 tests in 3.7s (2 jobs, 16 at a time; slowest: OwnNew.test_own_new_file_beside_a_broken_old_test_is_still_refused 3s, OwnNew.test_own_new_failing_test_file_does_not_hold_the_step_and_is_named 3s; [ran] [tree 6d030cfd5cb5] [world c30dcdb9a4] (2026-11-12T09:24:49Z)
- (audit edge) `read keep_own for: no created file, many, a created source file other files import (its removal is red, so it is not excused), a huge tree, the stop and end runs, a resumed run (no record of created files: the red stands)` → each falls back to the red that stood before; only a red that a created file alone carries is excused, and the note names the file [tree 6d030cfd5cb5] (2026-11-12T09:24:50Z)
- (audit adversary) `a model could create a file that hides a real break (a conftest that breaks old tests is excused as its own file)` → residual: the excused red is always named on the note and in the events; the verify criteria still judge the work [tree 6d030cfd5cb5] (2026-11-12T09:24:50Z)
- (audit edge) `many created files with a new source file the edited code imports` → own_tries: leaves first in one run; 3 unit tests and the two end-to-end tests green [tree b17518629865] (2026-11-12T11:47:28Z)
- (audit intent) `read the keep exemption in smith.py; reran test_smith_survey, test_left_out and test_suite_hygiene in the lane (52 green)` → a keep check red only by files the run itself created is green and names them; the project's own red still holds the step [tree a097129dc513] (2026-11-12T14:58:10Z)
- (audit edge) `read OwnNew and OwnTries` → a created file nothing mentions is left out of the exemption; a red that stays red without the run's files stays red; the test class no longer reruns Keep's ten tests [tree a097129dc513] (2026-11-12T14:58:10Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_rules test_ambient test_board_export test_board_verbs test_bookkeeping test_breaker test_bus test_code test_crash_hygiene test_design_tokens test_docs test_docsdrift test_doctor test_doctrace test_ecosystem test_exam test_find test_followups test_foresight test_gatemap test_genesis test_goal test_hooks test_inbox_spec test_lane_land test_lanes test_left_out test_library test_mcp test_models test_moons_scale test_parallel test_proof test_racemetrics test_readme test_redefinitions test_rename_aliases test_rename_scan test_resilience test_robustness test_round_f test_run_cache test_scaffold test_scout test_selfcheck test_serve test_session_fixes test_showpieces test_site test_site_build test_site_hero test_site_shell test_small_cards test_smith_survey test_smith_think test_snapshots test_suite_hygiene test_sync test_ui_signals test_unattended && (cd mods/foreman-ui && ~/.local/bin/claude plugin test .) && python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → exit 0 · Ran 1 tests in 4.8s (1 jobs, 16 at a time; slowest: EnvClassified 0s; cpu 4.5 s); 23 more green in the cache / OK [ran] [tree a097129dc513] [world c30dcdb9a4] (2026-11-12T16:08:26Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_survey -k own_new` → exit 0 · Ran 2 tests in 8.3s (2 jobs, 16 at a time; slowest: OwnNew.test_own_new_file_beside_a_broken_old_test_is_still_refused 7s, OwnNew.test_own_new_failing_test_file_does_not_hold_the_step_and_is_named 6s; [ran] [tree b2d977f71856] [world c30dcdb9a4] (2026-11-12T16:34:46Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c2128e209)` → as recorded before the merge, after lane tip c2128e209 [tree b2d977f71856] (2026-11-12T16:34:46Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c2128e209)` → as recorded before the merge, after lane tip c2128e209 [tree b2d977f71856] (2026-11-12T16:34:46Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c2128e209)` → as recorded before the merge, after lane tip c2128e209 [tree b2d977f71856] (2026-11-12T16:34:46Z)
## Log
- 2026-11-12T09:14:16Z created
- 2026-11-12T09:14:35Z lane: ~/.claude/foreman.lanes/T-4459 on foreman/T-4459
- 2026-11-12T09:14:38Z focused
- 2026-11-12T09:14:38Z predicted from its closes: 26 min, 1 attempt(s)
- 2026-11-12T09:24:51Z check started on e05a3c730 (pid 1107193, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4459.log)
- 2026-11-12T09:24:51Z check waits its turn: another lane's check is running (one at a time in a project, T-4416)
- 2026-11-12T11:47:29Z check started on 2c1646543 (pid 3216714, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4459.log)
- 2026-11-12T11:47:29Z check waits its turn: another lane's check is running (one at a time in a project, T-4416)
- 2026-11-12T11:47:29Z cascade1 feat-scheduler: 6 own test files + src/calendar.js + a 7th test put created files over KEEP_OWN_FILES, exemption skipped, keep red on the run's own test/shift.test.js, stopped after 3 mends and restored (0/23; pilot1e 18/23). Fix: own_tries leaves out every created file nothing mentions first (one run, no cap).
- 2026-11-12T11:55:49Z check on e05a3c730 discarded: the lane tip moved; sampo lane accept T-4459 checks the new one
- 2026-11-12T13:37:37Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 464 affected test module(s), failing test_left_out.LeftOut, test_suite_hygiene.SuiteHygiene; blamed: bisection, 2 probe(s) of only test_left_out.LeftOut, test_suite_hygiene.SuiteHygiene
    + []
    - ['smith.py:1976: return f"; did you mean {\', \'.join(hits[:4])}?" if hits '
    -  'else ""']
    
    ----------------------------------------------------------------------
    Ran 3 tests in 0.244s
    
    FAILED (failures=1)
    
      failed class: test_suite_hygiene.SuiteHygiene.test_inherited_test_methods_run_only_where_the_docstring_says_reruns
      failed class: test_left_out.LeftOut
    
    Ran 7989 tests in 531.6s (4049 jobs, 16 at a time; slowest: Rendered 126s, KeptArm.test_kept_arm_two_runs_that_differ_in_a_stamp_are_not_paired_and_it_says_which 96s, Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 43s; cpu 5206.2 s; waited 807 s for a slot); 1112 more green in the cache
    
    FAILED (2 classes: test_suite_hygiene.SuiteHygiene.test_inherited_test_methods_run_only_where_the_docstring_says_reruns, test_left_out.LeftOut)
- 2026-11-12T14:17:51Z land: parked: its merge turns the gates red: python3 plugin/tests/run.py on 464 affected test module(s), failing test_left_out.LeftOut, test_suite_hygiene.SuiteHygiene; blamed: bisection, 2 probe(s) of only test_left_out.LeftOut, test_suite_hygiene.SuiteHygiene
    + []
    - ['smith.py:1976: return f"; did you …
- 2026-11-12T14:58:11Z check started on c2128e209 (pid 4140942, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4459.log)
- 2026-11-12T14:58:11Z check waits its turn: another lane's check is running (one at a time in a project, T-4416)
- 2026-11-12T15:05:28Z check on 2c1646543 discarded: the lane tip moved; sampo lane accept T-4459 checks the new one
- 2026-11-12T16:08:27Z check green on c2128e209
- 2026-11-12T16:33:45Z merged foreman/T-4459 in merge train
- 2026-11-12T16:35:09Z done
- 2026-11-12T16:35:17Z committed 464762eb3 (1 file)
- 2026-11-12T16:35:21Z lane removed: ~/.claude/foreman.lanes/T-4459
- 2026-11-12T16:54:32Z verified: the full suite is green on df79399fb, which contains df79399fb
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4425 [FEATURE M, done, 3 steps] FEATURE: sampo code grounds before it plans and keeps the project's own tests green: on… — lesson: A new model call placed before an ol…
- T-4426 [FIX M, done, 3 steps] FIX: sampo code leaves a project worse than it found it: an edit that makes a file… — lesson: A run's own edits can break the project silen…
- T-4267 [PERFORMANCE M, done, 4 steps] Tests cost part A (T-4266): two runs never run the same test class on the same inputs at once — lesson: A shortcut around a cache m…
- decision 2026-11-04: The gen-4 Mission brainstorms ran without their --deepen rounds: sampo ideas dropped them on its own because today's risk budget is spent (8 of 6: 6…
## Regression test
plugin/tests/test_smith_survey.py OwnNew: red before the change (the run ended 1 with the step held), green after
## Close fields
CHANGELOG: sampo code's keep check no longer takes the work's own new failing tests for the project's tests turned red: a red run is repeated without the files the run created, and when that is green the step goes on with the files named. A plan that writes its failing tests first used to end in its first step.
TITLE: sampo code's keep check leaves out the files the run created
LESSON: Two rules of one harness (write the failing test first; the project's tests stay green) met in the same command and nobody had run them together on a suite with discovery; a new invariant is tested against each standing instruction that can make it false by design.
NUMBERS: pilot1d: migrate-inventory-v4 spent 130 turns in step 1 and scored 0 of 16; after: to be re-measured
DOCS: docs/map/ops-3.md
## Numbers
cascade1 feat-scheduler-calendars 0 of 23 (stopped on its own test, work put back); with own_tries: conc-work-queue 10 of 10 under the cascade with the own test left out at every step
## Measurements
pilot1d: migrate-inventory-v4 spent 130 turns in step 1 and scored 0 of 16; after: to be re-measured
## Lessons
- Two rules of one harness (write the failing test first; the project's tests stay green) met in the same command and nobody had run them together on a suite with discovery; a new invariant is tested against each standing instruction that can make it false by design.
## Files touched
- docs/map/ops-3.md
