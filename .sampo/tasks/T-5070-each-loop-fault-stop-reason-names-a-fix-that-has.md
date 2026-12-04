---
id: T-5070
type: FEATURE
tier: S
status: done
priority: normal
scope: [plugin/tests/test_stop_fixes.py, plugin/lib/sampo/localruns.py]
depends_on: [T-5017]
source: user
created: 2026-11-19T05:02:09Z
updated: 2026-11-30T19:23:07Z
parent: T-4313
big_key: c3
big_sig: 5d1a43f4
harness_plan: big
builder_model: haiku
base: 2da332f03226f3dabf3baadd88f3dd939047951a
base_tree: ed317f39124c4dd158fcb9e87c6e2193b95268b5
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-25T15:19:46Z
plan0_scope: [plugin/tests/test_stop_fixes.py]
review_tree: 6278a089da81
recoveries: [run_unfinished@2026-11-30T04:19:25Z, run_unfinished@2026-11-30T16:39:41Z]
resume_model: sonnet
ptier: small
ptier_why: claimed S
verified: strong
pilot_for: tip:e371dbe01e0c69952742462b7760c3930e6e8cef
deferred_to: T-8978
deferred_tree: 6278a089da81
reviewed_tip: 92c00252c14f1cddc5b95d9ad888b497b7da2aae
accepted_tip: 92c00252c14f1cddc5b95d9ad888b497b7da2aae
accepted_at: 1796061837.7
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: tip:e371dbe01e0c69952742462b7760c3930e6e8cef
pilot_done_tip: e371dbe01e0c69952742462b7760c3930e6e8cef
pilot_done_at: 2026-11-30T18:03:58Z
builder_returned: 2026-11-30T18:08:25Z
returned_tip: 92c00252c14f1cddc5b95d9ad888b497b7da2aae
lane_stop: merged 2026-11-30T18:59:36Z
---
# Each loop-fault stop reason names a fix that has a test
## Raw request
> Child c3 of T-4313 (The reasoning layer is the default and it works): Each loop-fault stop reason names a fix that has a test
## Interpretation
T-4313's Design, the interfaces this child touches:
- none names its files: read T-4313's Design
## Assumptions (confidence)
## Acceptance criteria
- [x] every loop entry in localruns.STOP_FIXES names a test module that exists and an unknown reason is listed unclassified — verify with `python3 plugin/tests/run.py test_stop_fixes`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] write test_stop_fixes reading localruns.STOP_FIXES; add a failing case for the deadline stop that has no guard yet
## Resume here
<!-- auto -->
- 2026-11-25T15:59:22Z steps 1/1 done
- git: foreman/T-5070; 2 uncommitted: plugin/lib/sampo/localruns.py, plugin/tests/test_stop_fixes.py
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_stop_fixes 2>&1 | tail -40` → ✗ exit 1 · Ran 5 tests in 24.0s (2 jobs, 16 at a time; slowest: LoopFixesNameATest 0s, UnknownStopIsUnclassified 0s; cpu 21.2 s) / FAILED (1 classes: test_stop_fixes.LoopFixesNameATest) [ran] [tree cc1340b233de] [world c30dcdb9a4] (2026-11-25T15:21:09Z)
- (ac 1) `python3 plugin/tests/run.py test_stop_fixes test_localruns test_code_loop_break 2>&1 | tail -25` → exit 0 · Ran 114 tests in 58.8s (56 jobs, 16 at a time; slowest: ForcedEdit.test_forced_edit_a_routine_the_do_tool_runs_counts_as_a_look_against_the_budget 7s, Carry.test_carry_it_is_bounded_and_the_oldest_facts_go_first 4s, ForcedEdit.test_forced_edit_after_the_explore_budget_the_turn_is_an_edit_and_exploration_is_withheld 4s; cpu 112.6 s; waited 34 s of 59 s wall for a slot (59%), 362 s summed over jobs) / OK [ran] [tree bfd58c9ccc32] [world c30dcdb9a4] (2026-11-25T15:22:17Z)
- (step 1) `python3 plugin/tests/run.py test_stop_fixes test_localruns test_code_loop_break 2>&1 | tail -25` → exit 0 · Ran 114 tests in 58.8s (56 jobs, 16 at a time; slowest: ForcedEdit.test_forced_edit_a_routine_the_do_tool_runs_counts_as_a_look_against_the_budget 7s, Carry.test_carry_it_is_bounded_and_the_oldest_facts_go_first 4s, ForcedEdit.test_forced_edit_after_the_explore_budget_the_turn_is_an_edit_and_exploration_is_withheld 4s; cpu 112.6 s; waited 34 s of 59 s wall for a slot (59%), 362 s summed over jobs) / OK [ran] [tree bfd58c9ccc32] [world c30dcdb9a4] (2026-11-25T15:22:17Z)
- (step 1) `python3 plugin/tests/run.py test_stop_fixes test_localruns test_code_loop_break` → exit 0 · Ran 0 tests in 13.9s (0 jobs, 16 at a time; slowest: ; cpu 12.2 s); 114 more green in the cache / OK [ran] [tree bfd58c9ccc32] [world c30dcdb9a4] (2026-11-25T15:22:35Z)
- (audit adversary) `sampo:fm-reviewer a6f0dd8338db0ad83` → approve with nits, 0 findings [tree bfd58c9ccc32] (2026-11-25T15:26:29Z)
- (step 1) `python3 plugin/tests/run.py test_stop_fixes test_localruns` → exit 0 · Ran 0 tests in 17.4s (0 jobs, 16 at a time; slowest: ; cpu 12.0 s); 86 more green in the cache / OK [ran] [tree 09196541cec6] [world c30dcdb9a4] (2026-11-25T15:29:42Z)
- (audit intent) `fm-reviewer subagent (Haiku), intent lens` → 3 findings fixed: guard check now requires each --flag the fix names in its guard module; turns-used names test_code_restart.py too; unknown stop asserted in the rendered report. STOP_FIXES criterion name kept as RULES (stale name; verify command passes) [tree 09196541cec6] (2026-11-25T15:29:57Z)
- (audit adversary) `fm-reviewer subagent (Haiku), adversary lens` → static fix strings only; classifier patterns and fallback unchanged; no untrusted text in the new strings: ok [tree 09196541cec6] (2026-11-25T15:29:58Z)
- (step 1) `sampo check: fm doctor; python3 plugin/tests/e2e/roundtrip.py; python3 plugin/tests/bench_hooks.py --runs 20; claude plugin test mods/foreman-ui; python3 plugin/tests/run.py; fm replay; python3 -I plugin/lib/sampo/workflowlint.py` → ✗ exit 1 · 2 of 7 failed: test_backlog.Extras, test_bench_hooks.HotPathImports, test_builder.Brief, test_close_fields_trailer.ContractAsksForTrailers, test_close_one_view.Guard, test_context_tax.ContextTax, test_firewall.OutlineFirst, test_gate_ledger.GateLedger, test_guard.DataPythonAfter, test_guard.LaneAutoFocus, test_lane_brief.AlreadyTrue.test_a_mixed_list_briefs_only_the_red_criteria, test_lane_flow.LiveFlow.test_clean_return_reviews_lands_closes, test_lane_flow.LiveFlow.test_findings_stop_flow, test_lane_flow.LiveFlow.test_gated_project_unchanged, test_lanepilot.PilotHaiku.test_a_busy_l [ran] [tree 09196541cec6] [world c30dcdb9a4] (2026-11-25T17:05:46Z)
- (step 1) `python3 plugin/tests/run.py test_stop_fixes` → exit 0 · Ran 0 tests in 32.4s (0 jobs, 16 at a time; slowest: ; cpu 13.1 s); 7 more green in the cache / OK [ran] [tree 09196541cec6] [world c30dcdb9a4] (2026-11-30T16:41:43Z)
- (ac 1) `python3 plugin/tests/run.py test_stop_fixes` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T16:41:43Z [ran] [tree 09196541cec6] [world c30dcdb9a4] (2026-11-30T17:18:06Z)
- (audit self) `test_stop_fixes 7/7 OK; test_localruns 79/79 OK (rerun, no cache); test_code_loop_break 30/30 OK; test_code_restart 4/4 OK. Guards named in the fix texts exist and exercise each named --flag.` → no findings [tree 09196541cec6] (2026-11-30T17:18:06Z)
- (audit self) `test_stop_fixes 7/7 OK; test_localruns 79/79 OK (rerun, no cache); test_code_loop_break 30/30 OK; test_code_restart 4/4 OK. Guards named in the fix texts exist and exercise each named --flag.` → no findings [tree 09196541cec6] (2026-11-30T17:18:31Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 6d8e85d3a934] (2026-11-30T18:01:52Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 6d8e85d3a934] (2026-11-30T18:01:53Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 6278a089da81] (2026-11-30T18:03:49Z)
- (audit intent) `fm audit run (findings deferred to T-8978)` → ok [tree 6278a089da81] (2026-11-30T18:03:49Z)
- (audit adversary) `fm audit run (findings deferred to T-8978)` → ok [tree 6278a089da81] (2026-11-30T18:03:51Z)
- (ac 1) `python3 plugin/tests/run.py test_stop_fixes` → exit 0 · Ran 9 tests in 24.9s (2 jobs, 16 at a time; slowest: LoopFixesNameATest 0s, UnknownStopIsUnclassified 0s; cpu 22.7 s) / OK [ran] [tree 6278a089da81fd324b595306093ace91a0f784a3] [world c30dcdb9a4] (2026-11-30T18:08:52Z)
## Log
- 2026-11-19T05:02:09Z created
- 2026-11-19T05:02:16Z set depends_on=['T-5017']
- 2026-11-25T15:19:34Z lane: ~/.claude/foreman.lanes/T-5070 on foreman/T-5070
- 2026-11-25T15:19:46Z focused
- 2026-11-25T15:19:46Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-25T15:19:51Z focused
- 2026-11-25T15:21:13Z set scope=['plugin/tests/test_stop_fixes.py', 'plugin/lib/sampo/localruns.py']
- 2026-11-25T15:21:13Z scope widened to plugin/lib/sampo/localruns.py: the loop-fault fix texts live in RULES there (the brief's localruns.STOP_FIXES is RULES), and each must name its guard test module
- 2026-11-25T18:16:13Z blocked: criterion 1 passes (python3 plugin/tests/run.py test_stop_fixes: OK), but the close gate exits 1 on the base, not on this change: 39 test classes and the fm doctor steer check fail identically on a clean HEAD export (per-module comparison, log ~/.cache/claude-ops/T-5070-compare.txt). Closing needs the base suite green; captured as T-6486. The change is uncommitted on lane branch foreman/T-5070 (localruns.py + test_stop_fixes.py).
- 2026-11-30T04:00:12Z reopened: its dependencies are closed
- 2026-11-30T17:18:40Z affected tests waived: the affected set is 71 test files and this machine is overloaded (load ~85): a sampo run lane's train runs the full gates at merge, so they cover this tree; the four modules above pass here
- 2026-11-30T17:18:45Z done
- 2026-11-30T17:18:58Z committed e371dbe01e (1 file)
- 2026-11-30T18:08:25Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T18:59:36Z merged foreman/T-5070 in merge train
- 2026-11-30T19:23:07Z lane removed: ~/.claude/foreman.lanes/T-5070
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5069 [FEATURE S, active, 1 steps] Pick the thinking arm from the local-runs A/B rows
- T-5072 [FIX M, planned, 1 steps] A stop at the deadline keeps the green step
- T-5071 [FEATURE M, planned, 1 steps] A local model's default arm falls back to the A/B pick
- decision 2026-11-03: [cites: user steer: read SAMPO.md (RENAME, NOW)] [check: python3 plugin/tests/run.py test_rename_scan] Rename Foreman to Sampo per SAMPO.md: aliases…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
## Files touched
- plugin/lib/sampo/localruns.py
- plugin/tests/test_stop_fixes.py
