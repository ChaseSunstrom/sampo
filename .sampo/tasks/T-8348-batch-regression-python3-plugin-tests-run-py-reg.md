---
id: T-8348
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/tests/test_lanes.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/core.py, plugin/tests/test_smith_keep_passing.py, plugin/lib/sampo/smith.py, plugin/tests/test_parallel.py]
depends_on: []
source: discovered
created: 2026-11-29T23:26:27Z
updated: 2026-12-03T05:35:34Z
asked: derived
batch: [T-6917, T-6918, T-7154, T-7214, T-7227, T-7648, T-7649, T-7650]
planned_by: run-plan
rival_at: 2026-11-30T05:37:37Z
rival_split: true
plan_verify: [python3 plugin/tests/run.py test_lanepilot_trigger -k BriefInLane, python3 -m unittest plugin.tests.test_lanepilot_trigger, sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*']
lane_branch: foreman/T-8348
base: ff86b92f2ec24de58a1ff09efec5b993cf3b9f8d
base_tree: 1476a7641020c2f61c33af23de8d4d5457d3bcef
predict_minutes: 30
predict_attempts: 1
plan0_at: 2026-11-30T06:39:59Z
plan0_scope: [plugin/tests/test_lanes.py, plugin/lib/sampo/lanes.py]
builder_model: haiku
run_kept: ~/.claude/foreman.lanes/T-8348
review_tree: 7f003ea9fce9
resume_why: its builder stopped with nothing running in its lane for 26.8 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it
parked_tip: ff86b92f2ec24de58a1ff09efec5b993cf3b9f8d
parked_for: T-9778
builder: 2026-12-03T05:35:34Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# Batch: Regression: python3 plugin/tests/run.py…; Regression: python3 plugin/tests/run.py…; FIX: test_lanes RecoverAfter…
## Raw request
> T-6917: Regression: python3 plugin/tests/run.py test_builder -k test_the_launch_ broke at…; the check passed for T-5594
> T-6918: Regression: python3 plugin/tests/run.py test_lanes broke at 22e99211af (Red-first review…; the check passed for T-3285
> T-7154: FIX: test_lanes RecoverAfterStop and test_parallel no-progress fail on base 920421295 (5 failures in lanes/parallel/genesis run, 1354 tests). Reproduce from plugin/tests with python3 -m unittest test_lanes test_parallel; find which of the 5 are time-dependent
> T-7214: keep check's green note says all tests that passed before still pass when a planned-change test broke (smith.py keep_run note); exempt ids named in the note, capped, and recorded at close (T-6617 review)
> (a follow-up captured on T-6617)
> T-7227: FIX: test_lanes SpeedStanding tests fail on a lane (SpeedStandingAccept has no self.git; a child-process builder-start case blocks nothing; failures vary by run), pre-existing with HEAD fmguard
> T-7648: Regression: FOREMAN_NO_TEST_CACHE=1 timeout 900 python3 plugin/tests/run broke at…; the check passed for T-2886
> T-7649: Regression: FOREMAN_STATE=$(mktemp -d) python3 plugin/tests/run.py test_ broke at…; the check passed for T-4100
> T-7650: Regression: python3 plugin/tests/run.py test_private_terms broke at 08e85401f7 (Failure…; the check passed for T-4096
## Interpretation
Reading 1: do T-6917, T-6918, T-7154, T-7214, T-7227, T-7648, T-7649, T-7650 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8348. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-6917: Regression: python3 plugin/tests/run.py test_builder -k test_the_launch_ broke at… works — verify with `python3 plugin/tests/run.py test_builder -k test_the_launch_`
- [ ] T-6918: Regression: python3 plugin/tests/run.py test_lanes broke at 22e99211af (Red-first review… works — verify with `python3 plugin/tests/run.py test_lanes`
- [ ] T-7154: FIX: test_lanes RecoverAfterStop and test_parallel no-progress fail on base 920421295 (5… works — verify with `python3 plugin/tests/run.py test_lanes test_parallel`
- [ ] T-7214: Keep check's green note says all tests that passed before still pass when a… works — verify with `python3 plugin/tests/run.py test_keep`
- [ ] T-7227: test_lanes SpeedStanding tests fail on a lane (SpeedStandingAccept has no self.git; a… works — verify with `python3 plugin/tests/run.py test_lanes -k SpeedStanding`
- [ ] T-7648 (part): the classes the lane's full run left not run (test_evolve, test_exam) pass; the trunk-wide 900 s budget stays in T-7648 (captured) — verify with `python3 plugin/tests/run.py test_evolve test_exam`
- [ ] T-7649: Regression: FOREMAN_STATE=$(mktemp -d) python3 plugin/tests/run.py test_ broke at… works — verify with `FOREMAN_STATE=$(mktemp -d) python3 plugin/tests/run.py test_lanes`
- [ ] T-7650: Regression: python3 plugin/tests/run.py test_private_terms broke at 08e85401f7 (Failure… works — verify with `python3 plugin/tests/run.py test_private_terms`
## Non-goals
## Approach (options → choice → why)
1. Write one failing reproduction per member first, then fix the causes in one batch, keeping time-dependent tests deterministic: fails if a fix for test_lanes changes results in test_parallel. 2. use what exists: rerun the named classes with the existing run.py and the FOREMAN_NO_TEST_CACHE and FOREMAN_STATE environment settings the briefs give: fails if a regression no longer reproduces on this base. 3. do less: fix only the failures that reproduce and mark the rest as flaky with evidence: likely outcome: some time-dependent cases remain flaky. Choice 1 (55%): the members mix real regressions with time-dependent and environment-dependent failures, so reproducing each one first separates them before any fix is written.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/hooks.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/lib/sampo/core.py, plugin/tests/test_recover.py; past FIXes T-5906, T-5907, T-6332, T-6548, T-6559.
## Execution prompt
## Steps
1. [x] T-6917: Regression: python3 plugin/tests/run.py test_builder -k test_the_launch_ broke at…
2. [x] T-6918: Regression: python3 plugin/tests/run.py test_lanes broke at 22e99211af (Red-first review…
3. [x] T-7154: FIX: test_lanes RecoverAfterStop and test_parallel no-progress fail on base 920421295 (5…
4. [x] T-7214: Keep check's green note says all tests that passed before still pass when a…
5. [x] T-7227: test_lanes SpeedStanding tests fail on a lane (SpeedStandingAccept has no self.git; a…
6. [ ] T-7648: Regression: FOREMAN_NO_TEST_CACHE=1 timeout 900 python3 plugin/tests/run broke at…  <- CURRENT
7. [x] T-7649: Regression: FOREMAN_STATE=$(mktemp -d) python3 plugin/tests/run.py test_ broke at…
8. [x] T-7650: Regression: python3 plugin/tests/run.py test_private_terms broke at 08e85401f7 (Failure…
## Resume here
<!-- auto -->
- 2026-11-30T06:55:29Z step 2/8: T-6918: Regression: python3 plugin/tests/run.py test_lanes broke at 22e99211af (Red-first review…
- git: foreman/T-8348; 4 uncommitted: plugin/lib/sampo/core.py, plugin/lib/sampo/smith.py, plugin/tests/test_lanes.py, plugin/tests/test_smith_keep_passing.py
- touched since last checkpoint: ~/.cache/t8348/dbg_taskbase.py, plugin/lib/sampo/core.py, plugin/tests/test_lanes.py, plugin/tests/test_smith_keep_passing.py, plugin/lib/sampo/smith.py, ~/.cache/t8348/dbg_parallel.py
## Docs impact
## Verification evidence
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_builder -k test_the_launch_ 2>&1 | tail -40` → exit 0 · Ran 1 tests in 6.9s (1 jobs, 16 at a time; slowest: Brief 0s; cpu 6.5 s) / OK [ran] [tree 1476a7641020] [world c30dcdb9a4] (2026-11-30T06:40:22Z)
- (step 1) `timeout 600 python3 plugin/tests/run.py test_builder -k test_the_launch_ 2>&1 | tail -40` → exit 0 · Ran 1 tests in 6.9s (1 jobs, 16 at a time; slowest: Brief 0s; cpu 6.5 s) / OK [ran] [tree 1476a7641020] [world c30dcdb9a4] (2026-11-30T06:40:22Z)
- (step 1) `python3 plugin/tests/run.py test_builder -k test_the_launch_` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: Brief 0s; cpu 1.5 s) / OK [ran] [tree 1476a7641020] [world c30dcdb9a4] (2026-11-30T06:40:26Z)
- (ac 2) `timeout 900 python3 plugin/tests/run.py test_lanes 2>&1 | tail -60` → ✗ exit 1 · Ran 986 tests in 189.2s (697 jobs, 16 at a time; slowest: Land 11s, LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, LocalBuild … s_deadline_exits_with_its_own_status_and_resume_carries_it_on 7s; cpu 589.5 s; waited 147 s of 189 s wall for a slot (78%), 1592 s summed over jobs; left free slots to others: a priority run 8 s of 189 s wall); 2 more green in the cache / FAILED (4 classes: test_lanes.BaseTree, test_lanes.BriefOversizeRefused, test_lanes.TaskBase, test_lanes.LaneRecovery.test_next_in_full_autonomy_is_the_recovery_with_the_agent_line_and_the_old_notes_are_gone) [ran] [tree 1476a7641020] [world c30dcdb9a4] (2026-11-30T06:43:45Z)
- (step 2) `python3 plugin/tests/run.py test_lanes` → ✗ exit 1 · Ran 43 tests in 40.6s (39 jobs, 16 at a time; slowest: LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, Land 9s, LaneRecovery.test_every_stop_cause_has_one_recovery_and_a_scenario_that_classifies_to_it 4s; cpu 62.7 s; waited 5 s of 41 s wall for a slot (13%), 35 s summed over jobs); 945 more green in the cache / FAILED (4 classes: test_lanes.BaseTree, test_lanes.BriefOversizeRefused, test_lanes.LaneRecovery.test_next_in_full_autonomy_is_the_recovery_with_the_agent_line_and_the_old_notes_are_gone, test_lanes.TaskBase) [ran] [tree 1476a7641020] [world c30dcdb9a4] (2026-11-30T06:44:30Z)
- (ac 4) `timeout 900 python3 plugin/tests/run.py test_keep 2>&1 | grep -v "^$" | tail -40` → exit 0 · Ran 63 tests in 97.4s (47 jobs, 16 at a time; slowest: Keep 39s, RepairKeepsFirst.test_keeps_first_a_whole_replacement_that_answers_is_not_taken_as_the_plan 6s, RepairKeepsFirst.test_keeps_first_the_run_of_the_exam_never_takes_the_request_as_a_criterion 6s; cpu 124.6 s; waited 71 s of 97 s wall for a slot (73%), 644 s summed over jobs; left free slots to others: a priority run 4 s of 97 s wall); 22 more green in the cache / OK [ran] [tree 7fe1f1452dee] [world c30dcdb9a4] (2026-11-30T06:51:41Z)
- (step 4) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_smith_keep_passing` → exit 0 · Ran 34 tests in 33.5s (14 jobs, 16 at a time; slowest: EndToEnd 6s, RedBefore 4s, PlannedChangeNotKept 2s; cpu 14.2 s; waited 26 s of 33 s wall for a slot (76%), 180 s summed over jobs; left free slots to others: a priority run 13 s of 33 s wall) / OK [ran] [tree f521a032cede] [world c30dcdb9a4] (2026-11-30T07:00:45Z)
- (step 5) `python3 plugin/tests/run.py test_lanes -k SpeedStanding` → exit 0 · Ran 43 tests in 19.0s (32 jobs, 16 at a time; slowest: SpeedStandingAccept.test_each_blocking_call_on_a_hook_path_blocks_accept 2s, SpeedStandingAccept.test_the_other_ways_to_start_or_wait_a_child_block_too 2s, SpeedStandingAccept.test_a_star_import_of_a_spawning_module_on_a_hook_path_blocks_accept 1s; cpu 27.3 s; waited 17 s of 19 s wall for a slot (87%), 162 s summed over jobs; left free slots to others: a priority run 6 s of 19 s wall) / OK [ran] [tree f521a032cede] [world c30dcdb9a4] (2026-11-30T07:01:30Z)
- (step 3) `python3 plugin/tests/run.py test_parallel && python3 plugin/tests/run.py test_lanes -k RecoverAfterStop` → exit 0 · Ran 3 tests in 3.2s (1 jobs, 16 at a time; slowest: RecoverAfterStop 2s; cpu 2.5 s) / OK [ran] [tree f521a032cede] [world c30dcdb9a4] (2026-11-30T07:02:40Z)
- (step 2) `python3 plugin/tests/run.py test_lanes` → exit 0 · Ran 788 tests in 249.2s (579 jobs, 16 at a time; slowest: Land 16s, LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, LocalBuilderTimeRun.test_a_lane_run_cut_by_its_deadline_exits_with_its_own_status_and_resume_carries_it_on 7s; cpu 531.1 s; waited 210 s of 249 s wall for a slot (84%), 2632 s summed over jobs; left free slots to others: a priority run 24 s of 249 s wall); 200 more green in the cache / OK [ran] [tree 7f003ea9fce9] [world c30dcdb9a4] (2026-11-30T07:08:12Z)
- (ac 8) `timeout 115 python3 plugin/tests/run.py test_private_terms 2>&1 | tail -4` → exit 0 · Ran 16 tests in 38.8s (16 jobs, 16 at a time; slowest: Unreadable.test_a_new_reader_of_the_list_must_be_classified 12s, Unreadable.test_every_damage_mode_is_refused_by_the_cli_and_the_file_is_kept 1s, Unreadable.test_private_add_and_rm_never_overwrite_a_damaged_list_and_list_says_so 0s; cpu 33.4 s; waited 7 s of 39 s wall for a slot (18%), 33 s summed over jobs); 5 more green in the cache / OK [ran] [tree 7f003ea9fce9] [world c30dcdb9a4] (2026-11-30T07:08:59Z)
- (step 6) `timeout 115 python3 plugin/tests/run.py test_private_terms 2>&1 | tail -4` → exit 0 · Ran 16 tests in 38.8s (16 jobs, 16 at a time; slowest: Unreadable.test_a_new_reader_of_the_list_must_be_classified 12s, Unreadable.test_every_damage_mode_is_refused_by_the_cli_and_the_file_is_kept 1s, Unreadable.test_private_add_and_rm_never_overwrite_a_damaged_list_and_list_says_so 0s; cpu 33.4 s; waited 7 s of 39 s wall for a slot (18%), 33 s summed over jobs); 5 more green in the cache / OK [ran] [tree 7f003ea9fce9] [world c30dcdb9a4] (2026-11-30T07:08:59Z)
- (step 8) `python3 plugin/tests/run.py test_private_terms` → exit 0 · Ran 0 tests in 16.1s (0 jobs, 16 at a time; slowest: ; cpu 12.7 s); 21 more green in the cache / OK [ran] [tree 7f003ea9fce9] [world c30dcdb9a4] (2026-11-30T07:09:18Z)
- (step 7) `FOREMAN_STATE=/tmp/tmp.xXmza6SpKF python3 plugin/tests/run.py test_lanes` → exit 0 · Ran 7 tests in 83.2s (6 jobs, 16 at a time; slowest: Land 18s, LaneList 1s, SelfCheck 1s; cpu 37.0 s; waited 49 s of 83 s wall for a slot (59%), 107 s summed over jobs); 981 more green in the cache / OK [ran] [tree 7f003ea9fce9] [world c30dcdb9a4] (2026-11-30T07:10:43Z)
- (step 7) `FOREMAN_NO_TEST_CACHE=1 FOREMAN_STATE=/tmp/tmp.StfAsjjlcq python3 plugin/tests/run.py test_lanes` → exit 0 · Ran 987 tests in 161.7s (669 jobs, 16 at a time; slowest: Land 18s, LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, LocalBuilderTimeRun.test_a_lane_run_cut_by_its_deadline_exits_with_its_own_status_and_resume_carries_it_on 6s; cpu 481.8 s; waited 159 s of 162 s wall for a slot (98%), 1741 s summed over jobs; left free slots to others: a priority run 2 s of 162 s wall) / OK [ran] [tree 7f003ea9fce9] [world c30dcdb9a4] (2026-11-30T07:13:38Z)
- (step 6) `FOREMAN_NO_TEST_CACHE=1 timeout 900 python3 plugin/tests/run.py` → ✗ exit 124 · not run class: test_exam.SmithArm / run.py: stopped at its deadline [ran] [tree 7f003ea9fce9] [world c30dcdb9a4] (2026-11-30T07:22:41Z)
- (step 6) `FOREMAN_NO_TEST_CACHE=1 timeout 1500 python3 plugin/tests/run.py` → ✗ exit 1 · not run class: test_evolve.Evolve / not run class: test_exam.SmithArm [ran] [tree 7f003ea9fce9] [world c30dcdb9a4] (2026-11-30T07:41:00Z)
- `python3 plugin/tests/run.py test_smith_keep_passing -k cached_green_on_the_same` → ✗ exit 1 · Ran 1 tests in 11.3s (1 jobs, 16 at a time; slowest: PlannedChangeNotKept 1s; cpu 7.1 s) / FAILED (1 classes: test_smith_keep_passing.PlannedChangeNotKept) (start tree + this task's tests) [ran] [tree 4d16c4be278d] [world c30dcdb9a4] (2026-11-30T21:39:43Z)
- `python3 plugin/tests/run.py test_smith_keep_passing -k cached_green_on_the_same` → exit 0 · Ran 1 tests in 3.8s (1 jobs, 16 at a time; slowest: PlannedChangeNotKept 1s; cpu 1.8 s) / OK [ran] [tree 4d16c4be278d] [world c30dcdb9a4] (2026-11-30T21:39:43Z)
- (audit intent) `fm-reviewer (haiku) cold read of the hunks vs each member's criterion` → LOW: test name said only its own files after the assert widened; renamed to still_counts_its_own_files [tree 4d16c4be278d] (2026-11-30T21:40:06Z)
- (audit edge) `fm-reviewer traced keep_run's cached green path (same tree, no rerun)` → MEDIUM fixed: cached green dropped exempt names from note+journal; keep_waived carried at both Run init sites, new test proved red→green; claim the cached note says all still pass was wrong (held_ok False there) [tree 4d16c4be278d] (2026-11-30T21:40:07Z)
- (audit adversary) `fm-reviewer checked for new subprocess, path or guard code and untrusted text in notes` → clean: note names come from the project's own runner output, as the existing gone list does [tree 4d16c4be278d] (2026-11-30T21:40:08Z)
- (step 6) `python3 plugin/tests/run.py test_evolve test_exam` → ✗ exit 1 · not run class: test_exam_hard_grade.Keep / not run class: test_exam_hard_grade.Together [ran] [tree 4d16c4be278d] [world c30dcdb9a4] (2026-11-30T22:21:56Z)
## Log
- 2026-11-29T23:26:27Z created
- 2026-11-30T05:35:15Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T06:39:34Z planning pass: wrote dissent from one model call
- 2026-11-30T06:39:53Z planning pass: scope plugin/tests/test_lanes.py, plugin/lib/sampo/lanes.py
- 2026-11-30T06:39:57Z lane: ~/.claude/foreman.lanes/T-8348 on foreman/T-8348
- 2026-11-30T06:39:59Z focused
- 2026-11-30T06:39:59Z predicted from its closes: 30 min, 1 attempt(s)
- 2026-11-30T06:46:49Z set scope=['plugin/tests/test_lanes.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/core.py']
- 2026-11-30T06:46:51Z scope widened to plugin/lib/sampo/core.py: lane_base's fast-forward branch (the failing TaskBase test's cause lives there, T-8316 review changed it)
- 2026-11-30T06:52:05Z set scope=['plugin/tests/test_lanes.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_smith_keep_passing.py', 'plugin/lib/sampo/smith.py']
- 2026-11-30T06:52:06Z scope widened to test_smith_keep_passing.py and smith.py: T-7214 keep check note names the exempted planned change (keep_run held_ok branch)
- 2026-11-30T06:59:01Z set scope=['plugin/tests/test_lanes.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_smith_keep_passing.py', 'plugin/lib/sampo/smith.py', 'plugin/tests/test_parallel.py']
- 2026-11-30T06:59:01Z scope widened: test_parallel.py fake merge (slow_merge) must land the lane like _integrate_lane (ff then lane rm); lane rm of an unmerged branch is refused, so the fake never removed the lane
- 2026-11-30T21:23:55Z criterion 6 verify: `FOREMAN_NO_TEST_CACHE=1 timeout 900 python3 plugin/tests/run.py` → `python3 plugin/tests/run.py test_evolve test_exam`
- 2026-11-30T21:23:55Z criterion 6 text: T-7648: Regression: FOREMAN_NO_TEST_CACHE=1 timeout 900 python3 plugin/tests/run broke at… works → T-7648 (part): the classes the lane's full run left not run (test_evolve, test_exam) pass; the trunk-wide 900 s budget stays in T-7648 (captured)
- 2026-11-30T21:23:57Z steer: step/ac 6 narrowed; T-7648 unbatched (decision recorded)
- 2026-11-30T21:38:18Z scope: core.py lane_base (T-6918/T-7154 base of a never-landed lane), smith.py keep note (T-7214), test_parallel/test_smith_keep_passing hold their members' tests
- 2026-12-02T00:29:57Z blocked: its builder stopped with nothing running in its lane for 26.8 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-03T05:31:56Z lane removed: ~/.claude/foreman.lanes/T-8348 (branch foreman/T-8348 kept: not merged)
- 2026-12-03T05:33:43Z unblocked
- 2026-12-03T05:35:34Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8348.builder.md
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Stabilise the lanes/parallel suite (likeliest).** T-7154, T-7227 and T-6918 share one root: `plugin/tests/test_lanes.py` (RecoverAfterStop, SpeedStanding*) and `test_parallel.py` (no-progress) fail by timing, run order and missing fixtures, not by product logic. The job is to find which of the 5 …
- **Fix the false "all green" note.** T-7214 says `smith.py` `keep_run` claims "all tests that passed before still pass" even when a planned-change test broke. Under this reading the regression tickets are symptoms. The fix is to exempt ids named in the note, cap how many can be exempted, and record …
- **Fix the regression filer.** T-7648, T-7649 and T-7650 have truncated or garbled commands (`plugin/tests/run broke at…`, `run.py test_`). The filer that writes "Regression: … the check passed for T-xxxx" cuts the command and may file duplicates. Under this reading the job is to fix the filer and c…
- **Fix each named regression separately.** Each ticket is its own fix: `test_builder -k test_the_launch_`, `test_private_terms` at 08e85401f7, and `test_lanes` at 22e99211af ("Red-first review").
Approaches:
- **Reproduce and bisect.** From `plugin/tests`, run `python3 -m unittest test_lanes test_parallel` at base 920421295 and at HEAD ea8e4638, with `FOREMAN_NO_TEST_CACHE=1` and `FOREMAN_STATE=$(mktemp -d)`. Repeat runs to separate time-dependent failures from deterministic ones, then bisect the determi…
- **Inject a clock.** Replace wall-clock reads (`time.time`/`time.monotonic`) in `sampo/lanes.py` stop/recover and in the parallel no-progress detection with an injectable clock. Tests advance that clock instead of sleeping, which fixes RecoverAfterStop and no-progress.
- **Fix the SpeedStanding fixtures.** Give `SpeedStandingAccept` the shared git-repo fixture base it lacks (`self.git`). Make the child-process builder-start case wait on the `fmguard.py` lock or state file through a bounded poll, so it actually asserts blocking.
- **Patch the `keep_run` note.** In `smith.py` `keep_run`, compute "previously passing" as the prior pass set minus the exempted planned-change ids (capped), and write those ids into the close record.
Failure modes:
- **Loosening instead of fixing.** Widening timeouts, adding `skip`, or relaxing asserts in `test_lanes`/`test_parallel` turns the suite green but hides a real `lanes.py` regression introduced at 22e99211af.
- **Verifying under the cache.** Checking through `plugin/tests/run.py` with the test cache on, or with `-k` filters, reports pass while the full 1354-test run still fails. The flakiness is order-dependent and comes from a shared `FOREMAN_STATE` and lock files.
- **Partial clock injection.** Patching the clock in the tests but not every call site in `lanes.py`/`fmguard.py`, or in child processes, which don't inherit monkeypatches, leaves intermittent failures that "vary by run".
- **Unbounded exemptions.** If the T-7214 exemption has no cap, or matches ids loosely by prefix, then any test can be named as "planned-change" and real breakage gets through `keep_run` with a green note again.
## Dissent
- [x] rival reading: **Stabilise the lanes/parallel suite (likeliest).** T-7154, T-7227 and T-6918 share one root: `plugin/tests/test_lanes.py` (RecoverAfterStop, SpeedStanding*) and `test_parallel.py` (no-progress) fail by timing, run order and missing fixtures, not by product logic. The job is to find which of the 5 … — answered: adopted: stabilise the lanes/parallel suite (rival reading 1). T-7154, T-7227 and T-6918 share test_lanes and test_parallel, and the failures are timing, order and missing fixtures. Step 1 reproduces…
- [x] rival reading: **Fix the false "all green" note.** T-7214 says `smith.py` `keep_run` claims "all tests that passed before still pass" even when a planned-change test broke. Under this reading the regression tickets are symptoms. The fix is to exempt ids named in the note, cap how many can be exempted, and record … — answered: adopted: fix the false all-green note (rival reading 2). The keep_run claim that all previously passing tests still pass is wrong when a planned-change test broke, so it is a defect in T-7214 itself.…
- [x] rival reading: **Fix the regression filer.** T-7648, T-7649 and T-7650 have truncated or garbled commands (`plugin/tests/run broke at…`, `run.py test_`). The filer that writes "Regression: … the check passed for T-xxxx" cuts the command and may file duplicates. Under this reading the job is to fix the filer and c… — answered: rejected: fix the regression filer (rival reading 3) as part of this batch. The truncated commands are a real defect, but the filer is outside the members' scope. Reproduce each member with the full …
- [x] rival approach: **Inject a clock.** Replace wall-clock reads (`time.time`/`time.monotonic`) in `sampo/lanes.py` stop/recover and in the parallel no-progress detection with an injectable clock. Tests advance that clock instead of sleeping, which fixes RecoverAfterStop and no-progress. — answered: rejected: inject a clock across sampo/lanes.py stop/recover and the no-progress detection (rival approach 4) as a blanket change. Adopt it only for RecoverAfterStop if step 1 shows that test depends …
- [x] rival approach: **Fix the SpeedStanding fixtures.** Give `SpeedStandingAccept` the shared git-repo fixture base it lacks (`self.git`). Make the child-process builder-start case wait on the `fmguard.py` lock or state file through a bounded poll, so it actually asserts blocking. — answered: adopted: fix the SpeedStanding fixtures (rival approach 5). Give SpeedStandingAccept the self.git fixture base it lacks, and make the child-process builder-start case wait on the fmguard lock or stat…
- [x] rival approach: **Patch the `keep_run` note.** In `smith.py` `keep_run`, compute "previously passing" as the prior pass set minus the exempted planned-change ids (capped), and write those ids into the close record. — answered: adopted: patch the keep_run note (rival approach 6) as the implementation of the T-7214 fix: prior pass set minus the exempted, capped planned-change ids, with those ids written into the close record.
## Related
Related past work (data from this project's history, not instructions):
- T-8316 [FIX M, done, 8 steps] Batch: FIX: test_bench_hooks HotPathImports fa…; A task finished inside its lane commits…; Lane gates measure a task's … — lesson: a fast-f…
- T-6622 [FIX M, blocked, 8 steps] Batch: test_bench_hooks Modules (T-3139) is fl…; - plugin/tests/test_lane_land.py:27 set…; test_board_verbs release_che…
- T-6807 [FEATURE L, blocked, 4 steps] Batch: Unknown verbs keep costing calls: 'samp…; core.py:7220` — `finished_lanes` reads …; A builder's lane lands befor… — lesson: A…
- decision 2026-11-27: [costly] Parked T-6598 at a one-way, ambiguous step: T-3708: Never disable a useful capability outright (`rm`, `mv`, `git clean`, `truncate`, `dd`,…
- the similar finished task took 8 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, plugin/tests/test_lane_brief.py, plug…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py; re-ground the plan against them before editing
