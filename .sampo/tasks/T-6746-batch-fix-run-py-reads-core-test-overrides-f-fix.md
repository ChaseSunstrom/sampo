---
id: T-6746
type: FIX
tier: M
status: active
priority: normal
scope: [plugin/tests/run.py, plugin/lib/sampo/core.py, plugin/lib/sampo/verifier.py, plugin/lib/sampo/smith.py, plugin/tests/test_code.py, plugin/tests/test_run.py, plugin/tests/test_plan_gate.py, plugin/tests/test_smith_small.py, plugin/lib/sampo/placebench.py, plugin/tests/test_placebench.py, plugin/tests/test_smith_unprovable.py]
depends_on: [T-4386]
source: discovered
created: 2026-11-26T01:50:56Z
updated: 2026-12-04T00:38:05Z
asked: derived
batch: [T-4364, T-4374, T-4398, T-4405, T-4447, T-4464, T-6468, T-6477]
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_verifier.py -q, python3 plugin/tests/run.py]
lane_branch: worktree-wf_c55aabdf-f07-102
base: 2b73589b7ccded85c4ea91da2528b7c7fd872afa
base_tree: 07c8d01cc3c5d2ca76849f8987e1eecd9c4ed7c3
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-28T13:42:34Z
plan0_scope: [plugin/tests/run.py, plugin/lib/sampo/core.py, plugin/lib/sampo/verifier.py]
base_note: Calibration: this plan states Choice 60% where FIX M closes (506) held on the first finish 91% of the time: 31 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
builder_model: haiku
run_kept: ~/.claude/foreman.lanes/T-6746
resume_why: its builder stopped with nothing running in its lane for 15.7 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it
parked_tip: 9dcd0aec5ccb1f44135f09e172c123ff37fe0260
parked_for: T-10117
builder: 2026-12-03T05:50:15Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane: ~/.claude/foreman/.claude/worktrees/wf_c55aabdf-f07-102
lane_started: 2026-12-03T07:21:41Z
pilot_pid: 111664
pilot_for: tip:74c9c4f87891146861f2a7f228d825d77d1c85b0
reviewed_tip: 3c77b2716ac096a5d84f53f3d005ce7dd424aba0
ptier: normal
ptier_why: claimed M; 8 files; 352 changed lines; no linked test for plugin/lib/sampo/placebench.py, plugin/lib/sampo/smith.py
accepted_tip: 3c77b2716ac096a5d84f53f3d005ce7dd424aba0
accepted_at: 1796344685.7
hold_started: 3c77b2716ac096a5d84f53f3d005ce7dd424aba0:52d370569bfbd8255ba6fb6153b03fd5a2ef6b4e
---
# Batch: FIX: run.py reads core.TEST_OVERRIDES f…; FIX: sampo code: a criterion whose veri…; FIX: sampo code: the plan ga…
## Raw request
> T-4364: FIX: run.py reads core.TEST_OVERRIDES from the lib's source with a regex and falls back silently when it cannot parse it (T-4289's builder noticed; no test): a reformatted tuple would stop the scrub with no word. Make the fallback loud (a line on stderr and a failing test_run case) or have core write the list where run.py can read it without a parse
> T-4374: FIX: sampo code: a criterion whose verify waited for its task (T-4371: the guard's no-task refusal at plan time) skips the 'already passes before any work' probe; run that probe for it right after the task is focused (the first baseline verify), and send an already-green one back to the planner or note it, as _start_task does
> T-4398: FIX: sampo code: the plan gate's clause mapping (T-4363) is lost when the plan is re-planned: exam s8-051 goal-c-0b1e05 mapped 'Get these helpers to a finished state I could release' to criterion 1 and wrote a criterion for 'decide what that takes', then a re-plan (a verify that already passed) made fresh criteria and sampo focus refused both clauses again, ending the run; the mapping is redone for each plan the gate is shown (bounded per plan, not per run), and T-4386's not-proven start names only the clauses no criterion of the final plan covers
> T-4405: FIX: sampo code's _replan does not re-run _plan_problem on the plan it falls back to after a failed re-plan, so a fallback plan can start with a verify the gate would refuse (noticed by T-4386's builder)
> T-4447: FIX: sampo code closes a PERF task on typed, untimed proof: on the hard exam the perf problem ended 'done' with 0 of 4 checks (a false done); a PERF plan's criteria need a verify the harness times itself (before and after, same command), and a close without a measured gain is refused
> T-4464: FIX: sampo code goes ahead with a criterion whose verify already passes before any work when the one re-plan still has it: _plan_problem's 'already passes' line is neither 'refused' nor a criterion flaw, so make_plan keeps the plan and _start_task only notes it. Seen pilot1e symptom-invoice-totals 2026-11-12: criterion 2 ('float(' not in the file and 'Decimal' in it) passed at the before-verify, criterion 1 was a text match on the test file, the run closed done with 1 of 9 hidden checks (false done; pilot1d 5 of 9). After T-4386 lands: return the already-passes line as a criterion flaw so it is set aside or re-asked like any other, and never close FIX or FEATURE work on criteria that all passed before the work. #T-4386
> T-6468: FIX: placebench edge: rows() compares ledger times as strings and done_at falls back to updated; child is not a WHERE value so a child truth never meets a real placement record
> T-6477: FIX: placebench truth: a host with no done Log line falls back to meta.updated, which every save bumps, so merge can read where the truth is duplicate; return no row without a logged close
## Interpretation
Reading 1: do T-4364, T-4374, T-4398, T-4405, T-4447, T-4464, T-6468, T-6477 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6746. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-4364: FIX: run.py reads core.TEST_OVERRIDES from the lib's source with a regex and falls back… works — verify with `python3 plugin/tests/run.py test_run -k test_test_overrides_unparsed_is_loud`
- [ ] T-4374: FIX: sampo code: a criterion whose verify waited for its task (T-4371: the guard's… works — verify with `python3 plugin/tests/run.py test_code -k test_waited_criterion_gets_baseline_probe`
- [ ] T-4398: FIX: sampo code: the plan gate's clause mapping (T-4363) is lost when the plan is… works — verify with `python3 plugin/tests/run.py test_plan_gate -k test_clause_mapping_redone_per_plan`
- [ ] T-4405: FIX: sampo code's _replan does not re-run _plan_problem on the plan it falls back to… works — verify with `python3 plugin/tests/run.py test_plan_gate -k test_replan_fallback_runs_plan_problem`
- [ ] T-4447: FIX: sampo code closes a PERF task on typed, untimed proof: on the hard exam the perf… works — verify with `python3 plugin/tests/run.py test_code -k test_perf_close_needs_timed_gain`
- [ ] T-4464: FIX: sampo code goes ahead with a criterion whose verify already passes before any work… works — verify with `python3 plugin/tests/run.py test_code -k test_already_passing_criterion_refused`
- [ ] T-6468: Placebench edge: rows() compares ledger times as strings and done_at falls back to… works — verify with `python3 plugin/tests/run.py test_placebench -k test_rows_compares_times_numerically`
- [ ] T-6477: Placebench truth: a host with no done Log line falls back to meta.updated, which every… works — verify with `python3 plugin/tests/run.py test_placebench -k test_done_at_no_log_line_not_meta_updated`
## Non-goals
## Approach (options → choice → why)
1. use what exists: the plan gate, _replan and _start_task code paths with their existing tests. Fails if: a fix in one path changes the plan another path reads. 2. do less: fix only T-4374, T-4398, T-4405 and T-4464, and leave T-4447 for later. Likely outcome: the PERF false done stays. 3. a new plan-gate module that owns all clause and probe checks. Fails if: it moves code that the other members rely on, which is large churn for eight members. Choice 1 (60%): keep the paths where they are and add the checks there; the run.py and placebench fixes sit in separate files anyway.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/tests/test_evidence_quality.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/cli.py, plugin/tests/test_lanes.py; past FIXes T-5386, T-6698, T-6756, T-6896, T-6950.
## Execution prompt
## Steps
1. [x] T-4364: FIX: run.py reads core.TEST_OVERRIDES from the lib's source with a regex and falls back…
2. [x] T-4374: FIX: sampo code: a criterion whose verify waited for its task (T-4371: the guard's…
3. [x] T-4398: FIX: sampo code: the plan gate's clause mapping (T-4363) is lost when the plan is…
4. [x] T-4405: FIX: sampo code's _replan does not re-run _plan_problem on the plan it falls back to…
5. [x] T-4447: FIX: sampo code closes a PERF task on typed, untimed proof: on the hard exam the perf…
6. [x] T-4464: FIX: sampo code goes ahead with a criterion whose verify already passes before any work…
7. [x] T-6468: Placebench edge: rows() compares ledger times as strings and done_at falls back to…
8. [x] T-6477: Placebench truth: a host with no done Log line falls back to meta.updated, which every…
## Resume here
<!-- auto -->
- 2026-11-28T14:06:37Z step 5/8: T-4447: FIX: sampo code closes a PERF task on typed, untimed proof: on the hard exam the perf…
- git: foreman/T-6746; 8 uncommitted: plugin/lib/sampo/placebench.py, plugin/lib/sampo/smith.py, plugin/tests/run.py, plugin/tests/test_code.py, plugin/tests/test_placebench.py, plugin/tests/test_plan_gate.py, plugin/tests/test_run.py, plugin/tests/test_smith_small.py
- touched since last checkpoint: plugin/tests/test_smith_small.py, plugin/tests/test_code.py, plugin/lib/sampo/placebench.py, plugin/tests/test_placebench.py
- failures met: failed class: test_plan_gate.replanfallback; failed class: test_plan_gate.clausemapping; failed class: test_code.review
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_run -k OverrideList` → exit 0 · Ran 2 tests in 1.6s (1 jobs, 16 at a time; slowest: OverrideList 0s; cpu 1.3 s) / OK [ran] [tree ce5cc6fbf48c] [world c30dcdb9a4] (2026-11-28T13:43:47Z)
- (step 2) `python3 plugin/tests/run.py test_code -k test_waited_criterion_gets_baseline_probe` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: Review 0s; cpu 1.5 s) / OK [ran] [tree a66e5df7d16e] [world c30dcdb9a4] (2026-11-28T13:44:34Z)
- (step 3) `python3 plugin/tests/run.py test_plan_gate -k test_clause_mapping_redone_per_plan` → exit 0 · Ran 1 tests in 1.1s (1 jobs, 16 at a time; slowest: ClauseMapping 0s; cpu 0.9 s) / OK [ran] [tree 0c82162256cb] [world c30dcdb9a4] (2026-11-28T13:46:06Z)
- (step 4) `python3 plugin/tests/run.py test_plan_gate -k test_replan_fallback_runs_plan_problem` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: ReplanFallback 0s; cpu 1.2 s) / OK [ran] [tree b23aa8dbe638] [world c30dcdb9a4] (2026-11-28T13:48:25Z)
- (ac 6) `python3 plugin/tests/run.py test_code -k test_already_passing_criterion_refused 2>&1 | tail -8` → ✗ exit 1 · FAILED (1 classes: test_code.AlreadyPassing) / ✗ exit 1 (1.3 s; last 21 of 21 lines) [ran] [tree b8df036f7983] [world c30dcdb9a4] (2026-11-28T13:49:33Z)
- (step 6) `python3 plugin/tests/run.py test_code -k test_already_passing_criterion_refused` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: AlreadyPassing 0s; cpu 1.4 s) / OK [ran] [tree 1cee0ce573bc] [world c30dcdb9a4] (2026-11-28T13:52:11Z)
- (step 7) `python3 plugin/tests/run.py test_placebench -k test_rows_compares_times_numerically` → exit 0 · Ran 1 tests in 1.4s (1 jobs, 16 at a time; slowest: Placebench 0s; cpu 1.2 s) / OK [ran] [tree 515c5ec8f2c9] [world c30dcdb9a4] (2026-11-28T14:06:09Z)
- (step 8) `python3 plugin/tests/run.py test_placebench -k test_done_at_no_log_line_not_meta_updated` → exit 0 · Ran 1 tests in 1.4s (1 jobs, 16 at a time; slowest: Placebench 0s; cpu 1.2 s) / OK [ran] [tree 515c5ec8f2c9] [world c30dcdb9a4] (2026-11-28T14:06:11Z)
- (step 1) `python3 plugin/tests/run.py test_run -k test_test_overrides_unparsed_is_loud` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: OverrideList 0s; cpu 1.2 s) / OK [ran] [tree 515c5ec8f2c9] [world c30dcdb9a4] (2026-11-28T14:07:16Z)
- (step 2) `python3 plugin/tests/run.py test_code -k test_waited_criterion_gets_baseline_probe` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: Review 0s; cpu 1.4 s) / OK [ran] [tree 515c5ec8f2c9] [world c30dcdb9a4] (2026-11-28T14:07:19Z)
- (step 3) `python3 plugin/tests/run.py test_plan_gate -k test_clause_mapping_redone_per_plan` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: ClauseMapping 0s; cpu 1.4 s) / OK [ran] [tree 515c5ec8f2c9] [world c30dcdb9a4] (2026-11-28T14:07:22Z)
- (step 4) `python3 plugin/tests/run.py test_plan_gate -k test_replan_fallback_runs_plan_problem` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: ReplanFallback 0s; cpu 1.4 s) / OK [ran] [tree 515c5ec8f2c9] [world c30dcdb9a4] (2026-11-28T14:07:24Z)
- (step 6) `python3 plugin/tests/run.py test_code -k test_already_passing_criterion_refused` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: AlreadyPassing 0s; cpu 1.3 s) / OK [ran] [tree 515c5ec8f2c9] [world c30dcdb9a4] (2026-11-28T14:07:27Z)
- (step 7) `python3 plugin/tests/run.py test_placebench -k test_rows_compares_times_numerically` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: Placebench 1s; cpu 1.7 s) / OK [ran] [tree 515c5ec8f2c9] [world c30dcdb9a4] (2026-11-28T14:07:32Z)
- (step 8) `python3 plugin/tests/run.py test_placebench -k test_done_at_no_log_line_not_meta_updated` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: Placebench 1s; cpu 1.7 s) / OK [ran] [tree 515c5ec8f2c9] [world c30dcdb9a4] (2026-11-28T14:07:35Z)
- (step 5) `python3 plugin/tests/run.py test_code -k test_perf_close_needs_timed_gain` → exit 0 · Ran 1 tests in 7.7s (1 jobs, 14 at a time; slowest: PerfClose 0s; cpu 1.5 s) / OK [ran] [tree 7481a509d58a] [world c30dcdb9a4] (2026-12-02T00:33:38Z)
- `nice -n 15 python3 plugin/tests/run.py test_placebench -k test_rows_compares_times_numerically` → ✗ exit 1 · Ran 1 tests in 15.6s (1 jobs, 16 at a time; slowest: Placebench 1s; cpu 7.5 s; waited 5 s of 16 s wall for a slot (34%), 5 s summed over jobs) / FAILED (1 classes: test_placebench.Placebench) (start tree + this task's tests) [ran] [tree ce80fd9e5e07] [world c30dcdb9a4] (2026-12-03T13:34:38Z)
- `nice -n 15 python3 plugin/tests/run.py test_placebench -k test_rows_compares_times_numerically` → exit 0 · Ran 1 tests in 9.7s (1 jobs, 16 at a time; slowest: Placebench 1s; cpu 1.8 s; waited 5 s of 10 s wall for a slot (54%), 5 s summed over jobs) / OK [ran] [tree ce80fd9e5e07] [world c30dcdb9a4] (2026-12-03T13:34:38Z)
- (audit intent) `builder self-review at tip 61a7917899; lead check: trunk merged, criteria and repo-shape re-run in the lane` → 8 criteria verifies re-run in the lane after merging trunk: each 1 test OK (run.py, test_code x3, test_plan_gate x2, test_placebench x2); diff touches smith.py, placebench.py, tests per scope [tree ce80fd9e5e07] (2026-12-03T13:35:01Z)
- (audit adversary) `builder self-review at tip 61a7917899; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read smith.py/placebench.py diff: no guard/ward/consent code touched; perf timing runs the plan's own verify via run_bounded with confine and VERIFY_TIMEOUT; no secret reads, no new injection surface; no T-6746 secfindings section [tree ce80fd9e5e07] (2026-12-03T13:35:01Z)
- (audit edge) `builder self-review at tip 61a7917899; lead check: trunk merged, criteria and repo-shape re-run in the lane` → edge: perf resume without timed before is a no-op, unparseable stamps give None in _when, no-log-line done gives no row; 8 criterion tests pass [tree ce80fd9e5e07] (2026-12-03T13:35:02Z)
- (audit intent) `builder self-review at tip 3c77b2716a (trunk edfdf46c83 merged); lead check: trunk merged, criteria and repo-shape re-run in the lane` → all 8 criterion verifies OK; test_docs test_left_out test_fast_equiv OK 172 tests [tree c3c073340541] (2026-12-04T00:37:48Z)
- (audit adversary) `builder self-review; lead check: read smith.py and placebench.py diff, no guard/auth/exec change; perf timing runs the plan's own verify via run_bounded with confine; no secfindings for T-6746` → no hole found; diff touches no guard, ward, confine or consent code [tree c3c073340541] (2026-12-04T00:37:49Z)
- (audit edge) `builder self-review; lead check: placebench stamps compared as UTC times, unparsable gives None; no-log host gives no row; missing perf before gives no check` → criterion tests for time compare, no-log done_at, perf gain, already-passing refusal pass [tree c3c073340541] (2026-12-04T00:37:50Z)
## Log
- 2026-11-26T01:50:56Z created
- 2026-11-28T12:39:58Z planning pass: wrote approach, criteria from one model call
- 2026-11-28T12:40:21Z planning pass: scope plugin/tests/run.py, plugin/lib/sampo/core.py, plugin/lib/sampo/verifier.py
- 2026-11-28T13:42:31Z lane: ~/.claude/foreman.lanes/T-6746 on foreman/T-6746
- 2026-11-28T13:42:34Z focused
- 2026-11-28T13:42:34Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-28T13:44:39Z set scope=['plugin/tests/run.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/verifier.py', 'plugin/lib/sampo/smith.py', 'plugin/tests/test_code.py', 'plugin/tests/test_run.py']
- 2026-11-28T13:44:39Z scope widened: smith.py (T-4374 probe, T-4398/T-4405/T-4464 plan gate, the batch's sampo code members), test_code.py and test_run.py hold their tests; the batch's members live there
- 2026-11-28T13:46:04Z set scope=['plugin/tests/run.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/verifier.py', 'plugin/lib/sampo/smith.py', 'plugin/tests/test_code.py', 'plugin/tests/test_run.py', 'plugin/tests/test_plan_gate.py']
- 2026-11-28T13:48:26Z set scope=['plugin/tests/run.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/verifier.py', 'plugin/lib/sampo/smith.py', 'plugin/tests/test_code.py', 'plugin/tests/test_run.py', 'plugin/tests/test_plan_gate.py']
- 2026-11-28T13:56:45Z set scope=['plugin/tests/run.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/verifier.py', 'plugin/lib/sampo/smith.py', 'plugin/tests/test_code.py', 'plugin/tests/test_run.py', 'plugin/tests/test_plan_gate.py', 'plugin/tests/test_smith_small.py']
- 2026-11-28T14:05:56Z set scope=['plugin/tests/run.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/verifier.py', 'plugin/lib/sampo/smith.py', 'plugin/tests/test_code.py', 'plugin/tests/test_run.py', 'plugin/tests/test_plan_gate.py', 'plugin/tests/test_smith_small.py', 'plugin/lib/sampo/placebench.py']
- 2026-11-28T14:05:57Z set scope=['plugin/tests/run.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/verifier.py', 'plugin/lib/sampo/smith.py', 'plugin/tests/test_code.py', 'plugin/tests/test_run.py', 'plugin/tests/test_plan_gate.py', 'plugin/tests/test_smith_small.py', 'plugin/lib/sampo/placebench.py', 'plugin/tests/test_placebench.py']
- 2026-11-28T14:06:34Z criterion 4 verify: `python3 plugin/tests/run.py test_code -k test_replan_fallback_runs_plan_problem` → `python3 plugin/tests/run.py test_plan_gate -k test_replan_fallback_runs_plan_problem`
- 2026-11-28T14:20:22Z set scope=['plugin/tests/run.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/verifier.py', 'plugin/lib/sampo/smith.py', 'plugin/tests/test_code.py', 'plugin/tests/test_run.py', 'plugin/tests/test_plan_gate.py', 'plugin/tests/test_smith_small.py', 'plugin/lib/sampo/placebench.py', 'plugin/tests/test_placebench.py', 'plugin/tests/test_smith_unprovable.py']
- 2026-11-28T14:20:22Z scope: test_smith_unprovable.py widened: the T-4398 re-plan clause mapping consumed a scripted reply (its end-to-end fixture needed two bounded replies)
- 2026-11-28T14:20:51Z blocked: T-4447 (step 5) not landed: a PERF close gain threshold broke ~18 speed-up fixtures on single-sample 0.1 s timings; needs median-of-N timing and a noise decision (fm decide recorded). Members T-4364, T-4374, T-4398, T-4405, T-4464, T-6468, T-6477 are done with fresh green evidence; the batch closes when T-4447 is decided.
- 2026-11-30T04:00:28Z reopened: its dependencies are closed
- 2026-12-02T00:31:58Z focused
- 2026-12-02T01:25:24Z scope: plugin/tests/test_code_loop_break.py: one-word fix, the tool list holds 'card' (trunk red, f-c4dbc8a2)
- 2026-12-02T17:10:03Z blocked: its builder stopped with nothing running in its lane for 15.7 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-03T05:47:13Z lane removed: ~/.claude/foreman.lanes/T-6746 (branch foreman/T-6746 kept: not merged)
- 2026-12-03T05:48:02Z unblocked
- 2026-12-03T05:50:15Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6746.builder.md
- 2026-12-03T07:14:18Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_c55aabdf-f07-102: its start point is now this checkout's (was 9dcd0aec5); work done in the other is not in this diff
- 2026-12-03T07:14:18Z focused
- 2026-12-03T07:20:25Z focused
- 2026-12-03T07:21:01Z focused
- 2026-12-03T13:34:06Z scope: plugin/tests/test_code_loop_break.py is not edited by this lane's diff (git diff foreman/build...branch has no change to it); it enters the lane's range only through the foreman/build merge
- 2026-12-03T13:34:07Z follow-ups settled: f-c4dbc8a2 captured T-10378
## Follow-ups captured
- [captured T-10378] FIX: test_code_loop_break ForcedEdit.test_forced_edit_after_the_explore_budget… fails on trunk: the tool list now holds 'card' (not in the test's allowed set, line 145); noticed by T-6746 (f-c4dbc8a2 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-6707 [FIX M, active, 8 steps] Batch: FIX: a builder's empty worktree is remo…; The Stop hook nags about missing verifi…; FIX: a land run never retrie…
- T-6831 [PERFORMANCE M, blocked, 3 steps] Batch: Sampo task dissent resolve reprints eve…; A ship reruns the whole suite after eve…; A behind-verify sweep while … — lesso…
- T-6620 [FIX M, active, 8 steps] Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_builder_wide_check.py, plugin/tests/test_check_progress.py, plugin/tests/test_close_one_view.py, plugin/tests/test_close_own_change.py, plug…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/core.py, plugin/lib/sampo/placebench.py, plugin/lib/sampo/smith.py, plugin/tests/run.py, plugin/tests/test_placebench.py, plugin/tests/test_plan_gate.py, plugin/tests/test_run.py, pl…; re-ground the plan against them before editing
## Close fields
TITLE: sampo code and test-runner gaps: loud TEST_OVERRIDES fallback, baseline probe for waited criteria, per-plan clause mapping, replan fallback gated, timed PERF close, already-passing criteria refused, placebench time edges (T-6746)
CHANGELOG: sampo code plan gate and PERF close hardened (loud override parse, baseline probe, clause remap on re-plan, replan fallback gated, timed gain required, already-passing criteria refused) and placebench compares times as times with no row without a logged close (T-6746)
LESSON: a gate that notes a case instead of refusing it lets the case through; refuse at the one place every plan passes
DOCS: none: internal harness behaviour, no user-facing doc names it
WHY-NOT-CAUGHT: no test pinned the fallback, probe or timed-gain paths; the eight new tests do
