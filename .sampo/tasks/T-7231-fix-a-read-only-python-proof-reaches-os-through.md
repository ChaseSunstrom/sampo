---
id: T-7231
type: FIX
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-27T07:42:36Z
updated: 2026-12-03T15:00:40Z
asked: derived
lane_branch: foreman/T-6626
base: 483b5fb83427b729aebd010cb4482253d485610a
base_tree: a94a7ade52abbf6914833c04360762135488396f
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-27T07:42:38Z
plan0_scope: []
pilot_for: tip:ff9d37efca4abfb32991bff257cba33f95d60c2e
review_tree: 7510d8d1ed96
pilot_tip: 1796fb5134d72d9f559db94cc31eff40e7f0b36d
pilot_code: 7965867329f5
pilot_ok: []
changes_asked: lane-pilot
changes_asked_at: 2026-11-27T22:03:11Z
changes_asked_tree: 7490d26f5c20
pilot_reason: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (the fix session moved the lane branch (it has no git)); marked changes_asked, not accepted: sampo next names the relay
pilot_done_at: 2026-11-27T21:50:19Z
pilot_exc_tip: ff9d37efca4abfb32991bff257cba33f95d60c2e
pilot_exc_tries: 1
run_kept: ~/.claude/foreman.lanes/T-6626
resume_why: its builder stopped with nothing running in its lane for 1.2 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it
builder_model: haiku
pilot_done_for: tip:ff9d37efca4abfb32991bff257cba33f95d60c2e
pilot_done_tip: ff9d37efca4abfb32991bff257cba33f95d60c2e
pilot_outcome: exception
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard.py; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard.py
paused_tree: c98708b59335bd15b2f866343567f2c491432db9
parked_tip: 1796fb5134d72d9f559db94cc31eff40e7f0b36d
parked_for: T-9527
---
# FIX: a read-only python proof reaches os through pathlib's parser (Path(x).parser.sys.modules['os'].remove) and other Path attributes
## Raw request
> FIX: a read-only python proof reaches os through pathlib's parser (Path(x).parser.sys.modules['os'].remove) and other Path attributes
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the guard refuses every Path attribute outside the reading allowlist, the parser chain included — verify with `python3 plugin/tests/run.py test_guard -k pathlib_parser_reaches_no_module`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] red: add test_pathlib_parser_reaches_no_module; fix _open_targets allowlist; green  <- CURRENT
## Resume here
<!-- auto -->
- 2026-11-27T09:41:09Z steps 1/1 done
- git: foreman/T-6626; 2 uncommitted: plugin/lib/fmguard.py, plugin/tests/test_guard.py
- touched since last checkpoint: ~/.cache/t7231-adv.py, ~/.cache/t7231-adv2.py, ~/.cache/t7231-probe.py, plugin/tests/test_guard.py, plugin/lib/fmguard.py
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_guard -k pathlib_parser_reaches_no_module 2>&1 | grep -A3 "AssertionError\|^OK\|^FAILED" | head -20` → ✗ exit 1 · -- / FAILED (1 classes: test_guard.InterpreterReads) [ran] [tree be0621b111d8] [world c30dcdb9a4] (2026-11-27T07:42:49Z)
- (step 1) `python3 plugin/tests/run.py test_guard -k pathlib_parser_reaches_no_module` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: InterpreterReads 0s; cpu 1.1 s) / OK [ran] [tree 372b1cc06423] [world c30dcdb9a4] (2026-11-27T07:44:23Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree f7aedcfee50d] (2026-11-27T08:24:01Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_guard -k pathlib_parser_reaches_no_module 2>&1 | tail -40` → exit 0 · Ran 1 tests in 5.5s (1 jobs, 16 at a time; slowest: InterpreterReads 0s; cpu 5.2 s) / OK [ran] [tree f7aedcfee50d] [world c30dcdb9a4] (2026-11-27T09:14:02Z)
- (step 1) `python3 plugin/tests/run.py test_guard -k pathlib_parser_reaches_no_module` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: InterpreterReads 0s; cpu 1.4 s) / OK [ran] [tree f7aedcfee50d] [world c30dcdb9a4] (2026-11-27T09:16:12Z)
- `python3 plugin/tests/run.py test_guard -k no_module` → ✗ exit 1 · Ran 2 tests in 6.0s (1 jobs, 16 at a time; slowest: InterpreterReads 0s; cpu 5.5 s) / FAILED (1 classes: test_guard.InterpreterReads) (start tree + this task's tests) [ran] [tree e86253fa71a5] [world c30dcdb9a4] (2026-11-27T09:33:04Z)
- `python3 plugin/tests/run.py test_guard -k no_module` → exit 0 · Ran 2 tests in 1.4s (1 jobs, 16 at a time; slowest: InterpreterReads 0s; cpu 1.2 s) / OK [ran] [tree e86253fa71a5] [world c30dcdb9a4] (2026-11-27T09:33:04Z)
- (step 1) `python3 plugin/tests/run.py test_guard -k pathlib_parser_reaches_no_module` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: InterpreterReads 0s; cpu 1.3 s) / OK [ran] [tree c98708b59335] [world c30dcdb9a4] (2026-11-27T09:33:14Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k pathlib_parser_reaches_no_module` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T09:33:14Z [ran] [tree c98708b59335] [world c30dcdb9a4] (2026-11-27T09:33:30Z)
- (audit adversary) `criterion 1: test_pathlib_parser_reaches_no_module passes on the final code; red on the start tree (proved). Sweep: test_dynamic_lookups_reach_no_module (getattr chains, __import__, sys.modules, from os import remove, eval) red before, green now. Full guard suite 871+ run: only the 4 LaneAutoFocus classes fail, same as with the diff reversed (pre-existing). Guard, read-mode, overrefusal and hook modules: 699 run OK, 937 green from cache at this code.` → probed getattr chains, __import__, sys.modules without an os import, from-imports of os/sys writers, and eval strings against the guard through its real check; the first five were allowed before the fix and are blocked by the state-direct check now; reads (sys.argv, from os import getcwd, Path.glob) stay allowed [tree c98708b59335] (2026-11-27T09:33:30Z)
- (audit self) `criterion 1: test_pathlib_parser_reaches_no_module passes on the final code; red on the start tree (proved). Sweep: test_dynamic_lookups_reach_no_module (getattr chains, __import__, sys.modules, from os import remove, eval) red before, green now. Full guard suite 871+ run: only the 4 LaneAutoFocus classes fail, same as with the diff reversed (pre-existing). Guard, read-mode, overrefusal and hook modules: 699 run OK, 937 green from cache at this code.` → no findings [tree c98708b59335] (2026-11-27T09:33:30Z)
- (audit adversary) `criterion 1: test_pathlib_parser_reaches_no_module passes on the final code; red on the start tree (proved). Sweep: test_dynamic_lookups_reach_no_module (getattr chains, __import__, sys.modules, from os import remove, eval) red before, green now. Full guard suite: only the 4 LaneAutoFocus classes fail, same as with the diff reversed (pre-existing). Guard, read-mode, overrefusal and hook modules: 699 run OK, 937 green from cache at this code.` → probed getattr chains, __import__, sys.modules without an os import, from-imports of os/sys writers, and eval strings against the guard through its real check; the first five were allowed before the fix and are blocked by the state-direct check now; reads (sys.argv, from os import getcwd, Path.glob) stay allowed [tree c98708b59335] (2026-11-27T09:45:36Z)
- (audit self) `criterion 1: test_pathlib_parser_reaches_no_module passes on the final code; red on the start tree (proved). Sweep: test_dynamic_lookups_reach_no_module (getattr chains, __import__, sys.modules, from os import remove, eval) red before, green now. Full guard suite: only the 4 LaneAutoFocus classes fail, same as with the diff reversed (pre-existing). Guard, read-mode, overrefusal and hook modules: 699 run OK, 937 green from cache at this code.` → no findings [tree c98708b59335] (2026-11-27T09:45:36Z)
- (step 1) `python3 plugin/tests/run.py test_affected_rules test_backlog test_bench_hooks test_bookkeeping::CloseUndo test_bookkeeping::CommitAfterFocus test_bookkeeping::CommitOwnFiles test_bookkeeping::FinalRun test_bookkeeping::FinishGaps test_bookkeeping::Reproduce test_bookkeeping::SessionTrailer test_bookkeeping::UnprovenTrailer test_builder test_builder_wide_check test_close_fields_trailer::CloseFieldsTrailer test_doctor test_doctor_hook_fallback test_fast_equiv test_fmpy::HookUnderOldPython test_fmpy::RegexPrograms test_guard test_guard_cases test_guard_cpu test_guard_debris test_guard_diff test_guard_evasions test_guard_exec_vectors test_guard_git test_guard_hardening test_guard_interp_leftovers test_guard_latency test_guard_mine test_guard_overrefusal test_guard_pipes test_guard_read_modes test_guard_sampo test_guard_script_scale test_guard_script_size test_guard_state_key test_guard_try test_guard_verb test_guard_writer_index test_hooks test_hooksmoke test_lane_brief test_lane_flow::LiveFlow test_lanepilot test_left_out test_measure test_models test_outside test_panic test_pass1 test_pass4 test_pause_owner test_proof_red_on_unfixed test_recall::Consolidate test_redefinitions test_rename_aliases test_rename_scan test_safety test_safety_gate::SafetyGate test_serve test_smith_tool_detour test_suite_hygiene test_unattended::RunModels test_unattended::Unattended` → ✗ exit 1 · Ran 179 tests in 288.7s (136 jobs, 16 at a time; slowest: LiveFlow.test_clean_return_reviews_lands_closes 241s, LockProbe 6s, Fits 6s; cpu 157.4 s; waited 37 s of 289 s wall for a slot (13%), 401 s summed over jobs); 2752 more green in the cache / FAILED (25 classes: test_lane_flow.LiveFlow.test_clean_return_reviews_lands_closes, test_builder.Brief, test_lane_flow.LiveFlow.test_findings_stop_flow, test_guard.LaneAutoFocus.test_a_brief_recording_the_lane_is_its_task_and_none_or_several_still_refuse, test_lane_flow.LiveFlow.test_gated_project_unchanged, +20 more) [ran] [tree c98708b59335] [world c30dcdb9a4] (2026-11-27T09:50:50Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 6508885be326] (2026-11-27T21:50:18Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a83fcca9cfe9] (2026-11-27T22:00:45Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree a83fcca9cfe9] (2026-11-27T22:00:45Z)
## Log
- 2026-11-27T07:42:36Z created
- 2026-11-27T07:42:38Z focused
- 2026-11-27T07:42:38Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-27T07:42:44Z focused
- 2026-11-27T07:57:56Z hypothesis: the red tests came from one fallback firing on any unlisted attribute (p.isdigit, mkdir, symlink_to) and os.system; only module-reach or _private chains need the no-task refusal. Test: split into reach (2) and unlisted (1); rerun test_guard, test_guard_read_modes, test_guard_overrefusal.
- 2026-11-27T08:24:03Z lane pilot: changes needed: intent, adversary, edge, operator with no fix round run (the lane holds uncommitted work before the fix session (plugin/lib/fmguard.py): the fix commit would take it); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-27T09:15:37Z lane pilot: reviewed at 483b5fb83427, changes needed: waiting for the builder's next commit
- 2026-11-27T09:56:10Z blocked: Evidence red: sampo task evidence --step 1 over the affected set (179 tests) fails in 25 classes. Four are the known pre-existing test_guard.LaneAutoFocus failures. The others are test_builder.Brief (2, fm-builder brief text) and test_lane_flow.LiveFlow (pilot never starts, audits empty, lane does not close in 240 s); the rest are not yet read. The guard fix (fmguard.py, test_guard.py) is uncommitted in the lane and passes the criterion test. Unresolved: whether the LiveFlow pilot failures come from the new unbriefed refusal of read-only scripts that use dynamic lookups or sys.modules. A start-tree comparison was refused by the Sampo guard (TMPDIR/state hook), so it has not run. Needs: a start-tree run of test_lane_flow and test_builder, and the full failing list (sampo task show T-7231 --full).
- 2026-11-27T20:53:25Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (the fix session made no commit (it changed nothing): T-7231 fix round 1 made no edits: the lane has no active task, and every write is refused until one is focused. I have no shell, so I couldn't run `sampo focus T-7231
- 2026-11-27T21:50:19Z lane pilot: tip moved during review (lane was at 755d54b504a1, now 06fe247c161b); nothing accepted, rerun the pilot
- 2026-12-03T15:00:35Z unblocked
- 2026-12-03T15:00:40Z lane removed: ~/.claude/foreman.lanes/T-6626 (branch foreman/T-6626 kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6343 [SECURITY S, active, 2 steps] Sampo's own python -c helpers run without -I from the user's repo cwd, so a json.py or os-adjacent module in an untrusted cloned rep…
- research T-0344-review: Verdict: changes needed.** I had no shell, so these are traced by reading `plugin/lib/fmguard.py` and the tests. I did not run any command. [stal…
- T-4906 [SECURITY M, done, 3 steps] SECURITY: the Ward's interpreter check names Sampo writers from a hand list… — lesson: A guard index that follows bound import names m…
- decision 2026-10-31: Long tier l001's foreman 0/6 is an exam defect, not a score: hidden checks need private names the goal never states (fmwatch._shown, fmlong.KILL_T) …
