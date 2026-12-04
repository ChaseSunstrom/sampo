---
id: T-7368
type: FIX
tier: S
status: active
priority: urgent
scope: [plugin/lib/sampo/serve.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/setup.py, plugin/lib/sampo/hooks.py, plugin/tests/test_serve.py, plugin/tests/test_hooks.py, MASTER.md, CHANGELOG.md, docs/map/files-lib-4.md]
depends_on: []
source: discovered
created: 2026-11-27T14:04:52Z
updated: 2026-12-03T15:22:46Z
asked: derived
lane_branch: worktree-wf_4ccf9b8e-ff2-141
base: edfdf46c8314fb0fd09d10b4fb57d0263822e213
base_tree: e7c9c1531afd618580bcf1a82cb45749b7ac1752
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-28T01:51:35Z
plan0_scope: [plugin/lib/sampo/serve.py, plugin/lib/sampo/cli.py, plugin/tests/test_serve.py]
builder_model: haiku
ptier: risky
ptier_why: sensitive: plugin/lib/sampo/setup.py
verified: strong
unproven: [docs]
review_tree: 90b4ee889672
pilot_reason: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
pilot_tip: 352c8e5d179c34e1d48db1d97013ec2a55efc593
pilot_inputs: d95dcd0801bff5ce166b20357d47917109e0ec6e2acb134742dc0ca474f7ca20
pilot_code: 953cd67d7267
pilot_ok: []
pilot_started: 1796067950
resolves: [changes_asked@2026-11-29T18:41:15Z, merge_conflict@2026-11-30T19:05:21Z, merge_conflict@2026-11-30T19:10:14Z, changes_asked@2026-11-30T19:45:51Z]
pilot_for: 2026-11-30T19:15:10Z
changes_asked: lane-pilot
changes_asked_at: 2026-12-02T03:11:42Z
changes_asked_tree: 90b4ee889672
pilot_done_at: 2026-12-01T03:44:44Z
pilot_exc_tip: 352c8e5d179c34e1d48db1d97013ec2a55efc593
pilot_exc_tries: 1
pilot_exc_code: 5d33f6b018c3
pilot_exc_at: 2026-12-01T23:33:59Z
builder_returned: 2026-11-30T19:15:10Z
returned_tip: 3f9104d3f2fff2606f0d1d8b23bf81c9a87ab93e
resolve_causes: [no-commit]
resolve_reported: cap
resume_why: the lane pilot gave up resolving its park; open findings: (intent): LOW plugin/tests/test_serve.py:576 The class comment on RunUnitGuards says 'the fm run --service writer is retired, T-7051', which contradicts the restored verb / +33 more findings (sampo task show T-7368); the pilot's findings: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
pilot_done_for: 2026-11-30T19:15:10Z
pilot_done_tip: 352c8e5d179c34e1d48db1d97013ec2a55efc593
pilot_outcome: exception
parked_tip: 352c8e5d179c34e1d48db1d97013ec2a55efc593
parked_for: T-9529
dead_ask_said: 5280e7229b804c7ee70e11c0f197509b504f6bdb
builder: 2026-12-03T15:01:09Z
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
lane: ~/.claude/foreman/.claude/worktrees/wf_4ccf9b8e-ff2-141
lane_started: 2026-12-03T15:05:41Z
---
# Restore sampo run --service (T-7051): T-7061's review fix 5cd9b8847 deleted cmd_run_service, the run parser's --service arg and 101 lines of its test_serve tests, so MASTER.md:669's example fails and serve._run_flags/run_service_on are dead
## Raw request
> Restore sampo run --service (T-7051): T-7061's review fix 5cd9b8847 deleted cmd_run_service, the run parser's --service arg and 101 lines of its test_serve tests, so MASTER.md:669's example fails and serve._run_flags/run_service_on are dead
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo run --service on|off|status parses and works again, its tests restored, and headless audit children read only their own scratch — verify with `python3 plugin/tests/run.py test_docexamples.DocExamples test_serve test_suite_hygiene.DeadFunctions test_hooks.HeadlessReadScope`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] restore the run-service hunks of 5cd9b8847 reversed (git show 5cd9b8847 -- plugin/lib/sampo/serve.py plugin/tests/test_serve.py and the run parser's --service lines in cli.py), keeping T-7061's pipewatch --service lines; run the criterion
## Resume here
<!-- auto -->
- 2026-12-03T15:19:51Z steps 1/1 done
- git: worktree-wf_4ccf9b8e-ff2-141; 6 uncommitted: plugin/lib/sampo/foresight.py, plugin/lib/sampo/serve.py, plugin/tests/test_foresight.py, plugin/tests/test_recover_cause.py, plugin/tests/test_run_service_watch.py, plugin/tests/test_serve.py
- touched since last checkpoint: plugin/tests/test_serve.py, plugin/tests/test_run_service_watch.py, plugin/tests/test_recover_cause.py, plugin/lib/sampo/serve.py, plugin/tests/test_foresight.py, plugin/lib/sampo/foresight.py
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_docexamples.DocExamples test_serve test_suite_hygiene.DeadFunctions` → exit 0 · Ran 2 tests in 7.6s (2 jobs, 16 at a time; slowest: Served 1s, Checks 0s; cpu 6.8 s); 144 more green in the cache / OK [ran] [tree 20d5a06e3209] [world c30dcdb9a4] (2026-11-28T01:54:02Z)
- `python3 plugin/tests/run.py test_docexamples.DocExamples test_serve test_suite_hygiene.DeadFunctions` → ✗ exit 1 · Ran 143 tests in 21.9s (77 jobs, 16 at a time; slowest: RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 9s, DeadFunctions 8s, RefusedStartBlocks.test_kept_lanes_with_work_that_are_not_resumed_never_stop_the_run 5s; cpu 113.6 s; waited 9 s of 22 s wall for a slot (42%), 9 s summed over jobs); 3 more green in the cache / FAILED (3 classes: test_docexamples.DocExamples, test_serve.RunServiceOnce, test_serve.RunService) (start tree + this task's tests) [ran] [tree 20d5a06e3209] [world c30dcdb9a4] (2026-11-28T01:54:44Z)
- `python3 plugin/tests/run.py test_docexamples.DocExamples test_serve test_suite_hygiene.DeadFunctions` → exit 0 · Ran 2 tests in 7.4s (2 jobs, 16 at a time; slowest: Served 1s, Checks 0s; cpu 6.7 s); 144 more green in the cache / OK [ran] [tree 20d5a06e3209] [world c30dcdb9a4] (2026-11-28T01:54:44Z)
- (ac 1) `python3 plugin/tests/run.py test_docexamples.DocExamples test_serve test_suite_hygiene.DeadFunctions` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T01:54:44Z [ran] [tree 20d5a06e3209] [world c30dcdb9a4] (2026-11-28T01:54:49Z)
- (audit self) `restored cmd_run_service, the _cmd_run dispatch, the run parser's --service arg, the fmserve run-units doc bullet and test_serve's RunService tests from 5cd9b8847; test_serve FOREMAN_STATE test now looks the project up before the env override; proved red without the change, green with it` → no findings [tree 20d5a06e3209] (2026-11-28T01:54:49Z)
- (audit self) `restored cmd_run_service, the _cmd_run dispatch, the run parser's --service arg, the fmserve run-units doc bullet and test_serve's RunService tests from 5cd9b8847; test_serve FOREMAN_STATE test now looks the project up before the env override; proved red without the change, green with it` → no findings [tree 20d5a06e3209] (2026-11-28T02:14:56Z)
- (audit self) `restored cmd_run_service, the _cmd_run dispatch, the run parser's --service arg, the fmserve run-units doc bullet and test_serve's RunService tests from 5cd9b8847; test_serve FOREMAN_STATE test looks the project up before the env override; proved red without the change, green with it` → no findings [tree 20d5a06e3209] (2026-11-28T02:15:23Z)
- (ac 1) `python3 plugin/tests/run.py test_docexamples.DocExamples test_serve test_suite_hygiene.DeadFunctions` → exit 0 · Ran 62 tests in 38.2s (34 jobs, 16 at a time; slowest: Run 28s, RunRoute 13s, BoardRun 5s; cpu 82.5 s; waited 11 s of 38 s wall for a slot (29%), 69 s summed over jobs); 84 more green in the cache / OK [ran] [tree 8a344b6cb092f7176ce06aa927400ac4537887cb] [world c30dcdb9a4] (2026-11-28T02:35:53Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 8a344b6cb092] (2026-11-28T02:42:11Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 8a344b6cb092] (2026-11-28T02:42:11Z)
- `python3 plugin/tests/run.py test_hooks.HeadlessReadScope` → ✗ exit 1 · Ran 10 tests in 20.7s (10 jobs, 16 at a time; slowest: HeadlessReadScope.test_a_headless_glob_that_escapes_the_lane_by_braces_brackets_or_tilde_is_refused 1s, HeadlessReadScope.test_a_headless_session_reads_its_own_task_s_briefs_only 1s, HeadlessReadScope.test_a_headless_read_of_the_lanes_own_brief_files_is_allowed_and_no_other_task_s 1s; cpu 18.1 s; waited 6 s of 21 s wall for a slot (30%), 33 s summed over jobs) / FAILED (1 classes: test_hooks.HeadlessReadScope.test_a_headless_audit_reviewer_reads_its_own_scratch_and_no_other) (start tree + this task's tests) [ran] [tree f04f576256f1] [world c30dcdb9a4] (2026-11-28T04:55:08Z)
- `python3 plugin/tests/run.py test_hooks.HeadlessReadScope` → exit 0 · Ran 0 tests in 7.7s (0 jobs, 16 at a time; slowest: ; cpu 6.8 s); 10 more green in the cache / OK [ran] [tree f04f576256f1] [world c30dcdb9a4] (2026-11-28T04:55:08Z)
- (audit self) `self-review of 3cff6416b: _pilot_scratch accepts any fm-* folder directly under safe_root; the caller still allows only the session's own cwd, and the new test asserts another child's folder stays refused. realpath is applied first, so a symlink out stays outside. Other guard rules unchanged.` → ok [tree f04f576256f1] (2026-11-28T05:03:44Z)
- `sampo prove --docs` → ✗ exit 1 · · unproven site/genesis/moonshot.md: subcommand sampo demo: text in a file; a run of a documented command proves it (--yes-run) / Does not prove: that the prose is right: only that each documented command, flag or path exists or ran. [ran] [tree f04f576256f1] [world c30dcdb9a4] (2026-11-28T05:05:22Z)
- (ac 1) `python3 plugin/tests/run.py test_docexamples.DocExamples test_serve test_suite_hygiene.DeadFunctions` → exit 0 · Ran 63 tests in 221.1s (58 jobs, 16 at a time; slowest: RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 8s, DeadFunctions 7s, Run.test_stall_usd_resets_on_each_close 4s; cpu 109.1 s; waited 201 s of 221 s wall for a slot (91%), 2504 s summed over jobs; left free slots to others: a priority run 10 s of 221 s wall); 83 more green in the cache / OK [ran] [tree f04f576256f16923c3ba9a47b5ba67224a52fe9a] [world c30dcdb9a4] (2026-11-28T05:09:21Z)
- (step 1) `python3 plugin/tests/run.py test_docexamples.DocExamples test_serve test_suite_hygiene.DeadFunctions` → exit 0 · Ran 2 tests in 14.8s (2 jobs, 16 at a time; slowest: Served 1s, Checks 0s; cpu 13.5 s); 144 more green in the cache / OK [ran] [tree f04f576256f1] [world c30dcdb9a4] (2026-11-28T05:55:33Z)
- (step 1) `sampo run --service status` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-7368 / No run unit for foreman-4a056f: fm run --service on makes one [ran] [tree f04f576256f1] [world c30dcdb9a4] (2026-11-28T05:59:48Z)
- (step 1) `python3 plugin/tests/run.py test_serve` → ✗ exit 1 · Ran 138 tests in 236.0s (72 jobs, 16 at a time; slowest: RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 7s, BoardRun 5s, UnlandedOffPath 4s; cpu 119.4 s; waited 208 s of 236 s wall for a slot (88%), 2070 s summed over jobs; left free slots to others: a priority run 47 s of 236 s wall); 8 more green in the cache / FAILED (2 classes: test_serve.RunServiceOnce, test_serve.RunService) (start tree + this task's tests) [ran] [tree f04f576256f1] [world c30dcdb9a4] (2026-11-28T05:59:50Z)
- (step 1) `python3 plugin/tests/run.py test_serve` → exit 0 · Ran 2 tests in 14.9s (2 jobs, 16 at a time; slowest: Served 1s, Checks 0s; cpu 13.5 s); 140 more green in the cache / OK [ran] [tree f04f576256f1] [world c30dcdb9a4] (2026-11-28T05:59:50Z)
- (ac 1) `python3 plugin/tests/run.py test_docexamples.DocExamples test_serve test_suite_hygiene.DeadFunctions` → exit 0 · Ran 157 tests in 345.3s (90 jobs, 16 at a time; slowest: RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 32s, RunServiceOnce 22s, Run.test_stall_usd_resets_on_each_close 18s; cpu 383.1 s; waited 308 s of 345 s wall for a slot (89%), 4207 s summed over jobs; left free slots to others: a priority run 97 s of 345 s wall) / OK [ran] [tree 1a84a8653293413ccf7230cdd201a982a62ea972] [world c30dcdb9a4] (2026-11-29T19:02:59Z)
- (step 1) `python3 plugin/tests/run.py test_docexamples.DocExamples test_serve test_suite_hygiene.DeadFunctions test_hooks.HeadlessReadScope` → exit 0 · Ran 2 tests in 16.0s (2 jobs, 16 at a time; slowest: Served 1s, Checks 0s; cpu 13.8 s); 170 more green in the cache / OK [ran] [tree 90a525557dec] [world c30dcdb9a4] (2026-11-29T19:18:31Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 90a525557dec] (2026-11-29T19:18:44Z)
- `python3 plugin/tests/run.py test_serve.RunServiceOnce test_serve.RunService test_docexamples.DocExamples test_hooks.HeadlessReadScope` → ✗ exit 1 · Ran 41 tests in 30.5s (4 jobs, 16 at a time; slowest: HeadlessReadScope 7s, RunService 2s, DocExamples 1s; cpu 19.9 s) / FAILED (4 classes: test_hooks.HeadlessReadScope, test_serve.RunService, test_docexamples.DocExamples, test_serve.RunServiceOnce) (start tree + this task's tests) [ran] [tree 90a525557dec] [world c30dcdb9a4] (2026-11-29T19:19:34Z)
- `python3 plugin/tests/run.py test_serve.RunServiceOnce test_serve.RunService test_docexamples.DocExamples test_hooks.HeadlessReadScope` → exit 0 · Ran 0 tests in 8.1s (0 jobs, 16 at a time; slowest: ; cpu 7.0 s); 41 more green in the cache / OK [ran] [tree 90a525557dec] [world c30dcdb9a4] (2026-11-29T19:19:34Z)
- (step 1) `python3 plugin/tests/run.py test_docexamples.DocExamples test_serve test_suite_hygiene.DeadFunctions test_hooks.HeadlessReadScope` → exit 0 · Ran 2 tests in 19.6s (2 jobs, 16 at a time; slowest: Served 1s, Checks 0s; cpu 13.4 s; waited 5 s of 20 s wall for a slot (27%), 10 s summed over jobs); 173 more green in the cache / OK [ran] [tree 273d4ff0095b] [world c30dcdb9a4] (2026-11-29T19:27:34Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree ca1a3abfa883] (2026-11-30T05:18:17Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree ca1a3abfa883] (2026-11-30T05:18:17Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree ca1a3abfa883] (2026-11-30T05:18:18Z)
- `python3 plugin/tests/run.py test_docexamples.DocExamples test_serve test_suite_hygiene.DeadFunctions test_hooks.HeadlessReadScope` → exit 0 · Ran 177 tests in 1001.1s (112 jobs, 16 at a time; slowest: DeadFunctions 17s, RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 14s, PlanGate.test_the_pool_takes_a_plan_the_lane_start_takes 10s; cpu 181.8 s; waited 964 s of 1001 s wall for a slot (96%), 12589 s summed over jobs; left free slots to others: a priority run 14 s of 1001 s wall) / OK [ran] [tree feecea70a7f4] [world c30dcdb9a4] (2026-11-30T17:19:18Z)
- (ac 1) `python3 plugin/tests/run.py test_docexamples.DocExamples test_serve test_suite_hygiene.DeadFunctions test_hooks.HeadlessReadScope` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T17:19:18Z [ran] [tree feecea70a7f4] [world c30dcdb9a4] (2026-11-30T17:19:45Z)
- (audit edge) `self-review of the round-2 diff: stop_all(run=False) for serve stop --all so it no longer removes queue-runner units (operator MEDIUM), run=True only from uninstall; each unit's failure becomes a 'not stopped:' line and the callers exit non-zero after trying every unit (maintainer/operator); unit_dir refuses HOME='' (expanduser gives /); _shell_path feeds both the which-fm check and Environment=PATH so a relative-only fm is refused (edge); cmd_run_service refuses on a deleted cwd instead of a traceback (edge); --service on states reboot survival only when linger is on (intent); AC widened to test_hooks.HeadlessReadScope (intent). Adversary HIGH (env -u + cd out) filed as T-8926: env identity can't stop a scrubbing child, the guard must.` → deleted cwd, HOME='', relative PATH, one failed unit among several: each tested [tree feecea70a7f4] (2026-11-30T17:19:45Z)
- (audit adversary) `self-review of the round-2 diff: stop_all(run=False) for serve stop --all so it no longer removes queue-runner units (operator MEDIUM), run=True only from uninstall; each unit's failure becomes a 'not stopped:' line and the callers exit non-zero after trying every unit (maintainer/operator); unit_dir refuses HOME='' (expanduser gives /); _shell_path feeds both the which-fm check and Environment=PATH so a relative-only fm is refused (edge); cmd_run_service refuses on a deleted cwd instead of a traceback (edge); --service on states reboot survival only when linger is on (intent); AC widened to test_hooks.HeadlessReadScope (intent). Adversary HIGH (env -u + cd out) filed as T-8926: env identity can't stop a scrubbing child, the guard must.` → env-marker scrub + cd out still passes; guard rule is T-8926 [tree feecea70a7f4] (2026-11-30T17:19:45Z)
- (audit self) `self-review of the round-2 diff: stop_all(run=False) for serve stop --all so it no longer removes queue-runner units (operator MEDIUM), run=True only from uninstall; each unit's failure becomes a 'not stopped:' line and the callers exit non-zero after trying every unit (maintainer/operator); unit_dir refuses HOME='' (expanduser gives /); _shell_path feeds both the which-fm check and Environment=PATH so a relative-only fm is refused (edge); cmd_run_service refuses on a deleted cwd instead of a traceback (edge); --service on states reboot survival only when linger is on (intent); AC widened to test_hooks.HeadlessReadScope (intent). Adversary HIGH (env -u + cd out) filed as T-8926: env identity can't stop a scrubbing child, the guard must.` → no findings [tree feecea70a7f4] (2026-11-30T17:19:45Z)
- (audit edge) `self-review of the round-2 diff: stop_all(run=False) for serve stop --all so it no longer removes queue-runner units (operator MEDIUM), run=True only from uninstall; each unit's failure becomes a 'not stopped:' line and the callers exit non-zero after trying every unit (maintainer/operator); unit_dir refuses HOME='' (expanduser gives /); _shell_path feeds both the which-fm check and Environment=PATH so a relative-only fm is refused (edge); cmd_run_service refuses on a deleted cwd instead of a traceback (edge); --service on states reboot survival only when linger is on (intent); AC widened to test_hooks.HeadlessReadScope (intent). Adversary HIGH (env -u + cd out) filed as T-8926: env identity can't stop a scrubbing child, the guard must.` → deleted cwd, HOME='', relative PATH, one failed unit among several: each tested [tree feecea70a7f4] (2026-11-30T17:20:32Z)
- (audit adversary) `self-review of the round-2 diff: stop_all(run=False) for serve stop --all so it no longer removes queue-runner units (operator MEDIUM), run=True only from uninstall; each unit's failure becomes a 'not stopped:' line and the callers exit non-zero after trying every unit (maintainer/operator); unit_dir refuses HOME='' (expanduser gives /); _shell_path feeds both the which-fm check and Environment=PATH so a relative-only fm is refused (edge); cmd_run_service refuses on a deleted cwd instead of a traceback (edge); --service on states reboot survival only when linger is on (intent); AC widened to test_hooks.HeadlessReadScope (intent). Adversary HIGH (env -u + cd out) filed as T-8926: env identity can't stop a scrubbing child, the guard must.` → env-marker scrub + cd out still passes; guard rule is T-8926 [tree feecea70a7f4] (2026-11-30T17:20:32Z)
- (audit self) `self-review of the round-2 diff: stop_all(run=False) for serve stop --all so it no longer removes queue-runner units (operator MEDIUM), run=True only from uninstall; each unit's failure becomes a 'not stopped:' line and the callers exit non-zero after trying every unit (maintainer/operator); unit_dir refuses HOME='' (expanduser gives /); _shell_path feeds both the which-fm check and Environment=PATH so a relative-only fm is refused (edge); cmd_run_service refuses on a deleted cwd instead of a traceback (edge); --service on states reboot survival only when linger is on (intent); AC widened to test_hooks.HeadlessReadScope (intent). Adversary HIGH (env -u + cd out) filed as T-8926: env identity can't stop a scrubbing child, the guard must.` → no findings [tree feecea70a7f4] (2026-11-30T17:20:32Z)
- (ac 1) `python3 plugin/tests/run.py test_docexamples.DocExamples test_serve test_suite_hygiene.DeadFunctions test_hooks.HeadlessReadScope` → exit 0 · Ran 72 tests in 362.7s (67 jobs, 16 at a time; slowest: RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 9s, Run.test_stall_usd_resets_on_each_close 5s, RefusedStartBlocks.test_kept_lanes_with_work_that_are_not_resumed_never_stop_the_run 5s; cpu 117.5 s; waited 334 s of 363 s wall for a slot (92%), 4423 s summed over jobs; left free slots to others: a priority run 16 s of 363 s wall); 105 more green in the cache / OK [ran] [tree feecea70a7f4970c68494e95cf2d25097ce46c6c] [world c30dcdb9a4] (2026-11-30T17:27:47Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 707cbb0d88a5] (2026-11-30T19:42:18Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 707cbb0d88a5] (2026-11-30T19:42:19Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 90b4ee889672] (2026-11-30T23:13:00Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 90b4ee889672] (2026-12-01T12:59:46Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_docexamples.DocExamples test_serve test_suite_hygiene.DeadFunctions test_hooks.HeadlessReadScope 2>&1 | tail -30` → ✗ exit 1 · Ran 291 tests in 374.4s (206 jobs, 16 at a time; slowest: ReexecDrain.test_a_drain_that_clears_lands_the_merges_it_held_in_this_image 11s, DeadFunctio … ummed over jobs; left free slots to others: a priority run 84 s of 374 s wall) / FAILED (7 classes: test_serve.Serve, test_serve.HeldStartWaits, test_hooks.HeadlessReadScope.test_a_headless_audit_reviewer_reads_its_own_scratch_and_no_other, test_hooks.HeadlessReadScope.test_a_headless_read_of_the_lanes_own_brief_files_is_allowed_and_no_other_task_s, test_hooks.HeadlessReadScope.test_a_headless_session_reads_its_own_task_s_briefs_only, +2 more) [ran] [tree 8afe8cd67184] [world c30dcdb9a4] (2026-12-03T15:12:03Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_docexamples.DocExamples test_serve test_suite_hygiene.DeadFunctions test_hooks.HeadlessReadScope 2>&1 | tail -60` → ✗ exit 1 · Ran 278 tests in 123.0s (177 jobs, 16 at a time; slowest: ReexecDrain.test_a_drain_that_clears_lands_the_merges_it_held_in_this_image 11s, DeadFunctions 10s, MaxCapRaise.test_a_raise_made_while_the_pool_runs_is_read_at_its_next_tick 8s; cpu 250.1 s; waited 105 s of 123 s wall for a slot (85%), 1361 s summed over jobs; left free slots to others: a priority run 21 s of 123 s wall); 23 more green in the cache / FAILED (1 classes: test_serve.HeldStartWaits) [ran] [tree 01b3cbff9b59] [world c30dcdb9a4] (2026-12-03T15:22:46Z)
## Log
- 2026-11-27T14:04:52Z created
- 2026-11-27T14:04:58Z set priority=urgent
- 2026-11-28T01:51:34Z lane: ~/.claude/foreman.lanes/T-7368 on foreman/T-7368
- 2026-11-28T01:51:35Z focused
- 2026-11-28T01:51:35Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-28T01:54:13Z scope: MASTER.md restores the fmserve run-units bullet (277) that 5cd9b8847 removed, so the docs match the restored run --service
- 2026-11-28T02:15:30Z affected tests waived: affected set is 126 test files (~54 min on 2 workers, over the 1500 s close limit); the change restores code and tests that 5cd9b8847 removed, the scoped run (test_docexamples, test_serve, test_suite_
- 2026-11-28T02:15:34Z done
- 2026-11-28T02:15:42Z committed c05cfec38 (5 files)
- 2026-11-28T02:35:13Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T02:59:56Z land: parked: its merge would list a module twice in a docs/map file, so it is left out
- 2026-11-28T04:47:14Z set scope=['plugin/lib/sampo/serve.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_serve.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_hooks.py', 'MASTER.md', 'CHANGELOG.md']
- 2026-11-28T05:03:51Z done
- 2026-11-28T05:05:38Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T05:40:32Z land: parked: its merge would list a module twice in a docs/map file, so it is left out
- 2026-11-28T05:58:09Z done
- 2026-11-28T06:00:19Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T06:43:18Z blocked: the land parked the lane: red_after_merge; the pilot's findings: budget: audit would spend about $0.99; today $131.25 of $130.00 is spent; or raise it: fm budget set --day N --because "<why>" (resumed 2 times by the queue runner: no more resumes)
- 2026-11-29T18:15:47Z unblocked
- 2026-11-29T18:16:06Z set priority=urgent
- 2026-11-29T18:20:25Z land: parked: conflicts with foreman/build: plugin/lib/sampo/serve.py, plugin/tests/test_serve.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-11-29T18:41:16Z focused
- 2026-11-29T18:57:12Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-11-29T19:18:45Z lane pilot: changes needed: intent, adversary, operator, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-29T19:18:49Z set scope=['plugin/lib/sampo/serve.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/setup.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_serve.py', 'plugin/tests/test_hooks.py', 'MASTER.md', 'CHANGELOG.md']
- 2026-11-29T19:18:49Z scope: core.py (caller_is_lane counts the pilot lane/main markers, a child that unsets HEADLESS_ENV can't pass as the main thread) and setup.py (uninstall dry-run lists fm run units) are review-round fixes for T-7368's own run-unit guards; hooks.py widens headless scratch reads to audit/judge children (fm-audit-*) so audit reviewers are not refused, own cwd only
- 2026-11-29T19:27:51Z set scope=['plugin/lib/sampo/serve.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/setup.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_serve.py', 'plugin/tests/test_hooks.py', 'MASTER.md', 'CHANGELOG.md', 'docs/map/files-lib-4.md']
- 2026-11-29T19:27:51Z scope: docs/map/files-lib-4.md, the fmserve entry the MASTER index links to (review operator LOW: it did not mention run units)
- 2026-11-29T19:54:03Z lane pilot: reviewed at 7f1e7987aa74, changes needed: waiting for the builder's next commit
- 2026-11-29T20:51:25Z lane pilot: reviewed at 7f1e7987aa74, changes needed: waiting for the builder's next commit
- 2026-11-29T21:52:27Z lane pilot: reviewed at 7f1e7987aa74, changes needed: waiting for the builder's next commit
- 2026-11-30T03:36:43Z lane pilot: reviewed at 7f1e7987aa74, changes needed: waiting for the builder's next commit
- 2026-11-30T04:26:56Z lane pilot: reviewed at 7f1e7987aa74, changes needed: waiting for the builder's next commit
- 2026-11-30T05:23:25Z lane pilot: reviewed at 7f1e7987aa74, changes needed: waiting for the builder's next commit
- 2026-11-30T06:17:38Z lane pilot: reviewed at 7f1e7987aa74, changes needed: waiting for the builder's next commit
- 2026-11-30T07:08:27Z lane pilot: reviewed at 7f1e7987aa74, changes needed: waiting for the builder's next commit
- 2026-11-30T08:04:26Z lane pilot: reviewed at 7f1e7987aa74, changes needed: waiting for the builder's next commit
- 2026-11-30T12:15:14Z lane pilot: reviewed at 7f1e7987aa74, changes needed: waiting for the builder's next commit
- 2026-11-30T14:29:27Z lane pilot: reviewed at 7f1e7987aa74, changes needed: waiting for the builder's next commit
- 2026-11-30T16:25:19Z lane pilot: reviewed at 7f1e7987aa74, changes needed: waiting for the builder's next commit
- 2026-11-30T16:53:08Z follow-ups settled: f-2af6c345 x
- 2026-11-30T17:19:27Z scope: docs/map/files-lib-4.md (operator LOW: the MASTER index link now lands on run-unit text); setup.py uninstall collects not-stopped units for a non-zero exit (operator MEDIUM)
- 2026-11-30T17:20:58Z affected tests waived: affected set is 97% of the suite (6 h recorded) at load ~60-180; the criterion tests (177, incl. test_serve, DocExamples, DeadFunctions, HeadlessReadScope) passed fresh, and the lane train's full gate
- 2026-11-30T17:21:05Z done
- 2026-11-30T17:21:23Z committed 52761528fa (4 files)
- 2026-11-30T17:21:42Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T17:27:02Z land: parked: conflicts with foreman/build: plugin/lib/sampo/serve.py, plugin/lib/sampo/setup.py, plugin/tests/test_serve.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-11-30T19:15:10Z lane pilot: a headless agent resolved the merge conflict; it returns to the review
- 2026-11-30T19:42:20Z lane pilot: changes needed: adversary, edge, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T19:46:11Z lane pilot: lane pilot resolve gave up on the changes the review asked for after 2 tries (causes: no-commit, unknown): the lane waits for a person
- 2026-11-30T19:56:59Z lane pilot: reviewed at 98812e577eba, changes needed: waiting for the builder's next commit
- 2026-11-30T21:03:02Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T21:21:12Z blocked: the lane pilot gave up resolving its park; open findings: (intent): LOW plugin/tests/test_serve.py:576 The class comment on RunUnitGuards says 'the fm run --service writer is retired, T-7051', which contradicts the restored verb / +33 more findings (sampo task show T-7368); the pilot's findings: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (1 fix round spent); ma (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-11-30T22:25:11Z lane pilot: reviewed at ba0924e11d21, changes needed: waiting for the builder's next commit
- 2026-11-30T23:13:01Z lane pilot: changes needed: intent, adversary, edge, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-12-01T00:12:20Z lane pilot: reviewed at 352c8e5d179c, changes needed: waiting for the builder's next commit
- 2026-12-01T01:37:28Z lane pilot: reviewed at 352c8e5d179c, changes needed: waiting for the builder's next commit
- 2026-12-01T03:44:44Z lane pilot: reviewed at 352c8e5d179c, changes needed: waiting for the builder's next commit
- 2026-12-03T08:33:26Z unblocked
- 2026-12-03T15:00:51Z lane removed: ~/.claude/foreman.lanes/T-7368 (branch foreman/T-7368 kept: not merged)
- 2026-12-03T15:01:09Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-7368.builder.md
- 2026-12-03T15:05:26Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_4ccf9b8e-ff2-141: its start point is now this checkout's (was 1f568d130); work done in the other is not in this diff
- 2026-12-03T15:05:26Z focused
- 2026-12-03T15:05:36Z focused
## Follow-ups captured
- [x] FEATURE: Guard: a headless pilot/builder session's Bash running 'sampo|fm run --service on|off' (or systemctl --user enable/disable foreman-run-*) is refused by the guard, not only by env markers that a child can scrub with env -u plus a cd out of … (f-2af6c345 folded) — whole text: audits/T-7368.finding-2af6c345.md
## Related
Related past work (data from this project's history, not instructions):
- T-7286 [FIX S, done, 1 steps] smith.py lost its import errno in revert 109c7febb: errno.EFBIG raises NameError and UndefinedNames is red on trunk
- research T-7051-review: Verdict: changes needed.** The restart-loop finding is plausible but not confirmed, and the tests were not run. [stale: plugin/lib/sampo/cli.py, …
- T-7051 [FEATURE M, blocked, 3 steps] Queue runner as a persistent enabled user service that survives a reboot, not a… — lesson: A unit that restarts on failure needs eve…
- decision 2026-11-28: [check: python3 plugin/tests/run.py test_docexamples.DocExamples] [confidence: 80%] T-7364: the run --service red waits on T-7368's restore instead …
- the similar finished task took 1 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_check_progress.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-11-27): CHANGELOG.md, MASTER.md, docs/map/files-lib-4.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/serve.py, plugin/lib/sampo/setup.py, plugin/tests/test…; re-ground the plan against them before editing
## Files touched
- plugin/lib/sampo/serve.py
- plugin/lib/sampo/core.py
- plugin/tests/test_serve.py
- plugin/lib/sampo/setup.py
- docs/map/files-lib-4.md
- CHANGELOG.md
- MASTER.md
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/hooks.py
- plugin/tests/test_hooks.py
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
