---
id: T-6864
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/outcomes.py, plugin/lib/sampo/recall.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/solving.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, plugin/tests/test_outcomes.py, plugin/tests/test_recall.py, plugin/tests/test_solving.py]
depends_on: []
source: user
created: 2026-11-26T02:10:11Z
updated: 2026-12-03T13:43:39Z
asked: derived
plan_verify: [python -m pytest plugin/tests/test_outcomes.py -q, python -m pytest plugin/tests/test_recall.py -q, python -m pytest plugin/tests/test_lanepilot.py -q]
lane_branch: worktree-wf_26d65610-899-84
base: 6cb83238f2204ea6dea7cc00345ed47f287f7c07
base_tree: 9381bab070d3d04095d05110147c9a544f58992e
lane_born: 2026-12-02T12:58:36Z
predict_minutes: 36
predict_attempts: 1
plan0_at: 2026-12-02T12:58:39Z
plan0_scope: [plugin/lib/sampo/outcomes.py, plugin/lib/sampo/recall.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/tests/test_outcomes.py, plugin/tests/test_recall.py]
builder_model: haiku
ptier: normal
ptier_why: claimed M; 7 files; 535 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, 2 left out
verified: strong
unproven: [docs]
review_tree: 615e56d50d57
deferred_to: T-10047
deferred_tree: 0adf397d9fac
pilot_tip: 73fa8b6a9a01298787585bd604d2fec99fa93900
pilot_inputs: db82c2914e5af05d1d2beca4886bc70cf8e1f3430655864396dbd3b599fbae90
pilot_code: 0c63fbcdabda
pilot_ok: [maintainer:73fa8b6a9a01298787585bd604d2fec99fa93900]
pilot_relayed: 2026-12-02T13:49:16Z
pilot_reason: reviewed at 73fa8b6a9a01, changes needed: waiting for the builder's next commit
dead_ask_said: 161a9cfb875deb11c4c8d0aad8b05072a58fd176
pilot_escalated: after one builder relaunch, still red: intent, adversary, edge, operator (1 fix round): 1 fix round spent
pilot_for: tip:73fa8b6a9a01298787585bd604d2fec99fa93900
pilot_done_at: 2026-12-03T03:44:43Z
pilot_exc_tip: 73fa8b6a9a01298787585bd604d2fec99fa93900
pilot_exc_tries: 3
pilot_exc_code: 689ba8f5e534
pilot_exc_at: 2026-12-03T03:44:43Z
run_kept: ~/.claude/foreman.lanes/T-6864
recoveries: [run_unfinished@2026-12-02T16:25:31Z, run_unfinished@2026-12-02T17:14:53Z]
changes_asked: a029db0f96e046d0f
changes_asked_at: 2026-12-02T16:41:53Z
changes_asked_tree: 0adf397d9fac
resume_model: sonnet
pilot_done_for: tip:73fa8b6a9a01298787585bd604d2fec99fa93900
pilot_done_tip: 73fa8b6a9a01298787585bd604d2fec99fa93900
pilot_outcome: exception
base_note: Calibration: this plan states Choice 75% where FEATURE M closes (969) held on the first finish 96% of the time: 21 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
---
# Problem solving measured and made faster: lane outcomes as the eval, diagnosis before edits, recall of past fixes
## Raw request
> Problem solving measured and made faster: lane outcomes as the eval, diagnosis before edits, recall of past fixes
## Interpretation
Reading 1: measure problem solving per lane from records (attempts, rounds, turns, tokens, time) and cut rounds with probe-first after a second failure and past-fix recall in briefs, evaluated from records only. Reading 2: rerun past hard lanes to compare; ruled out by the user (no Claude usage on repeats).
## Assumptions (confidence)
## Acceptance criteria
- [x] a per-lane solving record (attempts to green, review rounds, turns, tokens, wall time, failure class) is written at close, and sampo solving shows medians by class and week — verify with `python3 plugin/tests/run.py test_solving -k Record`
- [x] a step's second failed run makes the builder write ranked hypotheses with one probe each (sampo task hypo) before any further edit; a third edit with no probe recorded is refused — verify with `python3 plugin/tests/run.py test_solving -k ProbeFirst`
- [x] before a builder starts, the brief carries the closest past fix by failure class and files (recall over closed lanes' diagnoses, no model), and a recalled fix that worked is counted — verify with `python3 plugin/tests/run.py test_solving -k Recall`
- [x] no reruns: the eval reads records only. Offline, no model: for the past lanes that took 3+ rounds, would recall have put the fix that finally worked into the first brief (hit rate); live: solving records from lanes Sampo runs anyway, two weeks before vs after, must show lower median rounds, tokens and wall time, or the change is reverted — verify with `python3 plugin/tests/run.py test_solving -k Replay`
## Non-goals
## Approach (options → choice → why)
1) A solving record at close, a probe-first gate in the guard after a second failed run, a no-model recall over closed lanes' diagnoses in lane brief, and an offline hit-rate eval. Likely outcome: fewer rounds on hard lanes. 2) A model-based recall. Fails if: cost per brief. 3) Use what exists: build on sampo task hypo, sampo recall and close records. Likely outcome: mostly wiring. 4) Do less: only the record and the report. Fails if: nothing changes behaviour. Choice 3 (75%): wire records, hypo gate and recall from existing pieces; the eval reads records only.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/tests/test_lanepilot.py, plugin/lib/sampo/train.py, plugin/lib/sampo/cli.py, plugin/tests/test_lanepilot_fix.py; past FIXes T-5906, T-5907, T-6188, T-6239, T-6332.
## Execution prompt
## Steps
1. [x] solving record at close
2. [x] probe-first gate
3. [x] past-fix recall in briefs
4. [x] replay eval on 20 hard lanes
## Resume here
<!-- auto -->
- 2026-12-03T06:44:21Z steps 4/4 done
- git: worktree-wf_26d65610-899-84; 8 uncommitted: MASTER.md, docs/map/files-lib-3.md, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/recall.py, plugin/lib/sampo/solving.py, plugin/tests/test_solving.py, plugin/lib/fmsolving.py
- touched since last checkpoint: ANDON.md, plugin/lib/sampo/solving.py, plugin/lib/sampo/recall.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/hooks.py
## Docs impact
MASTER.md: fmsolving entry added to the lane's system map
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_solving -k Record` → ✗ exit 1 · run.py: no test matches test_solving with -k Record [ran] [world c30dcdb9a4] (2026-11-26T02:49:14Z)
- (ac 2) `python3 plugin/tests/run.py test_solving -k ProbeFirst` → ✗ exit 1 · run.py: no test matches test_solving with -k ProbeFirst [ran] [world c30dcdb9a4] (2026-11-26T02:49:14Z)
- (ac 3) `python3 plugin/tests/run.py test_solving -k Recall` → ✗ exit 1 · run.py: no test matches test_solving with -k Recall [ran] [world c30dcdb9a4] (2026-11-26T02:49:14Z)
- (ac 4) `python3 plugin/tests/run.py test_solving -k Replay` → ✗ exit 1 · run.py: no test matches test_solving with -k Replay [ran] [world c30dcdb9a4] (2026-11-26T02:49:14Z)
- (ac 1) `python3 plugin/tests/run.py test_solving -k Record` → ✗ exit 1 · run.py: no test matches test_solving with -k Record [ran] [world c30dcdb9a4] (2026-11-26T02:54:53Z)
- (ac 2) `python3 plugin/tests/run.py test_solving -k ProbeFirst` → ✗ exit 1 · run.py: no test matches test_solving with -k ProbeFirst [ran] [world c30dcdb9a4] (2026-11-26T02:54:53Z)
- (ac 3) `python3 plugin/tests/run.py test_solving -k Recall` → ✗ exit 1 · run.py: no test matches test_solving with -k Recall [ran] [world c30dcdb9a4] (2026-11-26T02:54:53Z)
- (ac 4) `python3 plugin/tests/run.py test_solving -k Replay` → ✗ exit 1 · run.py: no test matches test_solving with -k Replay [ran] [world c30dcdb9a4] (2026-11-26T02:54:53Z)
- (step 1) `python3 plugin/tests/run.py test_solving -k Record` → exit 0 · Ran 4 tests in 6.1s (1 jobs, 14 at a time; slowest: Record 4s; cpu 3.8 s) / OK [ran] [tree 892939a011e7] [world c30dcdb9a4] (2026-12-02T13:04:19Z)
- (step 2) `python3 plugin/tests/run.py test_solving -k ProbeFirst` → exit 0 · Ran 6 tests in 4.6s (1 jobs, 14 at a time; slowest: ProbeFirst 2s; cpu 2.7 s) / OK [ran] [tree 3e00f3a72eef] [world c30dcdb9a4] (2026-12-02T13:05:54Z)
- (step 3) `python3 plugin/tests/run.py test_solving -k Recall` → exit 0 · Ran 5 tests in 9.9s (1 jobs, 14 at a time; slowest: Recall 8s; cpu 6.5 s) / OK [ran] [tree 33a1a0e9ba17] [world c30dcdb9a4] (2026-12-02T13:08:52Z)
- (step 4) `python3 plugin/tests/run.py test_solving -k Replay` → exit 0 · Ran 4 tests in 6.4s (4 jobs, 14 at a time; slowest: Replay.test_fewer_than_three_rounds_are_not_cases 2s, Replay.test_no_earlier_fix_means_no_hit_and_the_later_fix_does_not_count 2s, Replay.test_a_close_with_three_rounds_counts_and_an_earlier_shared_file_fix_hits 2s; cpu 6.4 s) / OK [ran] [tree b73c0fb318cc] [world c30dcdb9a4] (2026-12-02T13:16:32Z)
- (ac 1) `python3 plugin/tests/run.py test_solving -k Record` → exit 0 · Ran 4 tests in 7.0s (1 jobs, 14 at a time; slowest: Record 5s; cpu 3.8 s) / OK [ran] [tree f6c9a180cafd] [world c30dcdb9a4] (2026-12-02T13:28:33Z)
- (ac 2) `python3 plugin/tests/run.py test_solving -k ProbeFirst` → exit 0 · Ran 6 tests in 4.4s (1 jobs, 14 at a time; slowest: ProbeFirst 3s; cpu 2.7 s) / OK [ran] [tree f6c9a180cafd] [world c30dcdb9a4] (2026-12-02T13:28:33Z)
- (ac 3) `python3 plugin/tests/run.py test_solving -k Recall` → exit 0 · Ran 6 tests in 12.1s (6 jobs, 14 at a time; slowest: Recall.test_a_lesson_alone_counts_and_at_most_two_come_back 4s, Recall.test_the_close_row_keeps_the_recalled_ids_and_a_first_pass_proxy 3s, Recall.test_the_builder_brief_carries_the_recalled_fixes_before_the_standing_rules 2s; cpu 8.3 s; waited 8 s of 12 s wall for a slot (68%), 28 s summed over jobs; left free slots to others: a priority run 1 s of 12 s wall) / OK [ran] [tree f6c9a180cafd] [world c30dcdb9a4] (2026-12-02T13:28:33Z)
- (ac 4) `python3 plugin/tests/run.py test_solving -k Replay` → exit 0 · Ran 4 tests in 9.2s (4 jobs, 14 at a time; slowest: Replay.test_the_report_says_it_is_a_records_only_replay 2s, Replay.test_a_close_with_three_rounds_counts_and_an_earlier_shared_file_fix_hits 2s, Replay.test_fewer_than_three_rounds_are_not_cases 2s; cpu 6.4 s) / OK [ran] [tree f6c9a180cafd] [world c30dcdb9a4] (2026-12-02T13:28:33Z)
- (audit intent) `self-review (intent, adversary): solving row written at each close; probe-first gate at the Write/Edit/MultiEdit call site (hook test); recall = exact-path or 2+ diagnosis words over a 500-brief pool, Recalled fixes section in builder briefs; replay reads records only. Tests: test_solving 21 OK; test_recall 35; test_outcomes 82; test_lanepilot 305 passed; test_hooks 726 passed + 1 pre-existing red (test_a_bare_stdin_reader_is_refused_before_it_hangs, red on HEAD too); test_builder 57 passed + 2 pre-existing reds (test_a_builder_writes_only_in_its_worktree, test_lane_rm_ignores_tool_caches, red on HEAD too). Not measured: the live two-week before/after.` → solving row, probe gate and recall all shipped as the brief asked; the live before/after is not measurable yet and is stated as such [tree f6c9a180cafd] (2026-12-02T13:28:33Z)
- (audit adversary) `self-review (intent, adversary): solving row written at each close; probe-first gate at the Write/Edit/MultiEdit call site (hook test); recall = exact-path or 2+ diagnosis words over a 500-brief pool, Recalled fixes section in builder briefs; replay reads records only. Tests: test_solving 21 OK; test_recall 35; test_outcomes 82; test_lanepilot 305 passed; test_hooks 726 passed + 1 pre-existing red (test_a_bare_stdin_reader_is_refused_before_it_hangs, red on HEAD too); test_builder 57 passed + 2 pre-existing reds (test_a_builder_writes_only_in_its_worktree, test_lane_rm_ignores_tool_caches, red on HEAD too). Not measured: the live two-week before/after.` → recall adds one ledger event per builder brief and a 500-brief scan (~0.08 s); a fault in recall is caught and recorded, never blocks the brief; the probe gate fails open on error [tree f6c9a180cafd] (2026-12-02T13:28:33Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 16e936af3edd] (2026-12-02T13:40:41Z)
- (audit intent) `fm audit run (findings deferred to T-10047)` → ok [tree 0adf397d9fac] (2026-12-02T13:48:57Z)
- (audit adversary) `fm audit run (findings deferred to T-10047)` → ok [tree 0adf397d9fac] (2026-12-02T13:48:58Z)
- (audit edge) `fm audit run (findings deferred to T-10047)` → ok [tree 0adf397d9fac] (2026-12-02T13:48:58Z)
- (audit operator) `fm audit run (findings deferred to T-10047)` → ok [tree 0adf397d9fac] (2026-12-02T13:48:59Z)
- (audit maintainer) `fm audit run (findings deferred to T-10047)` → ok [tree 0adf397d9fac] (2026-12-02T13:48:59Z)
- (audit intent) `fm audit run (findings deferred to T-10047)` → ok [tree 0adf397d9fac] (2026-12-02T13:51:12Z)
- (audit adversary) `fm audit run (findings deferred to T-10047)` → ok [tree 0adf397d9fac] (2026-12-02T13:51:12Z)
- (audit edge) `fm audit run (findings deferred to T-10047)` → ok [tree 0adf397d9fac] (2026-12-02T13:51:12Z)
- (audit operator) `fm audit run (findings deferred to T-10047)` → ok [tree 0adf397d9fac] (2026-12-02T13:51:13Z)
- (audit maintainer) `fm audit run (findings deferred to T-10047)` → ok [tree 0adf397d9fac] (2026-12-02T13:51:13Z)
- (ac 1) `python3 plugin/tests/run.py test_solving -k Record` → exit 0 · Ran 4 tests in 11.8s (1 jobs, 14 at a time; slowest: Record 4s; cpu 9.2 s) / OK [ran] [tree 0adf397d9fac6f9a8f60db97e8dd8324d0a6ddf7] [world c30dcdb9a4] (2026-12-02T14:11:06Z)
- (ac 2) `python3 plugin/tests/run.py test_solving -k ProbeFirst` → exit 0 · Ran 8 tests in 4.1s (1 jobs, 14 at a time; slowest: ProbeFirst 3s; cpu 3.0 s) / OK [ran] [tree 0adf397d9fac6f9a8f60db97e8dd8324d0a6ddf7] [world c30dcdb9a4] (2026-12-02T14:11:06Z)
- (ac 3) `python3 plugin/tests/run.py test_solving -k Recall` → exit 0 · Ran 8 tests in 7.6s (8 jobs, 14 at a time; slowest: Recall.test_a_lesson_alone_counts_and_at_most_two_come_back 2s, Recall.test_the_scan_takes_the_newest_finished_briefs_whatever_the_order 2s, Recall.test_the_close_row_keeps_the_recalled_ids_and_a_first_pass_proxy 2s; cpu 9.9 s) / OK [ran] [tree 0adf397d9fac6f9a8f60db97e8dd8324d0a6ddf7] [world c30dcdb9a4] (2026-12-02T14:11:06Z)
- (ac 4) `python3 plugin/tests/run.py test_solving -k Replay` → exit 0 · Ran 4 tests in 6.5s (4 jobs, 14 at a time; slowest: Replay.test_the_report_says_it_is_a_records_only_replay 2s, Replay.test_fewer_than_three_rounds_are_not_cases 2s, Replay.test_a_close_with_three_rounds_counts_and_an_earlier_shared_file_fix_hits 2s; cpu 6.4 s) / OK [ran] [tree 0adf397d9fac6f9a8f60db97e8dd8324d0a6ddf7] [world c30dcdb9a4] (2026-12-02T14:11:06Z)
- (audit intent) `fm audit run (findings deferred to T-10047)` → ok [tree 0adf397d9fac] (2026-12-02T14:12:32Z)
- (audit adversary) `fm audit run (findings deferred to T-10047)` → ok [tree 0adf397d9fac] (2026-12-02T14:12:33Z)
- (audit edge) `fm audit run (findings deferred to T-10047)` → ok [tree 0adf397d9fac] (2026-12-02T14:12:33Z)
- (audit operator) `fm audit run (findings deferred to T-10047)` → ok [tree 0adf397d9fac] (2026-12-02T14:12:33Z)
- (audit maintainer) `fm audit run (findings deferred to T-10047)` → ok [tree 0adf397d9fac] (2026-12-02T14:12:34Z)
- (audit intent) `fm audit run (findings deferred to T-10047)` → ok [tree 0adf397d9fac] (2026-12-02T15:11:33Z)
- (audit adversary) `fm audit run (findings deferred to T-10047)` → ok [tree 0adf397d9fac] (2026-12-02T15:11:37Z)
- (audit edge) `fm audit run (findings deferred to T-10047)` → ok [tree 0adf397d9fac] (2026-12-02T15:11:42Z)
- (audit operator) `fm audit run (findings deferred to T-10047)` → ok [tree 0adf397d9fac] (2026-12-02T15:11:46Z)
- (audit maintainer) `fm audit run (findings deferred to T-10047)` → ok [tree 0adf397d9fac] (2026-12-02T15:11:49Z)
- (step 1) `python3 plugin/tests/run.py test_solving -k Record` → exit 0 · Ran 6 tests in 9.2s (6 jobs, 14 at a time; slowest: Record.test_the_report_gives_medians_by_class_and_week 3s, Record.test_a_close_writes_the_counts_its_records_hold 2s, Record.test_a_close_whose_sessions_report_no_tokens_keeps_none_not_zero 1s; cpu 5.5 s) / OK [ran] [tree 615e56d50d57] [world c30dcdb9a4] (2026-12-02T16:47:51Z)
- (step 2) `python3 plugin/tests/run.py test_solving -k ProbeFirst` → exit 0 · Ran 10 tests in 5.9s (1 jobs, 14 at a time; slowest: ProbeFirst 4s; cpu 3.6 s) / OK [ran] [tree 615e56d50d57] [world c30dcdb9a4] (2026-12-02T16:48:00Z)
- (step 3) `python3 plugin/tests/run.py test_solving -k Recall` → exit 0 · Ran 9 tests in 17.6s (9 jobs, 14 at a time; slowest: Recall.test_a_lesson_alone_counts_and_at_most_two_come_back 4s, Recall.test_the_scan_takes_the_newest_finished_briefs_whatever_the_order 3s, Recall.test_the_close_row_keeps_the_recalled_ids_and_a_first_pass_proxy 3s; cpu 11.5 s; waited 14 s of 18 s wall for a slot (78%), 67 s summed over jobs; left free slots to others: a priority run 1 s of 18 s wall) / OK [ran] [tree 615e56d50d57] [world c30dcdb9a4] (2026-12-02T16:48:19Z)
- (step 4) `python3 plugin/tests/run.py test_solving -k Replay` → exit 0 · Ran 4 tests in 10.4s (4 jobs, 14 at a time; slowest: Replay.test_no_earlier_fix_means_no_hit_and_the_later_fix_does_not_count 3s, Replay.test_the_report_says_it_is_a_records_only_replay 3s, Replay.test_a_close_with_three_rounds_counts_and_an_earlier_shared_file_fix_hits 3s; cpu 6.6 s; waited 5 s of 10 s wall for a slot (53%), 9 s summed over jobs) / OK [ran] [tree 615e56d50d57] [world c30dcdb9a4] (2026-12-02T16:48:31Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 615e56d50d57] (2026-12-02T19:45:35Z)
- (ac 2) `cd ~/.claude/foreman/.claude/worktrees/wf_26d65610-899-84 && nice -n 15 python3 plugin/tests/run.py test_solving -k ProbeFirst 2>&1 | grep -v '^$' | head -60` → ✗ exit 1 · Ran 14 tests in 20.4s (14 jobs, 16 at a time; slowest: ProbeFirst.test_a_shell_write_after_two_failures_is_refused_as_an_edit_is 1s, ProbeFirst.test_a … _mark_clears_the_gate_too 1s, ProbeFirst.test_a_routine_check_without_a_failure_does_not_restart_the_window 1s; cpu 6.5 s; waited 18 s of 20 s wall for a slot (88%), 117 s summed over jobs; left free slots to others: a priority run 2 s of 20 s wall) / FAILED (2 classes: test_solving.ProbeFirst.test_a_read_that_only_discards_or_merges_its_output_is_not_a_write, test_solving.ProbeFirst.test_the_gate_is_repaired_by_either_spelling_of_the_program) [ran] [tree 590da4785060] [world c30dcdb9a4] (2026-12-03T13:42:57Z)
## Log
- 2026-11-26T02:10:11Z created
- 2026-11-26T02:10:16Z overlaps open reasoning tasks T-3263, T-4313, T-3005, T-3008 (local-model reasoning layers, never measured): this task supplies the eval they lacked; they are re-ranked against its replay numbers, not built blind
- 2026-11-26T02:14:25Z criterion 4 text: replay eval: 20 past lanes that took 3+ rounds are rerun headless with the new brief; median rounds, tokens and wall time must fall versus their recorded values, or the change is not merged → no reruns: the eval reads records only. Offline, no model: for the past lanes that took 3+ rounds, would recall have put the fix that finally worked into the first brief (hit rate); live: solving records from lanes Sampo runs anyway, two weeks before vs after, must show lower median rounds, tokens and wall time, or the change is reverted
- 2026-11-26T02:14:26Z steer 2026-11-25: no usage spent on repeat eval runs; evals read records and cached local-model replays only
- 2026-11-27T13:20:21Z planning pass: scope plugin/lib/sampo/outcomes.py, plugin/lib/sampo/recall.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/tests/test_outcomes.py, plugin/tests/test_recall.py
- 2026-12-02T12:58:36Z lane: ~/.claude/foreman.lanes/T-6864 on foreman/T-6864
- 2026-12-02T12:58:39Z focused
- 2026-12-02T12:58:39Z predicted from its closes: 36 min, 1 attempt(s)
- 2026-12-02T13:03:29Z set scope=['plugin/lib/sampo/outcomes.py', 'plugin/lib/sampo/recall.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/solving.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_outcomes.py', 'plugin/tests/test_recall.py', 'plugin/tests/test_solving.py']
- 2026-12-02T13:03:32Z scope widened: solving.py (new), cli.py close hook (step 1 solving record: no logic change to close)
- 2026-12-02T13:04:20Z step 1 solving record: lib/sampo/solving.py + close hook in cli.py + sampo solving verb + test_solving Record
- 2026-12-02T13:07:23Z scope widened to hooks.py: the probe-first gate (step 2) sits in its _pre_tool_use
- 2026-12-02T13:07:24Z set scope=['plugin/lib/sampo/outcomes.py', 'plugin/lib/sampo/recall.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/solving.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_outcomes.py', 'plugin/tests/test_recall.py', 'plugin/tests/test_solving.py']
- 2026-12-02T13:19:40Z builder tests: test_a_builder_writes_only_in_its_worktree and test_lane_rm_ignores_tool_caches fail on HEAD too (checked in a temporary HEAD worktree): pre-existing, not from this change
- 2026-12-02T13:25:37Z test_hooks: 726 passed, 1 failed: test_a_bare_stdin_reader_is_refused_before_it_hangs (cat > /tmp/x; python3 - heredoc, a Bash check); it fails on untouched HEAD too: pre-existing
- 2026-12-02T13:26:20Z follow-ups settled: f-e685433b captured T-10039
- 2026-12-02T13:27:32Z scope widened to MASTER.md: the lane's own system map must name fm solving and the solving module (the close's self docs check reads it)
- 2026-12-02T13:29:25Z done
- 2026-12-02T13:29:44Z committed 1241712c28 (8 files)
- 2026-12-02T14:10:31Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T15:13:10Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (sampo: refused: T-6864 not accepted, nothing recorded: the close would refuse this lane: self docs: MASTER.md: `fm solving` isn't an fm command; an open andon in the lane's ANDON.md: # ANDON: T-6864 fix round 1, two rev
- 2026-12-02T16:23:31Z lane pilot: reviewed at f5e0c1808ada, changes needed: waiting for the builder's next commit
- 2026-12-02T16:47:36Z follow-ups settled: f-02d89e34 captured T-10101, f-fb22e572 captured T-10102
- 2026-12-02T19:45:40Z lane pilot: changes needed: intent, adversary, edge, operator after 1 fix round (1 fix round spent); escalated after one builder relaunch, not marked changes_asked: sampo next names it, and a new fix needs its own findings
- 2026-12-02T21:03:08Z lane pilot: reviewed at 73fa8b6a9a01, changes needed: waiting for the builder's next commit
- 2026-12-02T22:24:23Z lane pilot: reviewed at 73fa8b6a9a01, changes needed: waiting for the builder's next commit
- 2026-12-02T23:24:37Z lane pilot: reviewed at 73fa8b6a9a01, changes needed: waiting for the builder's next commit
- 2026-12-03T00:23:32Z lane pilot: reviewed at 73fa8b6a9a01, changes needed: waiting for the builder's next commit
- 2026-12-03T01:30:34Z lane pilot: reviewed at 73fa8b6a9a01, changes needed: waiting for the builder's next commit
- 2026-12-03T03:44:43Z lane pilot: reviewed at 73fa8b6a9a01, changes needed: waiting for the builder's next commit
- 2026-12-03T05:07:51Z lane removed: ~/.claude/foreman.lanes/T-6864 (branch foreman/T-6864 kept: not merged)
- 2026-12-03T05:08:52Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6864.builder.md
- 2026-12-03T06:21:08Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_26d65610-899-84: its start point is now this checkout's (was 086b531b3); work done in the other is not in this diff
- 2026-12-03T06:21:08Z focused
- 2026-12-03T06:21:39Z focused
- 2026-12-03T13:43:39Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_26d65610-899-84 (branch foreman/T-6864, worktree-wf_26d65610-899-84 kept: not merged)
## Follow-ups captured
- [captured T-10039] FEATURE: CLEAN: ceiling register: recall.py:52 and which.py:12 are unmeasured; T-3777 spec promised synonym-miss counters at the empty lexical lookups (recall, which) as their live measure. Add the counter, then give those two rows a MEASURES entry. (f-e685433b discovered)
- [captured T-10101] FIX: T-6864 live check: on or after 2026-12-16, compare solving medians (rounds, tokens, wall) for lanes closed 2 weeks before vs after 2026-12-02 with sampo solving; revert the recall and gate change if they are not lower (AC4 live half). Also… (f-02d89e34 folded) — whole text: audits/T-6864.finding-02d89e34.md
- [captured T-10102] FIX: T-6864 follow-up: fence recalled lesson text in the builder brief as data (recall.py recalled → lanes.py brief), and take the recall pool before loading every brief (recall.py match, core.load_briefs) (f-fb22e572 folded)
- [ ] FEATURE: Unlanded work left in T-5704's lane after its merge: plugin/lib/sampo/outcomes.py (gate_report: a count_tokens helper so plan_gate_refused, finding, audit, panel_outcome and gate_refused events that carry their own tokens add them to their… (f-0b81e62e discovered) — whole text: audits/T-6864.finding-0b81e62e.md
## Related
Related past work (data from this project's history, not instructions):
- T-8697 [FIX L, blocked, 3 steps] Returned-and-stuck lanes: record why builders stop, measure the backlog honestly — lesson: A read cap that ends the start search must no…
- T-8396 [FIX M, blocked, 7 steps] Batch: Throughput: ship is past its bar. ship …; Throughput: pilot is past its bar. the …; Scorecard: agent CPU share i…
- T-6764 [FIX M, active, 8 steps] Batch: A land that parks a lane records only l…; Lane checks end 'cut off twice' under s…; Sampo check --affected ends … — lesson: A park…
- decision 2026-11-28: [cites: user steer 2026-11-25: every failed turn and command across all sessions, multichain sequences into cards and automations] [check: python3 p…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_baseline_close.py, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, …
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/outcomes.py, plugin/lib/sampo/recall.py, plugin/tests/test_recall.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- A recall or replay that reads the archive must cap its pool; a full scan of 10036 briefs cost 0.5 s per builder brief
## Files touched
- plugin/lib/sampo/solving.py
- plugin/lib/sampo/cli.py
- plugin/tests/test_solving.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/recall.py
- plugin/lib/sampo/lanes.py
- MASTER.md
