---
id: T-6343
type: SECURITY
tier: S
status: active
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-25T09:06:58Z
updated: 2026-12-03T20:37:23Z
asked: derived
builder_model: haiku
base: 2b73589b7ccded85c4ea91da2528b7c7fd872afa
base_tree: 07c8d01cc3c5d2ca76849f8987e1eecd9c4ed7c3
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-25T09:26:50Z
plan0_scope: []
pilot_for: 2026-11-29T18:02:37Z
review_tree: e8f3b478dd6a
pilot_tip: 357753204b85812760536e0754d4e593179f1bd7
pilot_code: f763ae50c11c
pilot_ok: [adversary:357753204b85812760536e0754d4e593179f1bd7, edge:357753204b85812760536e0754d4e593179f1bd7]
pilot_done_at: 2026-11-29T18:22:12Z
pilot_exc_tip: 357753204b85812760536e0754d4e593179f1bd7
pilot_exc_tries: 1
pilot_started: 1795974916
resolves: [changes_asked@2026-11-27T02:38:50Z, uncommitted@2026-11-27T03:36:37Z, changes_asked@2026-11-29T17:55:18Z]
pilot_reason: reviewed at 357753204b85, changes needed: waiting for the builder's next commit
deferred_to: T-7523
deferred_tree: d1440f1abb62
run_kept: ~/.claude/foreman/.claude/worktrees/agent-a63421468a355fa1b
resume_why: the lane pilot left it at 'changes needed: waiting for the builder's next commit'; open findings: (intent): MEDIUM plugin/lib/sampo/pilotsig.py:233 The `-m sampo.pilotsig` spawns at pilotsig.py:233 and :750 still run without -I from cwd=_cwd(p), the main checkout, so / (intent): MEDIUM plugin/tests/test_security.py:33 The request names three exempt sites (prove.py, relproof.py, infra.py), but EXEMPT lists ten functions, so train.py reex / +27 more findings (sampo task show T-6343); the pilot's findings: reviewed at 357753204b85, changes needed: waiting for the builder's next commit
ptier: risky
ptier_why: SECURITY; sensitive: install.sh, plugin/tests/test_security.py
lane_branch: worktree-wf_26d65610-899-102
pilot_inputs: 57d9d86ed2134a09a86f324f7d8f2dddbd6129f4e35d136474dec1f4feee1d27
pilot_exc_code: f763ae50c11c
pilot_exc_at: 2026-11-29T18:22:12Z
changes_asked: lane-pilot
changes_asked_at: 2026-11-29T18:11:50Z
changes_asked_tree: e8f3b478dd6a
resolve_reported: cap
pilot_done_for: 2026-11-29T18:02:37Z
pilot_done_tip: 357753204b85812760536e0754d4e593179f1bd7
pilot_outcome: exception
parked_tip: 6588c764c99c848e4d58b5d9dc3cecaa8118e139
parked_for: T-9727
builder: 2026-12-03T05:47:15Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane: ~/.claude/foreman/.claude/worktrees/wf_26d65610-899-102
lane_started: 2026-12-03T07:20:54Z
dead_ask_said: da77fed6a3ae3eec2442618ec6ddb48b5b9925ed
reviewed_tip: 5e5c364a0f6fa9c51ae8a6cbd9f12ccf57d93326
accepted_tip: 5e5c364a0f6fa9c51ae8a6cbd9f12ccf57d93326
accepted_at: 1796330244.0
---
# Sampo's own python -c helpers run without -I from the user's repo cwd, so a json.py or os-adjacent module in an untrusted cloned repo shadows the stdlib (sys.path is [lib, cwd, stdlib]): fleet.py:145, cpu.py:446, core.py:1708, risk.py:651, doctor.py:2177, louhi.py:4090, racemetrics.py:46; add -I and cwd=/ to each, and a test that fails for any new sys.executable -c spawn without -I (prove.py, relproof.py and infra.py run the repo's code by design and are listed as exempt)
## Raw request
> Sampo's own python -c helpers run without -I from the user's repo cwd, so a json.py or os-adjacent module in an untrusted cloned repo shadows the stdlib (sys.path is [lib, cwd, stdlib]): fleet.py:145, cpu.py:446, core.py:1708, risk.py:651, doctor.py:2177, louhi.py:4090, racemetrics.py:46; add -I and cwd=/ to each, and a test that fails for any new sys.executable -c spawn without -I (prove.py, relproof.py and infra.py run the repo's code by design and are listed as exempt)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] every Sampo python -c helper spawn passes -I (exempt list named), and a planted json.py in the cwd is not imported by the fleet refresh child — verify with `python3 plugin/tests/run.py test_security -k IsolatedHelpers`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: IsolatedHelpers red on trunk (source scan of sys.executable -c call sites, plus one planted-module run of fleet's refresh)
2. [x] -I and cwd=os.sep on the seven sites; exempt list with a reason each
## Resume here
<!-- auto -->
- 2026-11-29T18:01:43Z steps 2/2 done
- git: worktree-agent-a63421468a355fa1b; 2 uncommitted: plugin/lib/sampo/py.py, plugin/tests/test_security.py
- failures met: sampo: refused: t-0 is a builder's task: the main thread reviews, merges and closes it (s…
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_security -k IsolatedHelpers` → ✗ exit 1 · Ran 2 tests in 20.5s (1 jobs, 16 at a time; slowest: IsolatedHelpers 7s; cpu 11.5 s) / FAILED (1 classes: test_security.IsolatedHelpers) [ran] [tree b3193308e904] [world c30dcdb9a4] (2026-11-25T09:31:21Z)
- (ac 1) `python3 plugin/tests/run.py test_security -k IsolatedHelpers` → ✗ exit 1 · Ran 2 tests in 32.1s (1 jobs, 16 at a time; slowest: IsolatedHelpers 9s; cpu 8.0 s; waited 14 s of 32 s wall for a slot (44%), 14 s summed over jobs) / FAILED (1 classes: test_security.IsolatedHelpers) [ran] [tree b3193308e904] [world c30dcdb9a4] (2026-11-25T09:31:57Z)
- (ac 1) `python3 plugin/tests/run.py test_security -k IsolatedHelpers` → ✗ exit 1 · Ran 2 tests in 17.1s (1 jobs, 16 at a time; slowest: IsolatedHelpers 8s; cpu 8.0 s) / FAILED (1 classes: test_security.IsolatedHelpers) [ran] [tree f909ff068ba0] [world c30dcdb9a4] (2026-11-25T09:32:23Z)
- (step 2) `python3 plugin/tests/run.py test_security -k IsolatedHelpers` → exit 0 · Ran 2 tests in 11.3s (1 jobs, 16 at a time; slowest: IsolatedHelpers 9s; cpu 8.3 s) / OK [ran] [tree cf9d02f25a93] [world c30dcdb9a4] (2026-11-25T09:34:24Z)
- (step 2) `python3 plugin/tests/run.py test_security -k IsolatedHelpers` → exit 0 · Ran 2 tests in 8.9s (1 jobs, 16 at a time; slowest: IsolatedHelpers 7s; cpu 7.9 s) / OK [ran] [tree f7edad0adbad] [world c30dcdb9a4] (2026-11-25T09:43:11Z)
- (step 2) `python3 plugin/tests/run.py test_security test_fleet_focus test_race test_cpu test_risk test_louhi_loop test_migrate test_run_cpu test_racemetrics test_cpu_idle` → exit 0 · Ran 120 tests in 57.4s (82 jobs, 16 at a time; slowest: ExpressLand 11s, IsolatedHelpers 8s, FleetFocus 5s; cpu 106.1 s; waited 18 s of 57 s wall for a slot (31%), 185 s summed over jobs); 123 more green in the cache / OK [ran] [tree f7edad0adbad] [world c30dcdb9a4] (2026-11-25T09:45:32Z)
- `python3 plugin/tests/run.py test_security -k IsolatedHelpers` → ✗ exit 1 · Ran 2 tests in 21.8s (2 jobs, 16 at a time; slowest: IsolatedHelpers.test_every_c_spawn_passes_I_or_is_exempt 7s, IsolatedHelpers.test_fleet_refresh_child_does_not_import_a_planted_json 0s; cpu 12.8 s) / FAILED (2 classes: test_security.IsolatedHelpers.test_every_c_spawn_passes_I_or_is_exempt, test_security.IsolatedHelpers.test_fleet_refresh_child_does_not_import_a_planted_json) (start tree + this task's tests) [ran] [tree f7edad0adbad] [world c30dcdb9a4] (2026-11-25T09:46:09Z)
- `python3 plugin/tests/run.py test_security -k IsolatedHelpers` → exit 0 · Ran 2 tests in 8.7s (2 jobs, 16 at a time; slowest: IsolatedHelpers.test_every_c_spawn_passes_I_or_is_exempt 7s, IsolatedHelpers.test_fleet_refresh_child_does_not_import_a_planted_json 0s; cpu 8.2 s) / OK [ran] [tree f7edad0adbad] [world c30dcdb9a4] (2026-11-25T09:46:09Z)
- (ac 1) `python3 plugin/tests/run.py test_security -k IsolatedHelpers` → exit 0 · Ran 2 tests in 18.3s (2 jobs, 16 at a time; slowest: IsolatedHelpers.test_every_c_spawn_passes_I_or_is_exempt 8s, IsolatedHelpers.test_fleet_refresh_child_does_not_import_a_planted_json 0s; cpu 8.6 s; waited 9 s of 18 s wall for a slot (48%), 9 s summed over jobs) / OK [ran] [tree 183ae0ecb90d] [world c30dcdb9a4] (2026-11-25T09:47:24Z)
- (step 2) `python3 plugin/tests/run.py test_security test_fleet_focus test_race test_cpu test_risk test_louhi_loop test_migrate test_run_cpu test_racemetrics test_cpu_idle` → exit 0 · Ran 151 tests in 80.9s (85 jobs, 16 at a time; slowest: ExpressLand 19s, IsolatedHelpers.test_every_c_spawn_passes_I_or_is_exempt 9s, Race 7s; cpu 108.6 s; waited 45 s of 81 s wall for a slot (56%), 408 s summed over jobs); 92 more green in the cache / OK [ran] [tree 183ae0ecb90d] [world c30dcdb9a4] (2026-11-25T09:48:54Z)
- `python3 plugin/tests/run.py test_security -k IsolatedHelpers` → ✗ exit 1 · Ran 2 tests in 21.8s (2 jobs, 16 at a time; slowest: IsolatedHelpers.test_every_c_spawn_passes_I_or_is_exempt 8s, IsolatedHelpers.test_fleet_refresh_child_does_not_import_a_planted_json 0s; cpu 12.3 s) / FAILED (2 classes: test_security.IsolatedHelpers.test_every_c_spawn_passes_I_or_is_exempt, test_security.IsolatedHelpers.test_fleet_refresh_child_does_not_import_a_planted_json) (start tree + this task's tests) [ran] [tree 5e22c8fb7a04] [world c30dcdb9a4] (2026-11-25T09:50:10Z)
- `python3 plugin/tests/run.py test_security -k IsolatedHelpers` → exit 0 · Ran 2 tests in 8.9s (2 jobs, 16 at a time; slowest: IsolatedHelpers.test_every_c_spawn_passes_I_or_is_exempt 8s, IsolatedHelpers.test_fleet_refresh_child_does_not_import_a_planted_json 0s; cpu 7.9 s) / OK [ran] [tree 5e22c8fb7a04] [world c30dcdb9a4] (2026-11-25T09:50:10Z)
- (step 1) `python3 plugin/tests/run.py test_security -k IsolatedHelpers` → exit 0 · Ran 2 tests in 9.1s (2 jobs, 16 at a time; slowest: IsolatedHelpers.test_every_c_spawn_passes_I_or_is_exempt 8s, IsolatedHelpers.test_fleet_refresh_child_does_not_import_a_planted_json 0s; cpu 8.0 s) / OK [ran] [tree 5e22c8fb7a04] [world c30dcdb9a4] (2026-11-25T09:50:25Z)
- (step 3) `python3 plugin/tests/run.py test_lanepilot test_exam test_security test_racemetrics test_cpu_idle` → ✗ exit 1 · Ran 26 tests in 49.5s (25 jobs, 16 at a time; slowest: ExpressLand 15s, FindCli.test_exam_finders_arm_runs_fm_find 6s, PilotHaiku.test_the_result_names_the_model_and_the_model_that_answered_each_lens 2s; cpu 57.0 s; waited 10 s of 49 s wall for a slot (20%), 54 s summed over jobs); 683 more green in the cache / FAILED (2 classes: test_lanepilot.PilotHaiku.test_a_busy_ledger_on_the_escalation_or_the_lens_log_still_runs_the_sonnet_run, test_lanepilot.PilotHaiku.test_a_busy_lock_costs_no_wait_between_two_paid_runs) [ran] [tree 8aa1ef9c8fa5] [world c30dcdb9a4] (2026-11-25T09:57:10Z)
- (step 4) `python3 plugin/tests/run.py test_security test_racemetrics test_cpu_idle test_exam` → exit 0 · Ran 11 tests in 55.9s (10 jobs, 16 at a time; slowest: ExpressLand 13s, FindCli.test_exam_finders_arm_runs_fm_find 5s, DiffGates 1s; cpu 41.9 s; waited 28 s of 56 s wall for a slot (51%), 71 s summed over jobs); 299 more green in the cache / OK [ran] [tree 8aa1ef9c8fa5] [world c30dcdb9a4] (2026-11-25T09:59:05Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 8aa1ef9c8fa5] (2026-11-25T10:04:18Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 8aa1ef9c8fa5] (2026-11-25T10:04:19Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 8aa1ef9c8fa5] (2026-11-25T10:04:20Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 468b00aeb3da] (2026-11-25T10:11:22Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 468b00aeb3da] (2026-11-25T10:11:23Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 468b00aeb3da] (2026-11-25T10:11:23Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 468b00aeb3da] (2026-11-25T12:33:55Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree 468b00aeb3da] (2026-11-25T12:33:55Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 468b00aeb3da] (2026-11-25T12:33:56Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree f649c71d053f] (2026-11-25T12:40:29Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree f649c71d053f] (2026-11-25T12:40:29Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree f649c71d053f] (2026-11-25T12:40:29Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree f649c71d053f] (2026-11-25T19:59:31Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree f649c71d053f] (2026-11-25T19:59:32Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree f649c71d053f] (2026-11-25T19:59:32Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 83e48857fe2a] (2026-11-25T20:05:08Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 83e48857fe2a] (2026-11-25T21:24:47Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 8d4bbb1637c5] (2026-11-25T21:29:06Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 8d4bbb1637c5] (2026-11-25T21:29:06Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 8d4bbb1637c5] (2026-11-26T22:56:54Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 8d4bbb1637c5] (2026-11-26T22:56:54Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree b8fcb6cf91eb] (2026-11-27T02:13:31Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree a975173df15d] (2026-11-27T02:21:19Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree a975173df15d] (2026-11-27T02:21:20Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 1d70b28775b6] (2026-11-27T02:53:14Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 1d70b28775b6] (2026-11-27T02:53:32Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 996e96d299b3] (2026-11-27T02:58:05Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 996e96d299b3] (2026-11-27T02:58:05Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 996e96d299b3] (2026-11-27T02:58:06Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 996e96d299b3] (2026-11-27T02:58:06Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 1314cbb1c8e7] (2026-11-27T03:45:39Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 1314cbb1c8e7] (2026-11-27T03:45:39Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 1314cbb1c8e7] (2026-11-27T03:45:39Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree aafadf30a5d3] (2026-11-27T03:54:09Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree aafadf30a5d3] (2026-11-27T03:54:09Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 484f8e725d51] (2026-11-27T06:06:48Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 484f8e725d51] (2026-11-27T06:06:49Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 484f8e725d51] (2026-11-27T08:42:47Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 484f8e725d51] (2026-11-27T08:42:47Z)
- (audit intent) `fm audit run (findings deferred to T-7315)` → ok [tree 484f8e725d51] (2026-11-27T10:52:06Z)
- (audit edge) `fm audit run (findings deferred to T-7315)` → ok [tree 484f8e725d51] (2026-11-27T10:52:07Z)
- (audit maintainer) `fm audit run (findings deferred to T-7315)` → ok [tree 484f8e725d51] (2026-11-27T10:52:07Z)
- (audit intent) `fm audit run (findings deferred to T-7315)` → ok [tree 484f8e725d51] (2026-11-27T13:17:32Z)
- (audit edge) `fm audit run (findings deferred to T-7315)` → ok [tree 484f8e725d51] (2026-11-27T13:17:32Z)
- (audit maintainer) `fm audit run (findings deferred to T-7315)` → ok [tree 484f8e725d51] (2026-11-27T13:17:33Z)
- (audit intent) `fm audit run (findings deferred to T-7315)` → ok [tree 484f8e725d51] (2026-11-27T14:22:01Z)
- (audit edge) `fm audit run (findings deferred to T-7315)` → ok [tree 484f8e725d51] (2026-11-27T14:22:01Z)
- (audit maintainer) `fm audit run (findings deferred to T-7315)` → ok [tree 484f8e725d51] (2026-11-27T14:22:01Z)
- (audit intent) `fm audit run (findings deferred to T-7315)` → ok [tree 484f8e725d51] (2026-11-27T14:28:03Z)
- (audit edge) `fm audit run (findings deferred to T-7315)` → ok [tree 484f8e725d51] (2026-11-27T14:28:03Z)
- (audit maintainer) `fm audit run (findings deferred to T-7315)` → ok [tree 484f8e725d51] (2026-11-27T14:28:04Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 484f8e725d51] (2026-11-27T16:26:13Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 484f8e725d51] (2026-11-27T16:26:13Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 484f8e725d51] (2026-11-27T16:26:13Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_security -k IsolatedHelpers 2>&1 | tail -60` → ✗ exit 1 · Ran 9 tests in 18.9s (9 jobs, 8 at a time; slowest: IsolatedHelpers.test_every_c_spawn_passes_I_or_is_exempt 12s, IsolatedHelpers.test_each_named_spawn_runs_from_its_pinned_cwd 1s, IsolatedHelpers.test_fleet_refresh_child_does_not_import_a_planted_json 1s; cpu 18.1 s) / FAILED (1 classes: test_security.IsolatedHelpers.test_scan_sees_aliases_valued_options_and_module_spawns) [ran] [tree 484f8e725d51] [world c30dcdb9a4] (2026-11-27T19:26:43Z)
- (step 1) `python3 plugin/tests/run.py test_security -k IsolatedHelpers` → exit 0 · Ran 9 tests in 37.7s (9 jobs, 8 at a time; slowest: IsolatedHelpers.test_every_c_spawn_passes_I_or_is_exempt 34s, IsolatedHelpers.test_each_named_spawn_runs_from_its_pinned_cwd 2s, IsolatedHelpers.test_fleet_refresh_child_does_not_import_a_planted_json 1s; cpu 20.6 s) / OK [ran] [tree 2a44e2387346] [world c30dcdb9a4] (2026-11-27T19:36:07Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 2a44e2387346] (2026-11-27T19:57:32Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 2a44e2387346] (2026-11-27T19:57:33Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_security -k IsolatedHelpers 2>&1 | tail -60` → exit 0 · Ran 10 tests in 24.9s (10 jobs, 16 at a time; slowest: IsolatedHelpers.test_every_c_spawn_passes_I_or_is_exempt 18s, IsolatedHelpers.test_each_named_spawn_runs_from_its_pinned_cwd 1s, IsolatedHelpers.test_fleet_refresh_child_does_not_import_a_planted_json 0s; cpu 23.8 s; waited 8 s of 25 s wall for a slot (30%), 27 s summed over jobs) / OK [ran] [tree 20c87626144b] [world c30dcdb9a4] (2026-11-27T22:48:44Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 20c87626144b] (2026-11-27T22:52:06Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 20c87626144b] (2026-11-27T22:52:06Z)
- (audit intent) `sampo:fm-reviewer ac5954bdc14465eda` → approve with nits, 1 finding [tree 20c87626144b] (2026-11-27T22:52:39Z)
- (audit adversary) `sampo:fm-reviewer ac5954bdc14465eda` → approve with nits, 0 findings [tree 20c87626144b] (2026-11-27T22:52:39Z)
- (audit edge) `sampo:fm-reviewer ac5954bdc14465eda` → approve with nits, 1 finding [tree 20c87626144b] (2026-11-27T22:52:39Z)
- (audit operator) `sampo:fm-reviewer ac5954bdc14465eda` → approve with nits, 0 findings [tree 20c87626144b] (2026-11-27T22:52:39Z)
- (audit maintainer) `sampo:fm-reviewer ac5954bdc14465eda` → approve with nits, 1 finding [tree 20c87626144b] (2026-11-27T22:52:39Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 27aa5abc5538] (2026-11-28T00:05:03Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 27aa5abc5538] (2026-11-28T00:05:03Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 27aa5abc5538] (2026-11-28T00:05:03Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree d1440f1abb62] (2026-11-28T00:11:13Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree d1440f1abb62] (2026-11-28T00:11:14Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree d1440f1abb62] (2026-11-28T00:11:14Z)
- (audit intent) `fm audit run (findings deferred to T-7523)` → ok [tree d1440f1abb62] (2026-11-28T00:11:15Z)
- (audit maintainer) `fm audit run (findings deferred to T-7523)` → ok [tree d1440f1abb62] (2026-11-28T00:11:18Z)
- (ac 1) `python3 plugin/tests/run.py test_security -k IsolatedHelpers` → ✗ exit 1 · Ran 7 tests in 65.1s (7 jobs, 16 at a time; slowest: IsolatedHelpers.test_every_c_spawn_passes_I_or_is_exempt 22s, IsolatedHelpers.test_refresh_child_does_not_import_a_planted_json 1s, IsolatedHelpers.test_each_named_spawn_runs_from_its_pinned_cwd 1s; cpu 26.1 s; waited 16 s of 65 s wall for a slot (25%), 84 s summed over jobs) / FAILED (2 classes: test_security.IsolatedHelpers.test_every_c_spawn_passes_I_or_is_exempt, test_security.IsolatedHelpers.test_each_named_spawn_runs_from_its_pinned_cwd) [ran] [tree 4a59ce542fd2] [world c30dcdb9a4] (2026-11-29T17:14:21Z)
- (ac 1) `python3 plugin/tests/run.py test_security -k IsolatedHelpers` → exit 0 · Ran 7 tests in 25.2s (7 jobs, 16 at a time; slowest: IsolatedHelpers.test_every_c_spawn_passes_I_or_is_exempt 22s, IsolatedHelpers.test_refresh_child_does_not_import_a_planted_json 1s, IsolatedHelpers.test_each_named_spawn_runs_from_its_pinned_cwd 1s; cpu 22.0 s; waited 16 s of 25 s wall for a slot (62%), 37 s summed over jobs) / OK [ran] [tree de3ef63a8318] [world c30dcdb9a4] (2026-11-29T17:15:22Z)
- (ac 1) `python3 plugin/tests/run.py test_security -k IsolatedHelpers` → exit 0 · Ran 7 tests in 32.0s (7 jobs, 16 at a time; slowest: IsolatedHelpers.test_every_c_spawn_passes_I_or_is_exempt 21s, IsolatedHelpers.test_refresh_child_does_not_import_a_planted_json 1s, IsolatedHelpers.test_each_named_spawn_runs_from_its_pinned_cwd 1s; cpu 22.1 s; waited 18 s of 32 s wall for a slot (56%), 55 s summed over jobs) / OK [ran] [tree 328b03b6ae3b] [world c30dcdb9a4] (2026-11-29T17:20:24Z)
- (ac 1) `python3 plugin/tests/run.py test_security -k IsolatedHelpers` → exit 0 · Ran 7 tests in 23.0s (7 jobs, 16 at a time; slowest: IsolatedHelpers.test_every_c_spawn_passes_I_or_is_exempt 21s, IsolatedHelpers.test_each_named_spawn_runs_from_its_pinned_cwd 1s, IsolatedHelpers.test_refresh_child_does_not_import_a_planted_json 1s; cpu 22.1 s; waited 14 s of 23 s wall for a slot (61%), 61 s summed over jobs) / OK [ran] [tree 4ab39564426e] [world c30dcdb9a4] (2026-11-29T17:21:55Z)
- (ac 1) `python3 plugin/tests/run.py test_security -k IsolatedHelpers` → exit 0 · Ran 7 tests in 50.7s (7 jobs, 16 at a time; slowest: IsolatedHelpers.test_every_c_spawn_passes_I_or_is_exempt 29s, IsolatedHelpers.test_refresh_child_does_not_import_a_planted_json 1s, IsolatedHelpers.test_each_named_spawn_runs_from_its_pinned_cwd 1s; cpu 22.2 s; waited 20 s of 51 s wall for a slot (39%), 48 s summed over jobs) / OK [ran] [tree 4ab39564426e431eb3ea143c16f646536c2921bd] [world c30dcdb9a4] (2026-11-29T17:29:17Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 4ab39564426e] (2026-11-29T17:37:42Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 4ab39564426e] (2026-11-29T17:37:42Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 4ab39564426e] (2026-11-29T17:37:43Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree c7bfcedcb7e4] (2026-11-29T17:47:38Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree c7bfcedcb7e4] (2026-11-29T17:47:38Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 65dc12bd8dcc] (2026-11-29T18:09:45Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 65dc12bd8dcc] (2026-11-29T18:09:46Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree e8f3b478dd6a] (2026-11-29T18:14:18Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree e8f3b478dd6a] (2026-11-29T18:14:19Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree e8f3b478dd6a] (2026-11-29T18:16:29Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree e8f3b478dd6a] (2026-11-29T18:16:29Z)
- (ac 1) `python3 plugin/tests/run.py test_security -k IsolatedHelpers` → exit 0 · Ran 10 tests in 41.9s (10 jobs, 16 at a time; slowest: IsolatedHelpers.test_every_c_spawn_passes_I_or_is_exempt 20s, IsolatedHelpers.test_refresh_child_does_not_import_a_planted_json 1s, IsolatedHelpers.test_each_named_spawn_runs_from_its_pinned_cwd 1s; cpu 22.3 s; waited 20 s of 42 s wall for a slot (48%), 124 s summed over jobs) / OK [ran] [tree 4572ea1ba36d] [world c30dcdb9a4] (2026-11-29T18:49:59Z)
- (ac 1) `python3 plugin/tests/run.py test_security -k IsolatedHelpers` → ✗ exit 1 · run.py: no test matches test_security with -k IsolatedHelpers [ran] [world c30dcdb9a4] (2026-12-03T05:46:32Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_26d65610-899-102 && nice -n 15 python3 plugin/tests/run.py test_security -k IsolatedHelpers 2>&1 | tail -15` → exit 0 · Ran 11 tests in 29.3s (11 jobs, 16 at a time; slowest: IsolatedHelpers.test_every_c_spawn_passes_I_or_is_exempt 22s, IsolatedHelpers.test_refresh_child_does_not_import_a_planted_json 1s, IsolatedHelpers.test_each_named_spawn_runs_from_its_pinned_cwd 1s; cpu 23.7 s; waited 20 s of 29 s wall for a slot (69%), 166 s summed over jobs) / OK [ran] [tree 707a9f0255f8] [world c30dcdb9a4] (2026-12-03T13:17:53Z)
- (audit intent) `builder self-review at tip 9c5158cee2; lead check: trunk merged, criteria re-run in the lane` → python3 plugin/tests/run.py test_security -k IsolatedHelpers: 11 tests OK; every sys.executable -c/-m spawn in the named sites now -I with cwd=/ or module_argv [tree 707a9f0255f8] (2026-12-03T13:18:19Z)
- (audit adversary) `builder self-review at tip 9c5158cee2; lead check: trunk merged, criteria re-run in the lane` → adversary: read core.module_argv/detached_env, pilotsig/train spawns, py.find (abs PATH only, -I, cwd=/), install/uninstall -I; no shadowing path left; secfindings has no T-6343 section [tree 707a9f0255f8] (2026-12-03T13:18:19Z)
- (audit edge) `builder self-review at tip 9c5158cee2; lead check: trunk merged, criteria re-run in the lane` → edge: relative env paths made absolute in detached_env before cwd=/; relative PATH entries dropped in py.find (documented decision); 11 IsolatedHelpers tests OK [tree 707a9f0255f8] (2026-12-03T13:18:20Z)
- (audit intent) `builder self-review at tip 5e5c364a0f; lead check: trunk merged, criteria and repo-shape re-run in the lane` → python3 plugin/tests/run.py test_security -k IsolatedHelpers: 11 tests OK; test_docs test_left_out test_fast_equiv: 234 tests OK; every named sys.executable -c/-m spawn is -I with cwd=/ or module_argv [tree d853ad592506] (2026-12-03T20:37:13Z)
- (audit adversary) `builder self-review at tip 5e5c364a0f; lead check: trunk merged, criteria and repo-shape re-run in the lane` → adversary: read the diff of core.module_argv/detached_env, py.find (absolute PATH only, -I, cwd=/), train/pilotsig -m spawns, install.sh -I; no shadowing path left; no secfindings section for T-6343; no guard/ward code touched [tree d853ad592506] (2026-12-03T20:37:14Z)
- (audit edge) `builder self-review at tip 5e5c364a0f; lead check: trunk merged, criteria and repo-shape re-run in the lane` → edge: relative env paths made absolute before cwd=/; relative PATH entries dropped in py.find (documented); 11 IsolatedHelpers tests OK; repo-shape classes OK [tree d853ad592506] (2026-12-03T20:37:14Z)
## Log
- 2026-11-25T09:06:58Z created
- 2026-11-25T09:26:25Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6343.builder.md
- 2026-11-25T09:26:50Z focused
- 2026-11-25T09:26:50Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-25T09:48:55Z focused
- 2026-11-25T09:59:21Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-25T10:11:25Z lane pilot: changes needed: intent, adversary after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-25T12:36:04Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-25T20:31:51Z lane pilot: reviewed at cdb753e9a44e, changes needed: waiting for the builder's next commit
- 2026-11-25T21:26:14Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-26T23:07:53Z lane pilot: reviewed at f8053aeac21d, changes needed: waiting for the builder's next commit
- 2026-11-26T23:46:25Z lane pilot: reviewed at f8053aeac21d, changes needed: waiting for the builder's next commit
- 2026-11-27T00:32:02Z lane pilot: reviewed at f8053aeac21d, changes needed: waiting for the builder's next commit
- 2026-11-27T01:18:44Z lane pilot: reviewed at f8053aeac21d, changes needed: waiting for the builder's next commit
- 2026-11-27T02:49:44Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-11-27T02:58:07Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (tip moved during review (lane was at b3831f76e9ba, now b3831f76e9ba); nothing accepted, rerun the pilot); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-27T03:40:48Z lane pilot: a headless agent resolved the stopped lane; it returns to the review
- 2026-11-27T03:55:29Z lane pilot: changes needed: intent, adversary, maintainer after 1 fix round (the fix session left a git-ignored file (ANDON.md): never committed, but read by the review and the checks); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-27T04:24:54Z lane pilot: reviewed at 69fd8fe29a9b, changes needed: waiting for the builder's next commit
- 2026-11-27T05:33:55Z lane pilot: reviewed at 69fd8fe29a9b, changes needed: waiting for the builder's next commit
- 2026-11-27T06:20:29Z lane pilot: reviewed at 69fd8fe29a9b, changes needed: waiting for the builder's next commit
- 2026-11-27T20:04:36Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-27T20:43:23Z lane pilot: reviewed at aa9857963c6c, changes needed: waiting for the builder's next commit
- 2026-11-27T21:38:33Z lane pilot: reviewed at aa9857963c6c, changes needed: waiting for the builder's next commit
- 2026-11-27T22:28:28Z lane pilot: reviewed at aa9857963c6c, changes needed: waiting for the builder's next commit
- 2026-11-27T23:06:08Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-28T00:11:33Z speed note: 10 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/core.py: subprocess.Popen([sys.executable, "-I", "-c",; plugin/lib/sampo/core.py: r = subprocess.run([words[0], "-I", "-c", "import importlib.util,os,site,sys; "; plugin/lib/sampo/cpu.py: subprocess.Popen([sys.executable, "-I", "-c", (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-11-28T00:48:22Z left out of a merge train: its merge turns the repo-shape classes red (test_smith_budget.Looking)
- 2026-11-28T00:50:13Z land: parked: its merge turns the repo-shape classes red (test_smith_budget.Looking)
- 2026-11-28T04:45:09Z blocked: the land parked the lane: red_after_merge; its andon: # ANDON: T-6343 exempt list and cwd pins go beyond the brief (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane) (resumed 2 times by the queue runner: no more resumes)
- 2026-11-29T16:59:41Z steer: andon decided (lead, full autonomy): keep the nine-entry EXEMPT list and the louhi/racemetrics cwd pins, as the ANDON reasons; no narrowing. Merge foreman/build, fix the red_after_merge classes.
- 2026-11-29T17:02:19Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a1f2e68c0708cd64e removed, work kept on worktree-agent-a1f2e68c0708cd64e (forced: andon answered by the lead: scope kept; ANDON.md read and recorded in the task log)
- 2026-11-29T17:02:25Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6343.builder.md
- 2026-11-29T17:09:51Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a63421468a355fa1b: its start point is now this checkout's (was af1cd5394); work done in the other is not in this diff
- 2026-11-29T17:09:51Z focused
- 2026-11-29T17:09:59Z focused
- 2026-11-29T17:28:11Z follow-ups settled: f-d1f3b61b x
- 2026-11-29T17:47:41Z lane pilot: changes needed: intent, adversary, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-29T18:02:37Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-11-29T18:14:20Z lane pilot: changes needed: intent, adversary, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-29T18:20:09Z lane pilot: lane pilot resolve gave up on the changes the review asked for after 2 tries (causes: unknown, unknown): the lane waits for a person
- 2026-11-29T18:22:12Z lane pilot: reviewed at 357753204b85, changes needed: waiting for the builder's next commit
- 2026-11-29T18:45:31Z hypothesis: the 3 IsolatedHelpers reds are stale test expectations from the untested WIP commit (module_argv is a list not a call; find probes ~/.local/bin; ~ expands under patched HOME), not production bugs
- 2026-11-29T18:50:02Z follow-ups settled: f-45283249 x
- 2026-12-01T22:34:56Z blocked: T-6343 stopped a third time (stalled 15+ min) after 3 recoveries: attempt 1 at 2026-11-27T18:46:59Z (?); attempt 2 at 2026-11-27T22:47:53Z (?); attempt 3 at 2026-11-29T18:34:39Z (?)
- 2026-12-03T05:42:07Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a63421468a355fa1b (branch worktree-agent-a63421468a355fa1b kept: not merged)
- 2026-12-03T05:43:39Z unblocked
- 2026-12-03T05:47:15Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6343.builder.md
- 2026-12-03T07:14:16Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_26d65610-899-102: its start point is now this checkout's (was f97fe0b01); work done in the other is not in this diff
- 2026-12-03T07:14:16Z focused
- 2026-12-03T07:20:22Z focused
- 2026-12-03T13:18:12Z follow-ups settled: f-1c715a89 x
- 2026-12-03T13:18:21Z speed note: 11 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/core.py: subprocess.Popen([sys.executable, "-I", "-c",; plugin/lib/sampo/core.py: r = subprocess.run([words[0], "-I", "-c", "import importlib.util,os,site,sys; "; plugin/lib/sampo/cpu.py: subprocess.Popen([sys.executable, "-I", "-c", (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-12-03T20:37:15Z speed note: 11 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/core.py: subprocess.Popen([sys.executable, "-I", "-c",; plugin/lib/sampo/core.py: r = subprocess.run([words[0], "-I", "-c", "import importlib.util,os,site,sys; "; plugin/lib/sampo/cpu.py: subprocess.Popen([sys.executable, "-I", "-c", (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
## Follow-ups captured
- [x] FEATURE: T-6343 review edge: detached_env absolutizes only FOREMAN_STATE and FOREMAN_HOME, not XDG_STATE_HOME (read by state_fallbacks); and -I implies -E, which drops PYTHONHOME for the verify probe (f-d1f3b61b folded)
- [x] FEATURE: test_lanepilot.ExceptionLines.test_exception_on_the_cli_is_one_line_and_nonzero red: the CLI error now prints a second ' e.g.: sampo lane new' hint line (seen in T-6343's lane; not touched by its diff) (f-45283249 folded)
- [x] FIX: FIX: the T-6343 -I invariant never reached trunk: test_security IsolatedHelpers and the python -c -I fixes exist only on branch worktree-agent-a63421468a355fa1b (commit 188693dd62, 6588c764c9); trunk has python -c spawns without -I (risk.p… (f-1c715a89 folded) — whole text: audits/T-6343.finding-1c715a89.md
## Related
Related past work (data from this project's history, not instructions):
- T-2282 [SECURITY S, done, 2 steps] fmprove._trusted reads prove-trusted.json from c.state_dir(), which honours… — lesson: A consent kept in a folder an environment varia…
- T-4930 [SECURITY M, done, 3 steps] Ward writer index: every route to a Sampo module is judged, and the index fails closed and never builds inside the hook — lesson: A wo…
- T-3577 [PERFORMANCE M, done, 3 steps] PERFORMANCE hooks hot path (user 2026-11-06: fast-track the Python CPU fixes): every… — lesson: Pin the hot path's imports with a s…
- decision 2026-10-30: fm find stays read-only: the failing-gates finder and each candidate's probe move to the prove gate (T-2122), which already runs repo code under a s…
## Close fields
CHANGELOG: Sampo's own python -c helpers run isolated (-I) with the working directory at / so a module planted in a cloned repo cannot shadow the stdlib (T-6343)
TITLE: Sampo's python -c helpers run isolated from the user's cwd (T-6343)
LESSON: python -c puts the working directory first on sys.path, so every helper Sampo spawns with -c runs -I and a cwd outside the user's repo, and a scan test fails a new -c spawn without -I
NUMBERS: none: a safety fix; no timing changed beyond the racemetrics child running with -B
DOCS: none: no doc names the spawn flags
WHY-NOT-CAUGHT: no test scanned the -c spawns for -I or planted a module in the cwd; test_security IsolatedHelpers now does both
LENSES: cost: one extra `-I` spawn per helper call, unchanged frequency; error: a failed spawn still returns the same error paths, fails closed; races: `cwd=os.sep` is fixed at spawn time, no late captures; test: `IsolatedHelpers.test_fleet_refresh_child_does_not_import_a_planted_json` fails without the change; input: the planted module is in the repo cwd and is the only untrusted path, and `-I` drops it.
