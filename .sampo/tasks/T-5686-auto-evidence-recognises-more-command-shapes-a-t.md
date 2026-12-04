---
id: T-5686
type: PERFORMANCE
tier: M
status: active
priority: urgent
scope: [plugin/lib/sampo/hooks.py, plugin/lib/sampo/cli.py, plugin/native/crates/sampo-fast/src/main.rs, plugin/tests/test_hooks.py, plugin/tests/test_cli.py]
depends_on: []
source: user
created: 2026-11-22T06:09:12Z
updated: 2026-12-04T00:56:25Z
rival_at: 2026-11-22T06:22:54Z
rival_split: true
builder_model: haiku
base: 52d370569bfbd8255ba6fb6153b03fd5a2ef6b4e
base_tree: 241c7cf1b43de099d5a28e5842588c15fa7dbaed
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-11-22T06:28:40Z
plan0_scope: [plugin/lib/sampo/hooks.py, plugin/lib/sampo/cli.py]
review_tree: 3de19a63bbdf
pilot_for: 2026-11-25T07:45:58Z
ptier: normal
ptier_why: claimed M; 6 files; 416 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, 1 left out
resolves: [merge_conflict@2026-11-22T16:05:47Z, merge_conflict@2026-11-22T18:04:13Z]
resolve_reported: cap
lane_branch: worktree-wf_ac946b66-dcf-78
builder_returned: 2026-11-25T07:45:58Z
pilot_done_at: 2026-11-30T03:36:45Z
pilot_exc_tip: ece8a62c928a7400e9654d54f61447039aef0e89
pilot_exc_tries: 1
resume_why: the lane pilot gave up resolving its park
pilot_reason: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
pilot_exc_code: c192014a5c17
pilot_exc_at: 2026-11-30T03:36:45Z
pilot_done_for: 2026-11-25T07:45:58Z
pilot_done_tip: ece8a62c928a7400e9654d54f61447039aef0e89
pilot_outcome: exception
reviewed_tip: dced1c2c88515b77ca15681f78e664a5883ca6c6
accepted_tip: dced1c2c88515b77ca15681f78e664a5883ca6c6
accepted_at: 1796305796.7
builder: 2026-12-04T00:55:13Z
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
lane: ~/.claude/foreman/.claude/worktrees/wf_ac946b66-dcf-78
lane_started: 2026-12-04T00:56:25Z
---
# Auto-evidence recognises more command shapes: a test command already run green at the…
## Raw request
> PERFORMANCE: Auto-evidence recognises more command shapes: a test command already run green at the same tree is recorded as evidence without a re-run; 81 of 485 evidence calls re-ran an identical test (~1.5 Mtok a day)
> CONTEXT: the user 2026-11-22: "automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "pedal to the metal". Mined from 331 subagent transcripts (2026-11-18 to 11-21) in ~/.cache/claude-ops/automation-builders.md; savings in Mtok a day of cache reads, ~170 a day in all.
## Interpretation
Reading 1: a test command a builder already ran green in Bash (PostToolUse sees its real exit and output) is reused when the same command is then handed to sampo task evidence --run on the same files and world: the CLI records the evidence line without running it again. The 81 re-runs of 485 evidence calls are plain test runs that are not a criterion verify command, so today neither auto path catches them: _auto_evidence (hooks.py:5359-5413) records only runs matching a verify command (_same_check :5453) and _runner_evidence (:5501) only a verify command or a project gate. Reading 2: only widen the shapes _auto_evidence matches (--deadline, 2>&1, | tail, a -k slice) and log why a run did not match. Ruled out as the whole fix: it records nothing for a command that is not a criterion verify command, which is the 81; kept as the cheap part, since the same code path reports the no-match reason.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a green test run seen by the PostToolUse hook that is not a criterion verify command leaves a ran_green event stamped with the tree and world, and a red or piped-failing run leaves none — verify with `python3 plugin/tests/run.py test_hooks -k test_a_green_non_verify_test_run_is_logged_for_reuse`
- [ ] sampo task evidence --step N --run CMD on the same tree and world records the evidence from that run without running it again (a test command already run green at the same tree is recorded without a re-run) — verify with `python3 plugin/tests/run.py test_cli -k test_evidence_reuses_a_green_run_at_the_same_tree`
- [ ] an edit between the run and the evidence call, a narrower earlier run, or a failed one makes the call run the command as before — verify with `python3 plugin/tests/run.py test_cli -k test_evidence_reruns_after_an_edit_or_a_narrower_run`
- [ ] a run that matches nothing leaves the reason in the ledger (auto: no match: why) so the shapes of the 485 evidence calls can be counted — verify with `python3 plugin/tests/run.py test_hooks -k test_auto_evidence_logs_why_a_run_did_not_match`
## Non-goals
No reuse across trees or worlds, none for a red run, none for --repeat or --bench, none for a command narrower than the one asked (a -k slice does not satisfy a full-module request). No change to how sampo task finish reuses a pass (cli.py:1808 passed_here). Not the expiry or storage of the ledger.
## Approach (options → choice → why)
1) Widen _auto_evidence matching only (strip --deadline S and 2>&1 in _unpiped :5469, accept a -k slice followed by its module in _modules :5441). Fails if the 81 re-runs were never verify commands: then no run is recorded and the builder still re-runs the same test through sampo task evidence.
2) Use what exists: the PostToolUse hook already sees every Bash run with its exit code (call site hooks.py:5065 into _auto_evidence); when no verify command matches and the run is a green runner command (_runner :5478, c.passed_summary core.py:2929), log a ran_green ledger event (c.log_event core.py:3830) with the unpiped command, c.worktree_id(p.root) core.py:632 and c.world_here() core.py:4281, as passed_here (core.py:4711) stamps its evidence. In cli.py before the run at :1011 (args.repeat 1, not --expect-fail, not --bench, not --background): look through c.ledger_tail(p, 300) for a ran_green of this task whose command equals the requested one (hooks._same_check run-vs-request >= 1, over each wrapper form hooks._runs :5427 yields) and whose tree and world equal the current ones; if found record the evidence as [ran] reused from the hook-seen run, with the time of that run, no new run. Any edit changes the tree id, so a stale run never counts; a miss or a lagging async hook falls back to the normal run, never a wrong record. Fails if the hook has not logged yet (async), costing only the old behaviour.
3) Do less: only the diagnostic (log auto: no match with the reason) so the real shapes of the 81 are known before changing matching. Safe, zero saving now; fails the aim but is step 1 of option 2.
Choice 2 (78%): same trust as the evidence the hook already records; the open risks are the async lag and what the 81 really were. The cold rival read (8 lines) is answered under Dissent: reuse keyed on the command and c.worktree_id, ledger as the store.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/core.py, plugin/tests/test_hooks.py, docs/map/files-lib-4.md, plugin/lib/fmguard.py, plugin/lib/sampo/train.py; past FIXes T-3707, T-4007, T-4015, T-4021, T-4026.
## Execution prompt
## Steps
1. [ ] Tests first (red): plugin/tests/test_hooks.py AutoEvidence (:3044, helpers hook() and task()) gets the ran_green and no-match-reason tests; plugin/tests/test_cli.py gets the two reuse tests (a lane-free project is enough: run a command through the hook, then call sampo task evidence --step 1 --run with the same text and assert the evidence line says reused and the command did not run, e.g. by a command that would fail if run twice)  <- CURRENT
2. [x] hooks.py _auto_evidence (:5359-5413), the no-hit branch (:5381-5384): when ok and _runner(cmd) names a runner and c.passed_summary(output), call c.log_event(p, ran_green, task=act.id, data={cmd, tree, world}) once per command and tree (skip when the newest ran_green already equals it); on any no-hit also log auto: no match with a short reason (no active task, not a runner, red run, shape not recognised); bookkeeping only: a failure to log never raises
3. [x] cli.py sampo task evidence --run path (:1003-1011): a helper green_run(p, b, cmd, run_root) returning the ran_green event or None (command equal or a no-narrowing superset by hooks._same_check, tree equal to c.worktree_id(run_root), world equal to c.world_here(), newest first, ledger_tail 300); when found build the result as the real run result string with a reused marker and the original time, call the same record(b) as a real run (:1053 on), and say reused in the printed line
4. [x] Run test_hooks -k AutoEvidence, test_cli -k evidence, test_builder -k evidence; check no existing evidence test now sees a reuse it did not expect (those that call the same command twice on purpose)
## Resume here
<!-- auto -->
- 2026-11-25T07:31:33Z step 1/4: Tests first (red): plugin/tests/test_hooks.py AutoEvidence (:3044, helpers hook() and task()) gets the ran_green and no-match-reason tests; plugin/tests/test_cli.py gets the two reuse tests (a lane-free project is enough: run a command through the hook, then call sampo task evidence --step 1 --run with the same text and assert the evidence line says reused and the command did not run, e.g. by a command that would fail if run twice)
- git: worktree-agent-aee1179da3c5e150e; 3 uncommitted: plugin/lib/sampo/hooks.py, plugin/tests/test_cli.py, plugin/tests/test_hooks.py
- touched since last checkpoint: plugin/tests/test_hooks.py, plugin/tests/test_cli.py, plugin/lib/sampo/hooks.py
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_hooks -k AutoEvidence` → ✗ exit 1 · Ran 5 tests in 19.2s (1 jobs, 16 at a time; slowest: AutoEvidence 3s; cpu 6.0 s; waited 8 s of 19 s wall for a slot (43%), 8 s summed over jobs) / FAILED (1 classes: test_hooks.AutoEvidence) [ran] [tree 46439d8c19e5] [world c30dcdb9a4] (2026-11-22T06:34:28Z)
- (step 1) `python3 plugin/tests/run.py test_cli -k test_evidence_re` → ✗ exit 1 · Ran 3 tests in 13.3s (1 jobs, 16 at a time; slowest: TaskLifecycle 3s; cpu 1.8 s; waited 7 s of 13 s wall for a slot (55%), 7 s summed over jobs) / FAILED (1 classes: test_cli.TaskLifecycle) [ran] [tree 46439d8c19e5] [world c30dcdb9a4] (2026-11-22T06:34:45Z)
- (step 1) `python3 plugin/tests/run.py test_cli -k test_evidence_re` → ✗ exit 1 · Ran 3 tests in 7.9s (1 jobs, 16 at a time; slowest: TaskLifecycle 3s; cpu 2.3 s) / FAILED (1 classes: test_cli.TaskLifecycle) [ran] [tree 746a7d62588f] [world c30dcdb9a4] (2026-11-22T06:35:09Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k AutoEvidence` → exit 0 · Ran 5 tests in 10.2s (1 jobs, 16 at a time; slowest: AutoEvidence 3s; cpu 2.7 s; waited 6 s of 10 s wall for a slot (56%), 6 s summed over jobs) / OK [ran] [tree 43a4e4daaca0] [world c30dcdb9a4] (2026-11-22T06:36:31Z)
- (step 3) `python3 plugin/tests/run.py test_cli -k test_evidence_re` → exit 0 · Ran 3 tests in 10.4s (1 jobs, 16 at a time; slowest: TaskLifecycle 5s; cpu 2.6 s) / OK [ran] [tree f9cf359a65f5] [world c30dcdb9a4] (2026-11-22T06:37:43Z)
- (step 4) `python3 plugin/tests/run.py test_cli -k evidence` → exit 0 · Ran 16 tests in 31.0s (6 jobs, 16 at a time; slowest: TaskLifecycle 9s, AffectedPairs 1s, Checks.test_a_failing_gate_is_not_hidden_by_a_later_passing_one_or_by_typed_evidence 1s; cpu 6.8 s; waited 20 s of 31 s wall for a slot (65%), 79 s summed over jobs) / OK [ran] [tree f9cf359a65f5] [world c30dcdb9a4] (2026-11-22T06:38:20Z)
- (step 4) `python3 plugin/tests/run.py test_builder -k evidence` → exit 0 · Ran 22 tests in 10.3s (5 jobs, 16 at a time; slowest: EvidenceForms 3s, BuilderHook.test_a_wide_check_inside_sampo_task_evidence_is_refused_like_a_direct_call 2s, BuilderHook.test_an_evidence_run_of_tests_or_a_recorded_text_is_not_refused_to_a_builder 1s; cpu 5.9 s; waited 8 s of 10 s wall for a slot (77%), 14 s summed over jobs) / OK [ran] [tree f9cf359a65f5] [world c30dcdb9a4] (2026-11-22T06:38:36Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k AutoEvidence` → red as expected (exit 1) · Ran 10 tests in 10.8s (1 jobs, 16 at a time; slowest: AutoEvidence 4s; cpu 4.1 s) / FAILED (1 classes: test_hooks.AutoEvidence) [ran] [tree a9494ef226d8] [world c30dcdb9a4] (2026-11-22T07:01:39Z)
- (step 1) `python3 plugin/tests/run.py test_cli -k TaskLifecycle` → red as expected (exit 1) · Ran 39 tests in 90.2s (1 jobs, 16 at a time; slowest: TaskLifecycle 21s; cpu 12.9 s; waited 40 s of 90 s wall for a slot (44%), 40 s summed over jobs) / FAILED (1 classes: test_cli.TaskLifecycle) [ran] [tree a9494ef226d8] [world c30dcdb9a4] (2026-11-22T07:03:15Z)
- (step 1) `python3 plugin/tests/run.py test_cli -k TaskLifecycle --expect-fail` → ✗ exit 2 · [names ...] / run.py: error: unrecognized arguments: --expect-fail [ran] [tree a8fdb78f504b] [world c30dcdb9a4] (2026-11-22T07:06:09Z)
- (step 1) `python3 plugin/tests/run.py test_cli -k TaskLifecycle` → ✗ exit 1 · Ran 39 tests in 56.1s (1 jobs, 16 at a time; slowest: TaskLifecycle 23s; cpu 12.7 s; waited 8 s of 56 s wall for a slot (14%), 8 s summed over jobs) / FAILED (1 classes: test_cli.TaskLifecycle) [ran] [tree a8fdb78f504b] [world c30dcdb9a4] (2026-11-22T07:07:09Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k AutoEvidence` → exit 0 · Ran 10 tests in 6.9s (1 jobs, 16 at a time; slowest: AutoEvidence 5s; cpu 4.2 s) / OK [ran] [tree 4c92f204bfb6] [world c30dcdb9a4] (2026-11-22T07:08:43Z)
- (step 3) `python3 plugin/tests/run.py test_cli -k TaskLifecycle` → exit 0 · Ran 39 tests in 28.9s (1 jobs, 16 at a time; slowest: TaskLifecycle 25s; cpu 12.8 s) / OK [ran] [tree 839b49db5432] [world c30dcdb9a4] (2026-11-22T07:10:20Z)
- (step 4) `python3 plugin/tests/run.py test_run_cache test_misses_why test_bookkeeping test_proof` → ✗ exit 1 · Ran 207 tests in 216.1s (116 jobs, 16 at a time; slowest: Recorder 9s, Review.test_an_executable_proof_script_keeps_its_mode_on_the_before_copy 7s, Review.test_an_executable_file_restored_from_git_keeps_its_mode 6s; cpu 155.7 s; waited 193 s of 216 s wall for a slot (89%), 1686 s summed over jobs); 35 more green in the cache / FAILED (1 classes: test_bookkeeping.FinishGaps) [ran] [tree 839b49db5432] [world c30dcdb9a4] (2026-11-22T07:14:08Z)
- (step 4) `python3 plugin/tests/run.py test_bookkeeping -k FinishGaps` → ✗ exit 1 · Ran 7 tests in 5.5s (7 jobs, 16 at a time; slowest: FinishGaps.test_a_red_step_is_re_run_at_close_and_closes_once_its_command_passes 2s, FinishGaps.test_a_red_step_names_its_failed_run_and_the_command_while_a_bare_one_keeps_the_old_message 1s, FinishGaps.test_one_refusal_names_every_gap 1s; cpu 4.3 s) / FAILED (1 classes: test_bookkeeping.FinishGaps.test_a_refused_field_naming_a_section_says_how_to_fill_it) [ran] [tree 839b49db5432] [world c30dcdb9a4] (2026-11-22T07:14:27Z)
- (step 4) `python3 plugin/tests/run.py test_hooks` → exit 0 · Ran 472 tests in 123.9s (261 jobs, 16 at a time; slowest: Stop 69s, FmSwitchPrompt.test_fm_switch_forge_a_terminal_typing_tool_in_any_shape_refuses_the_next_switch 13s, NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_python_start_takes_0_4_s 10s; cpu 265.8 s; waited 79 s of 124 s wall for a slot (63%), 867 s summed over jobs) / OK [ran] [tree 839b49db5432] [world c30dcdb9a4] (2026-11-22T07:16:42Z)
- (step 4) `python3 plugin/tests/run.py test_cli` → exit 0 · Ran 199 tests in 44.7s (87 jobs, 16 at a time; slowest: TaskLifecycle 22s, AuditPrep 8s, CaptureAndIntake 6s; cpu 87.9 s; waited 27 s of 45 s wall for a slot (60%), 234 s summed over jobs) / OK [ran] [tree 839b49db5432] [world c30dcdb9a4] (2026-11-22T07:17:32Z)
- (audit intent) `re-read criteria vs 8a72a337f` → a green run is reused only at the same tree, world, dir and command [tree 839b49db5432] (2026-11-22T07:20:30Z)
- (audit adversary) `an edit between run and result` → blocks reuse via a run-start file per tool_use_id [tree 839b49db5432] (2026-11-22T07:20:30Z)
- (audit edge) `piped, cd'd and word-only runs` → never reused; dir checked; argv matched [tree 839b49db5432] (2026-11-22T07:20:31Z)
- (audit operator) `the reused note` → survives the 300-char ledger cut [tree 839b49db5432] (2026-11-22T07:20:31Z)
- (audit maintainer) `read green_run and eligible` → Pre/Post world agreement inferred from tests; run-start files pruned at 1 h [tree 839b49db5432] (2026-11-22T07:20:31Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k test_a_green_non_verify_test_run_is_logged_for_reuse` → exit 0 · Ran 1 tests in 6.4s (1 jobs, 16 at a time; slowest: AutoEvidence 1s; cpu 4.9 s) / OK [ran] [tree fbae7a9712a2] [world c30dcdb9a4] (2026-11-22T14:06:24Z)
- (ac 2) `python3 plugin/tests/run.py test_cli -k test_evidence_reuses_a_green_run_at_the_same_tree` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: TaskLifecycle 1s; cpu 1.6 s) / OK [ran] [tree fbae7a9712a2] [world c30dcdb9a4] (2026-11-22T14:06:27Z)
- (ac 3) `python3 plugin/tests/run.py test_cli -k test_evidence_reruns_after_an_edit_or_a_narrower_run` → exit 0 · Ran 1 tests in 3.4s (1 jobs, 16 at a time; slowest: TaskLifecycle 2s; cpu 1.7 s) / OK [ran] [tree fbae7a9712a2] [world c30dcdb9a4] (2026-11-22T14:06:32Z)
- (ac 4) `python3 plugin/tests/run.py test_hooks -k test_auto_evidence_logs_why_a_run_did_not_match` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: AutoEvidence 1s; cpu 1.4 s) / OK [ran] [tree fbae7a9712a2] [world c30dcdb9a4] (2026-11-22T14:06:35Z)
- (audit intent) `recovery merge kept trunk's STAGES timing line and the task's _run_start_safe; ac 1-4 evidence recorded green; test_hooks -k AutoEvidence 10 OK, test_cli -k evidence 16 OK; shape trio green` → pass: task evidence --run reuses a green run the hook saw at the same tree, world and dir; the ledger says why a run matched nothing [tree fbae7a9712a2] (2026-11-22T14:09:14Z)
- (audit adversary) `checked the command text and run dir inputs` → pass: compared as logged; run dir stored relative and checked [tree fbae7a9712a2] (2026-11-22T14:09:14Z)
- (audit edge) `checked a late async hook log` → pass: costs a re-run only, never a wrong record [tree fbae7a9712a2] (2026-11-22T14:09:14Z)
- (audit operator) `checked cost` → pass: one ledger_tail(300) per evidence --run, saves a test re-run on a hit [tree fbae7a9712a2] (2026-11-22T14:09:14Z)
- (audit maintainer) `read the conflict resolution in hooks.run` → pass: both lines kept, trunk first; ops-1 doc line is a follow-up [tree fbae7a9712a2] (2026-11-22T14:09:14Z)
- (audit intent) `builder: test_fast_equiv whole module OK (Passthrough red reproduced first), test_hooks -k AutoEvidence OK, test_cli -k evidence OK, test_left_out test_docs OK, test_run -k EnvClassified OK` → pass: a green test run the hook saw is reused as evidence at the same tree and world; the repo-shape red was a stale MIRRORS hash for hooks._run [tree e4358287312f] (2026-11-22T15:17:59Z)
- (audit adversary) `read the _run_start_safe call and sampo-fast allow()` → pass: the new call acts only on Bash, which the fast path always hands to Python, so the re-pinned hash adds no unmirrored behaviour [tree e4358287312f] (2026-11-22T15:17:59Z)
- (audit edge) `checked a stale native binary` → pass: a stale binary defers every call to Python [tree e4358287312f] (2026-11-22T15:17:59Z)
- (audit operator) `checked cost` → pass: saves a re-run per evidence step at the same tree [tree e4358287312f] (2026-11-22T15:18:00Z)
- (audit maintainer) `read the MIRRORS comment` → pass: hash change says why; main.rs scope widened with a logged reason [tree e4358287312f] (2026-11-22T15:18:00Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k test_a_green_non_verify_test_run_is_logged_for_reuse` → ✗ exit 1 · Ran 1 tests in 6.0s (1 jobs, 16 at a time; slowest: AutoEvidence 1s; cpu 4.9 s) / FAILED (1 classes: test_hooks.AutoEvidence) [ran] [tree 76fccd4a50ba] [world c30dcdb9a4] (2026-11-25T07:15:37Z)
- (ac 2) `python3 plugin/tests/run.py test_cli -k test_evidence_reuses_a_green_run_at_the_same_tree` → ✗ exit 1 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: TaskLifecycle 0s; cpu 1.2 s) / FAILED (1 classes: test_cli.TaskLifecycle) [ran] [tree 76fccd4a50ba] [world c30dcdb9a4] (2026-11-25T07:15:39Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k test_a_green_non_verify_test_run_is_logged_for_reuse` → ✗ exit 1 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: AutoEvidence 0s; cpu 1.4 s) / FAILED (1 classes: test_hooks.AutoEvidence) [ran] [tree 11896b8a9b33] [world c30dcdb9a4] (2026-11-25T07:15:52Z)
- (step 1) `python3 plugin/tests/run.py test_cli -k test_evidence_reuses_a_green_run_at_the_same_tree` → ✗ exit 1 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: TaskLifecycle 0s; cpu 1.2 s) / FAILED (1 classes: test_cli.TaskLifecycle) [ran] [tree 11896b8a9b33] [world c30dcdb9a4] (2026-11-25T07:15:55Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k AutoEvidence` → exit 0 · Ran 5 tests in 3.4s (1 jobs, 16 at a time; slowest: AutoEvidence 2s; cpu 2.7 s) / OK [ran] [tree be6e860fcb2e] [world c30dcdb9a4] (2026-11-25T07:17:17Z)
- (step 3) `python3 plugin/tests/run.py test_cli -k test_evidence_re` → ✗ exit 1 · Ran 3 tests in 24.7s (1 jobs, 16 at a time; slowest: TaskLifecycle 3s; cpu 2.2 s; waited 18 s of 25 s wall for a slot (73%), 18 s summed over jobs) / FAILED (1 classes: test_cli.TaskLifecycle) [ran] [tree 1bb9e4b6a8e3] [world c30dcdb9a4] (2026-11-25T07:18:25Z)
- (step 3) `python3 plugin/tests/run.py test_cli -k test_evidence_re` → exit 0 · Ran 3 tests in 6.3s (1 jobs, 16 at a time; slowest: TaskLifecycle 3s; cpu 2.7 s) / OK [ran] [tree d75f3dfbb004] [world c30dcdb9a4] (2026-11-25T07:18:40Z)
- (step 4) `python3 plugin/tests/run.py test_hooks -k AutoEvidence` → exit 0 · Ran 5 tests in 7.8s (1 jobs, 16 at a time; slowest: AutoEvidence 5s; cpu 2.9 s) / OK [ran] [tree 9944f4f45cba] [world c30dcdb9a4] (2026-11-25T07:19:18Z)
- (step 5) `python3 plugin/tests/run.py test_left_out` → exit 0 · Ran 4 tests in 9.7s (1 jobs, 16 at a time; slowest: LeftOut 1s; cpu 8.0 s) / OK [ran] [tree 9944f4f45cba] [world c30dcdb9a4] (2026-11-25T07:19:33Z)
- (step 5) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 141 tests in 101.7s (40 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 11s, DocsProof 3s, DocsImpactResolve 3s; cpu 42.7 s; waited 83 s of 102 s wall for a slot (81%), 716 s summed over jobs); 16 more green in the cache / OK [ran] [tree 9944f4f45cba] [world c30dcdb9a4] (2026-11-25T07:21:16Z)
- (step 5) `python3 plugin/tests/run.py test_run -k EnvClassified` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: EnvClassified 0s; cpu 1.1 s) / OK [ran] [tree 9944f4f45cba] [world c30dcdb9a4] (2026-11-25T07:21:20Z)
- (step 6) `python3 plugin/tests/run.py test_hooks -k PostToolUse` → exit 0 · Ran 7 tests in 3.0s (1 jobs, 16 at a time; slowest: PostToolUse 1s; cpu 2.2 s) / OK [ran] [tree 9944f4f45cba] [world c30dcdb9a4] (2026-11-25T07:21:29Z)
- (step 6) `python3 plugin/tests/run.py test_cli -k TaskLifecycle` → exit 0 · Ran 35 tests in 18.9s (1 jobs, 16 at a time; slowest: TaskLifecycle 18s; cpu 11.8 s) / OK [ran] [tree 9944f4f45cba] [world c30dcdb9a4] (2026-11-25T07:21:49Z)
- (step 7) `python3 plugin/tests/run.py test_hooks -k AutoEvidence` → exit 0 · Ran 5 tests in 3.2s (1 jobs, 16 at a time; slowest: AutoEvidence 2s; cpu 2.6 s) / OK [ran] [tree 82fe4b359bf5] [world c30dcdb9a4] (2026-11-25T07:22:21Z)
- (step 7) `python3 plugin/tests/run.py test_cli -k test_evidence_re` → exit 0 · Ran 3 tests in 4.5s (1 jobs, 16 at a time; slowest: TaskLifecycle 3s; cpu 2.6 s) / OK [ran] [tree 82fe4b359bf5] [world c30dcdb9a4] (2026-11-25T07:22:26Z)
- (step 8) `python3 plugin/tests/run.py test_hooks -k AutoEvidence` → ✗ exit 1 · Ran 10 tests in 8.7s (1 jobs, 16 at a time; slowest: AutoEvidence 4s; cpu 4.0 s) / FAILED (1 classes: test_hooks.AutoEvidence) [ran] [tree 3ca30b9c1d0f] [world c30dcdb9a4] (2026-11-25T07:30:00Z)
- (step 8) `python3 plugin/tests/run.py test_cli -k test_evidence_re` → exit 0 · Ran 3 tests in 4.2s (1 jobs, 16 at a time; slowest: TaskLifecycle 3s; cpu 2.6 s) / OK [ran] [tree 3ca30b9c1d0f] [world c30dcdb9a4] (2026-11-25T07:30:05Z)
- (step 8) `python3 plugin/tests/run.py test_cli -k test_a_red_run` → ✗ exit 1 · Ran 2 tests in 13.2s (2 jobs, 16 at a time; slowest: TaskShowInALane 1s, TaskLifecycle 1s; cpu 2.2 s; waited 10 s of 13 s wall for a slot (79%), 17 s summed over jobs) / FAILED (1 classes: test_cli.TaskLifecycle) [ran] [tree 3ca30b9c1d0f] [world c30dcdb9a4] (2026-11-25T07:30:24Z)
- (step 8) `python3 plugin/tests/run.py test_hooks -k AutoEvidence` → exit 0 · Ran 10 tests in 5.2s (1 jobs, 16 at a time; slowest: AutoEvidence 4s; cpu 4.2 s) / OK [ran] [tree 5bb2f11952b4] [world c30dcdb9a4] (2026-11-25T07:33:36Z)
- (step 8) `python3 plugin/tests/run.py test_cli -k TaskLifecycle` → exit 0 · Ran 36 tests in 19.2s (1 jobs, 16 at a time; slowest: TaskLifecycle 18s; cpu 12.4 s) / OK [ran] [tree 5bb2f11952b4] [world c30dcdb9a4] (2026-11-25T07:33:59Z)
- (step 8) `python3 plugin/tests/run.py test_hooks -k PostToolUse` → exit 0 · Ran 7 tests in 2.8s (1 jobs, 16 at a time; slowest: PostToolUse 1s; cpu 2.2 s) / OK [ran] [tree 5bb2f11952b4] [world c30dcdb9a4] (2026-11-25T07:34:04Z)
- (step 8) `python3 plugin/tests/run.py test_cli` → exit 0 · Ran 211 tests in 73.6s (76 jobs, 16 at a time; slowest: TaskLifecycle 22s, AuditPrep 7s, CaptureAndIntake 7s; cpu 109.4 s; waited 36 s of 74 s wall for a slot (49%), 383 s summed over jobs) / OK [ran] [tree 5bb2f11952b4] [world c30dcdb9a4] (2026-11-25T07:44:18Z)
- (step 8) `python3 plugin/tests/run.py test_hooks` → exit 0 · Ran 6 tests in 28.9s (6 jobs, 16 at a time; slowest: PromptLock 1s, ReviewNits 1s, Anergy 0s; cpu 26.5 s); 623 more green in the cache / OK [ran] [tree 5bb2f11952b4] [world c30dcdb9a4] (2026-11-25T07:44:50Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 3de19a63bbdf] (2026-11-25T08:03:14Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 3de19a63bbdf] (2026-11-25T08:03:15Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k test_a_green_non_verify_test_run_is_logged_for_reuse` → ✗ exit 1 · run.py: no test matches test_hooks with -k test_a_green_non_verify_test_run_is_logged_for_reuse [ran] [world c30dcdb9a4] (2026-12-03T13:41:11Z)
- (ac 2) `python3 plugin/tests/run.py test_cli -k test_evidence_reuses_a_green_run_at_the_same_tree` → ✗ exit 1 · run.py: no test matches test_cli with -k test_evidence_reuses_a_green_run_at_the_same_tree [ran] [world c30dcdb9a4] (2026-12-03T13:41:11Z)
- (ac 3) `python3 plugin/tests/run.py test_cli -k test_evidence_reruns_after_an_edit_or_a_narrower_run` → ✗ exit 1 · run.py: no test matches test_cli with -k test_evidence_reruns_after_an_edit_or_a_narrower_run [ran] [world c30dcdb9a4] (2026-12-03T13:41:11Z)
- (ac 4) `python3 plugin/tests/run.py test_hooks -k test_auto_evidence_logs_why_a_run_did_not_match` → ✗ exit 1 · run.py: no test matches test_hooks with -k test_auto_evidence_logs_why_a_run_did_not_match [ran] [world c30dcdb9a4] (2026-12-03T13:41:11Z)
- (audit intent) `builder self-review at tip dced1c2c88; lead check: trunk merged, criteria re-run in the lane` → 4 criterion tests (test_hooks 2, test_cli 2) each OK; diff matches the 4 criteria, only hooks.py, cli.py and their tests [tree 77115d922011] (2026-12-03T13:49:51Z)
- (audit adversary) `builder self-review at tip dced1c2c88; lead check: read hooks.py _run_seen and cli.py _green_reuse as adversary` → secfindings T-5686 both MEDIUMs fixed at tip: env_id keyed in record and compared, piped run never green and piped request never reused, CACHE_DAYS freshness; chains/multiline refused; secrets redacted in ledger key [tree 77115d922011] (2026-12-03T13:49:51Z)
- (audit edge) `builder self-review at tip dced1c2c88; lead check: edge cases read` → zero-test OK, no git tree, red after green on overlapping check, narrower earlier run, edit between run and call all return None/rerun; covered by criterion tests [tree 77115d922011] (2026-12-03T13:49:51Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k test_a_green_non_verify_test_run_is_logged_for_reuse` → ✗ exit 1 · run.py: no test matches test_hooks with -k test_a_green_non_verify_test_run_is_logged_for_reuse [ran] [world c30dcdb9a4] (2026-12-04T00:54:45Z)
- (ac 2) `python3 plugin/tests/run.py test_cli -k test_evidence_reuses_a_green_run_at_the_same_tree` → ✗ exit 1 · run.py: no test matches test_cli with -k test_evidence_reuses_a_green_run_at_the_same_tree [ran] [world c30dcdb9a4] (2026-12-04T00:54:45Z)
- (ac 3) `python3 plugin/tests/run.py test_cli -k test_evidence_reruns_after_an_edit_or_a_narrower_run` → ✗ exit 1 · run.py: no test matches test_cli with -k test_evidence_reruns_after_an_edit_or_a_narrower_run [ran] [world c30dcdb9a4] (2026-12-04T00:54:45Z)
- (ac 4) `python3 plugin/tests/run.py test_hooks -k test_auto_evidence_logs_why_a_run_did_not_match` → ✗ exit 1 · run.py: no test matches test_hooks with -k test_auto_evidence_logs_why_a_run_did_not_match [ran] [world c30dcdb9a4] (2026-12-04T00:54:45Z)
## Log
- 2026-11-22T06:09:12Z created
- 2026-11-22T06:22:26Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/cli.py']
- 2026-11-22T06:22:32Z planned: it has criteria and steps
- 2026-11-22T06:27:50Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5686.builder.md
- 2026-11-22T06:28:40Z focused
- 2026-11-22T06:28:40Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-11-22T06:46:18Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T07:18:40Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T08:22:21Z land: parked: conflicts with an earlier lane in the train: plugin/lib/sampo/hooks.py
- 2026-11-22T08:50:12Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-af5dc401395259d1e removed, work kept on worktree-agent-af5dc401395259d1e — recovery 1 of 2: merge conflict
- 2026-11-22T14:04:53Z set priority=urgent
- 2026-11-22T14:04:57Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5686.builder.md
- 2026-11-22T14:05:42Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a95d686136ff70738: its start point is now this checkout's (was 19f47b5ba); work done in the other is not in this diff
- 2026-11-22T14:05:42Z focused
- 2026-11-22T14:08:20Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T15:07:28Z left out of a merge train: its merge turns the repo-shape classes red (test_fast_equiv.Passthrough)
- 2026-11-22T15:12:11Z land: parked: its merge turns the repo-shape classes red (test_fast_equiv.Passthrough)
- 2026-11-22T15:12:49Z set priority=urgent
- 2026-11-22T15:12:50Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a95d686136ff70738 removed, work kept on worktree-agent-a95d686136ff70738 (forced: parked by the 09:10 train)
- 2026-11-22T15:12:55Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5686.builder.md
- 2026-11-22T15:13:17Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a1ed69cc03006f6d7: its start point is now this checkout's (was d507161d1); work done in the other is not in this diff
- 2026-11-22T15:13:17Z focused
- 2026-11-22T15:14:32Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/cli.py', 'plugin/native/crates/sampo-fast/src/main.rs']
- 2026-11-22T15:17:26Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T15:23:36Z land: parked: conflicts with foreman/build: plugin/native/crates/sampo-fast/src/main.rs
- 2026-11-22T18:05:25Z lane pilot: lane pilot resolve gave up on the merge conflict after 2 tries: the lane waits for a person
- 2026-11-22T18:58:03Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a1ed69cc03006f6d7 removed, work kept on worktree-agent-a1ed69cc03006f6d7 — recovery 2 of 2: merge conflict
- 2026-11-22T18:58:07Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5686.builder.md
- 2026-11-25T07:10:12Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5686.builder.md
- 2026-11-25T07:10:51Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-aee1179da3c5e150e: its start point is now this checkout's (was 66ec37838); work done in the other is not in this diff
- 2026-11-25T07:10:51Z focused
- 2026-11-25T07:22:50Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-25T07:22:52Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-25T07:22:59Z steer: ANDON answered by the lead: plugin/tests/test_hooks.py and test_cli.py are in scope (they test the changed hooks.py/cli.py code)
- 2026-11-25T07:23:17Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/cli.py', 'plugin/native/crates/sampo-fast/src/main.rs', 'plugin/tests/test_hooks.py', 'plugin/tests/test_cli.py']
- 2026-11-25T07:45:58Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-25T08:07:10Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-26T23:46:21Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-11-27T00:32:02Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-11-27T01:18:46Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-11-27T05:46:49Z blocked: the lane pilot gave up resolving its park (resumed 2 times by the queue runner: no more resumes)
- 2026-11-28T22:07:39Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-11-28T22:52:49Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-11-29T03:18:14Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-11-29T04:18:18Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-11-29T05:03:25Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-11-29T05:55:13Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-11-29T06:57:08Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-11-29T07:48:37Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-11-29T08:56:55Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-11-29T10:28:49Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-11-29T12:13:28Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-11-29T13:37:27Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-11-29T14:40:17Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-11-29T15:44:11Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-11-29T16:31:17Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-11-30T03:36:45Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-01T18:02:37Z unblocked: builder gave up on an older trunk; trunk has moved since: retry from the kept branch
- 2026-12-03T13:40:55Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aee1179da3c5e150e (branch worktree-agent-aee1179da3c5e150e kept: not merged)
- 2026-12-03T13:41:27Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5686.builder.md
- 2026-12-03T13:42:01Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_d25c2ce3-6ea-128: its start point is now this checkout's (was a53e986d8); work done in the other is not in this diff
- 2026-12-03T13:42:01Z focused
- 2026-12-03T13:42:13Z focused
- 2026-12-04T00:46:34Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_d25c2ce3-6ea-128 (branch worktree-wf_d25c2ce3-6ea-128 kept: not merged)
- 2026-12-04T00:55:13Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5686.builder.md
- 2026-12-04T00:56:05Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_ac946b66-dcf-78: its start point is now this checkout's (was 07c561eaa); work done in the other is not in this diff
- 2026-12-04T00:56:05Z focused
- 2026-12-04T00:56:19Z focused
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: the auto-evidence path (likely in `plugin/lib/fmhooks.py` / `plugin/lib/sampo/cli.py`, wherever evidence calls are recorded) should recognise a test command that already ran green at the same tree (same HEAD plus dirty-state hash) and record it as evidence from the prior result instead o…
- Broader: "recognises more command shapes" means widening the command classifier (pytest, `plugin/tests/run.py`, `python3 -I ...workflowlint.py`, `fm doctor`, cargo test, `claude plugin test`) so wrapper variants (`cd x && pytest -q`, env prefixes, flag reordering) normalise to the same key. Reuse i…
- Narrower: only the reuse half is new, because a classifier and an evidence store already exist. The work is a lookup of the "green at tree X" record before execution.
- Unlikely: a hook or card that pre-injects prior results into subagent context so builders never request evidence. It only appears if the evidence call is made by the agent, not by `fm`.
Approaches:
- Key the cache on (normalised command, tree fingerprint). Normalise with `shlex` (strip `cd`, env vars, `-q`/`-v`, and reorder flags). Fingerprint is `git rev-parse HEAD` plus a hash of `git diff HEAD` and untracked files. The evidence recorder checks for a green entry before running and writes a "r…
- Reuse the existing evidence log as the store (no new file). Scan recent green rows for a matching key, so replay (`fm replay`) and the log stay consistent. Cheaper to build, but needs the key fields added to the row schema.
- Do the check in a PreToolUse hook in `plugin/lib/fmhooks.py` that intercepts a Bash test command and returns the cached green result. This saves the turn as well as the run, but must stay within the `plugin/tests/bench_hooks.py --runs 20` latency budget.
- Scope fingerprints per test target using the tests→sources map (e.g. `test_accept_*.py` → `train.py`). A change elsewhere then doesn't invalidate. More hits, but the dependency map is incomplete (many tests are unmapped), so fall back to the whole-tree hash.
Failure modes:
- A false green hit: the fingerprint misses untracked or ignored files, env vars, or generated fixtures (`plugin/tests/fixtures/instruments/repo/app.py`), so stale evidence is recorded for a tree that would now fail.
- Flaky or time-dependent tests, or ones with side effects (`fm doctor`, `roundtrip.py`, `bench_hooks.py` timings), get cached as green. Reuse must be limited to a deterministic allowlist, and benchmark or doctor commands excluded.
- Normalisation over-merges: `pytest -k foo` and `pytest` collapse to one key, or a different cwd or path argument is dropped, so a narrow green run satisfies a broader request.
- Reused evidence is indistinguishable from a fresh run downstream (acceptance in `plugin/lib/sampo/train.py`, `fm replay`), so provenance is lost, or a re-run of a red test is suppressed because only the last green row is checked and not any newer red one.
## Dissent
- [x] rival reading: Likeliest: the auto-evidence path (likely in `plugin/lib/fmhooks.py` / `plugin/lib/sampo/cli.py`, wherever evidence calls are recorded) should recognise a test command that already ran green at the same tree (same HEAD plus dirty-state hash) and record it as evidence from the prior result instead o… — answered: adopted: this is the chosen approach (option 2): the hook logs a green run stamped with the tree and the CLI reuses it
- [x] rival reading: Broader: "recognises more command shapes" means widening the command classifier (pytest, `plugin/tests/run.py`, `python3 -I ...workflowlint.py`, `fm doctor`, cargo test, `claude plugin test`) so wrapper variants (`cd x && pytest -q`, env prefixes, flag reordering) normalise to the same key. Reuse i… — answered: adopted: wrapper variants are normalised by the existing _runs (hooks.py:5434, T-3501: cd, nice, timeout, env) and _same_check; step 3 matches the request against every _runs form of the logged comma…
- [x] rival reading: Narrower: only the reuse half is new, because a classifier and an evidence store already exist. The work is a lookup of the "green at tree X" record before execution. — answered: adopted: only the reuse lookup is new; the shape widening stays as the no-match reason log (criterion 4)
- [x] rival reading: Unlikely: a hook or card that pre-injects prior results into subagent context so builders never request evidence. It only appears if the evidence call is made by the agent, not by `fm`. — answered: rejected: the evidence call is made by the builder through sampo task evidence, so nothing is pre-injected; reuse sits in that call
- [x] rival approach: Key the cache on (normalised command, tree fingerprint). Normalise with `shlex` (strip `cd`, env vars, `-q`/`-v`, and reorder flags). Fingerprint is `git rev-parse HEAD` plus a hash of `git diff HEAD` and untracked files. The evidence recorder checks for a green entry before running and writes a "r… — answered: adopted: the key is (normalised command, c.worktree_id(root), c.world_here()); worktree_id (core.py:632) is a content id of tracked and untracked files from a throwaway index, so it already is the fi…
- [x] rival approach: Reuse the existing evidence log as the store (no new file). Scan recent green rows for a matching key, so replay (`fm replay`) and the log stay consistent. Cheaper to build, but needs the key fields added to the row schema. — answered: adopted: the existing ledger is the store (ran_green events), no new file; the row fields cmd, tree, world are the only new data
- [x] rival approach: Do the check in a PreToolUse hook in `plugin/lib/fmhooks.py` that intercepts a Bash test command and returns the cached green result. This saves the turn as well as the run, but must stay within the `plugin/tests/bench_hooks.py --runs 20` latency budget. — answered: rejected: a PreToolUse hook can deny or rewrite a command but not answer it with a cached result, and it runs before the command so it cannot know the tree is unchanged without paying the hook latenc…
- [x] rival approach: Scope fingerprints per test target using the tests→sources map (e.g. `test_accept_*.py` → `train.py`). A change elsewhere then doesn't invalidate. More hits, but the dependency map is incomplete (many tests are unmapped), so fall back to the whole-tree hash. — answered: rejected: the tests-to-sources map is incomplete (the rival says so), so a per-target key would reuse a green run across a change that mattered; the whole-tree id is the safe key, per-target keys are…
## Related
Related past work (data from this project's history, not instructions):
- T-5683 [PERFORMANCE M, planned, 4 steps] Per-lens reviewer pack: sampo audit prep gives each review lens only the non-test diff…
- T-5684 [PERFORMANCE M, planned, 4 steps] Resume brief for recovered lanes: a recovered lane's brief carries what the last builder…
- T-5685 [PERFORMANCE M, active, 4 steps] One short startup line for fm-* agents: the SessionStart and compaction context for…
- decision 2026-11-13: Accepted the plugin supply-chain baseline after review: security-guidance 2.0.19 to 2.0.20 from the official marketplace (auto-updated 2026-11-12). …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_breaker.py, plugin/tests/test_…
## Close fields
CHANGELOG: `fm task evidence --run` reuses a test run the hook saw pass at the same tree and world, instead of running it again (T-5686).
TITLE: Reuse a green test run at the same tree instead of re-running it (T-5686)
LESSON: a passing result already observed at the same tree and world is evidence; a skipped record should say why, so a missed reuse can be read from the ledger.
NUMBERS: none: the re-run rate was not re-measured in this lane; the new tests pin the reuse and its refusals.
DOCS: none: MASTER.md's auto-evidence line describes criterion-verify matching, which still holds; the reuse path is not yet in docs/map/ops-1.md (follow-up).
## Preflight
Changed in scope since this was planned (2026-11-22): plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, plugin/native/crates/sampo-fast/src/main.rs, plugin/tests/test_cli.py, plugin/tests/test_hooks.py; re-ground the plan against them before editing
