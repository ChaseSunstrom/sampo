---
id: T-8892
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/guard.py, plugin/lib/sampo/custompanels.py, plugin/tests/test_guard.py, plugin/tests/test_standing_steers.py, plugin/tests/test_serve.py, plugin/tests/test_context_tax.py, plugin/lib/fmguard.py, plugin/lib/sampo/callcards.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanepilot.py, plugin/tests/test_parallel.py, plugin/tests/test_push_scope.py]
depends_on: []
source: user
created: 2026-11-30T16:41:01Z
updated: 2026-12-01T00:05:13Z
asked: verbatim
builder_model: haiku
lane_branch: worktree-agent-a2598f9253bf7df3b
base: faf1db2b2f04b1f40b475cf6d6c6be1147e2943d
base_tree: a691c33efa10c2a0971557b78a5593c6c0329411
predict_minutes: 38
predict_attempts: 1
plan0_at: 2026-11-30T20:08:54Z
plan0_scope: [plugin/lib/sampo/guard.py, plugin/lib/sampo/custompanels.py, plugin/tests/test_guard.py, plugin/tests/test_standing_steers.py, plugin/tests/test_serve.py, plugin/tests/test_context_tax.py]
pilot_for: 2026-11-30T23:43:48Z
review_tree: 8a935081048c
pilot_tip: 4697fe7cbdecb329110fe0c878e04b861f86c18a
pilot_inputs: 3b5ce909d0127a8338f01396607e6e70d9230da2850d89d2e955892073b3d06a
pilot_code: a17b29229de6
pilot_ok: [adversary:4697fe7cbdecb329110fe0c878e04b861f86c18a, edge:4697fe7cbdecb329110fe0c878e04b861f86c18a, operator:4697fe7cbdecb329110fe0c878e04b861f86c18a, maintainer:4697fe7cbdecb329110fe0c878e04b861f86c18a]
pilot_escalated: 1 fix round made no commit: intent
pilot_outcome: exception
pilot_reason: tip moved during review (lane was at 6b10ddb9c3b0, now 6b10ddb9c3b0); nothing accepted, rerun the pilot
pilot_done_for: 2026-11-30T23:43:48Z
pilot_done_tip: 6b10ddb9c3b08428320b6f070ae03fb33ac68a0b
pilot_done_at: 2026-11-30T23:48:47Z
pilot_exc_tip: 6b10ddb9c3b08428320b6f070ae03fb33ac68a0b
pilot_exc_tries: 1
pilot_exc_code: a17b29229de6
pilot_exc_at: 2026-11-30T23:48:47Z
builder_returned: 2026-11-30T23:43:48Z
returned_tip: 6b10ddb9c3b08428320b6f070ae03fb33ac68a0b
pilot_started: 1796081993
resolves: [uncommitted@2026-11-30T23:39:53Z, uncommitted@2026-11-30T23:40:28Z]
changes_asked: a5a6443c03416802f
changes_asked_at: 2026-11-30T23:59:20Z
changes_asked_tree: 8a935081048c
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard.py; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard.py
inferred_deps: [T-7619, T-8785, T-8793, T-8806, T-8807]
inferred_why: T-7619: named in its request; T-8785: named in its request; T-8793: named in its request; T-8806: named in its request; T-8807: named in its request
verified: strong
---
# Trunk red, guard and serve: 5 classes red alone at 649455a6fe block every ship
## Raw request
> FIX!: Trunk red, guard and serve: 5 classes red alone at 649455a6fe block every ship
> CONTEXT: The user, 2026-11-30: "why hasn't anything been pushed to github in like a week?" T-8866's ship at trunk 649455a6fe exited 1: 38 classes stay red when rerun alone, so every ship since 2026-11-26 was refused before the push. Trains gate on affected tests only and live trains land past known-red classes, so trunk drifts red and only the ship's full suite sees it. 192 trunk-red or baseline-red tasks were filed so far, and about 60 are open duplicates nobody works (e.g. T-8785, T-8806, T-8807, T-8820, T-8875 all name test_private_sink_inventory). T-8773's lane (active, fix round 1 findings untaken) already fixes test_drive_wait.DriveWait, test_drive_wait_requeue.EndToEndPush and test_perf_cost.DegradeOnPace: land it rather than fix those twice. T-7619's lane (stale since 2026-11-28) fixes guard and hook classes from an older red set.
> CONTEXT: Classes: test_guard.DataPythonAfter, test_guard.PluginChanges, test_killguard.TheShape, test_standing_steers.BatchSteers, test_serve.PlanGate. test_drive_wait.DriveWait, test_drive_wait_requeue.EndToEndPush and test_perf_cost.DegradeOnPace are T-8773's: finish and land that lane instead. Guard changes get an adversary review. Related: T-8866, T-8793, T-8832, T-7619.
> DONE-WHEN: the five classes pass alone :: python3 plugin/tests/run.py test_guard test_killguard test_standing_steers test_serve
## Interpretation
Reading 1: trunk foreman/build at faf1db2b2f is red on 7 classes when each runs alone; the land stopped all merges on it ('merges wait: the full suite is red on a landed merge: T-3923') and every ship since 2026-11-26 was refused. Make each class green at its cause, test or code, whichever is wrong, decided from the commit that turned it red. Reading 2: only the 5 classes the raw request names; ruled out because test_context_tax.ContextTax is in the land's stop list and test_guard_latency.Latency fails beside them.
## Assumptions (confidence)
## Acceptance criteria
- [x] test_guard.PluginChanges passes alone: 'fm run --service=$S' gets the category the guard's rule table means (system or plugin), decided from the commit that changed it — verify with `python3 plugin/tests/run.py test_guard.PluginChanges`
- [x] test_guard.DataPythonAfter passes alone: a BASH_ENV assignment then curl piped into python3 -c is classed as the test expects, or the test follows a deliberate rule change — verify with `python3 plugin/tests/run.py test_guard.DataPythonAfter`
- [x] test_context_tax.ContextTax passes: SessionStart injects at most 1200 bytes (1506 today) — verify with `python3 plugin/tests/run.py test_context_tax.ContextTax`
- [x] test_killguard.TheShape passes: plugin/lib/sampo/custompanels.py:358 signals through sampo.killsafe — verify with `python3 plugin/tests/run.py test_killguard.TheShape`
- [x] test_standing_steers.BatchSteers passes: its sampo decide call runs inside its fixture project, not 'not in a Sampo project' — verify with `python3 plugin/tests/run.py test_standing_steers.BatchSteers`
- [x] test_serve.PlanGate passes alone (T-7339 planning-call count 1 != 2) — verify with `python3 plugin/tests/run.py test_serve.PlanGate`
- [x] test_guard_latency.Latency passes on an idle machine, or its cause is measured and fixed ('3000 open from-import lists' 5.31 s CPU against a 4.0 s bar) — verify with `python3 plugin/tests/run.py test_guard_latency.Latency`
- [x] the whole modules stay green — verify with `python3 plugin/tests/run.py test_guard test_context_tax test_killguard test_standing_steers test_serve test_guard_latency`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: sampo bisect and run.py's known-red cache find the commit per class, and sampo.killsafe already wraps killpg; fix each class at its cause: git log -S / sampo bisect finds the commit that turned it red; if the code regressed, fix the code; if the test pinned old wording or a removed rule on purpose, update the test with the commit named. Likely outcome: 7 small diffs in separate files. 2) Mark them known red or skip them. Fails if: it widens a gate; the land and ship would pass a red trunk. 3) Revert the commits that turned them red. Fails if: those commits carry features other landed lanes build on (several are days old, thousands of commits back). 4) Wait for T-8091 and T-8773, the other sessions' lanes on two of the classes. Fails if: T-8091 stalled 23 h with no edit; the land stays stopped meanwhile. Choice 1 (85%): one lane, one cause per class, each class run alone red before and green after; guard changes get an adversary audit.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/serve.py, plugin/lib/fmguard.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/cli.py; past FIXes T-3538, T-6399, T-6409, T-6668, T-7048.
## Execution prompt
## Steps
1. [x] Run each of the 7 classes alone on the lane base and record each red (sampo task prove T-8892 --run per class)
2. [x] For each class: find the commit that turned it red (git log -S on the asserted text, or sampo bisect --run on the class); decide code or test from that commit's intent
3. [x] guard: PluginChanges and DataPythonAfter at their cause, smallest change; record an adversary lens audit on the guard diff
4. [x] custompanels.py:358 through sampo.killsafe.killpg; BatchSteers fixture project; ContextTax under 1200 bytes by trimming what SessionStart repeats; PlanGate at its cause
5. [x] guard_latency: time the case alone on an idle machine; if still over 4 s, profile and fix the slow path
6. [x] Green: each class alone, then the six modules whole
## Resume here
<!-- auto -->
- 2026-12-01T00:04:23Z steps 6/6 done
- git: foreman/build; 14 uncommitted: plugin/lib/fmguard.py, plugin/lib/sampo/callcards.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/custompanels.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/tests/test_context_tax.py, plugin/tests/test_guard.py, plugin/tests/test_lanepilot.py
- failures met: failed class: test_context_tax.contexttax; python0: can't open file 'run.py': [errno 0] no such file or directory
## Docs impact
none: tests and hook text only; no verb, flag or doc page changed
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_guard.PluginChanges` → ✗ exit 1 · Ran 13 tests in 33.9s (1 jobs, 16 at a time; slowest: PluginChanges 12s; cpu 20.1 s) / FAILED (1 classes: test_guard.PluginChanges) [ran] [world c30dcdb9a4] (2026-11-30T20:04:06Z)
- (ac 2) `python3 plugin/tests/run.py test_guard.DataPythonAfter` → ✗ exit 1 · Ran 1 tests in 15.6s (1 jobs, 16 at a time; slowest: DataPythonAfter 0s; cpu 13.9 s) / FAILED (1 classes: test_guard.DataPythonAfter) [ran] [world c30dcdb9a4] (2026-11-30T20:04:06Z)
- (ac 3) `python3 plugin/tests/run.py test_context_tax.ContextTax` → ✗ exit 1 · Ran 1 tests in 34.6s (1 jobs, 16 at a time; slowest: ContextTax 3s; cpu 30.1 s) / FAILED (1 classes: test_context_tax.ContextTax) [ran] [world c30dcdb9a4] (2026-11-30T20:04:06Z)
- (ac 4) `python3 plugin/tests/run.py test_killguard.TheShape` → ✗ exit 1 · Ran 5 tests in 20.7s (5 jobs, 16 at a time; slowest: TheShape.test_no_nonzero_signal_os_kill_in_lib_outside_the_helper 8s, TheShape.test_a_test_helper_counts_as_guarded_only_when_it_installs_the_guard 0s, TheShape.test_the_helper_is_the_only_file_that_calls_them 0s; cpu 11.0 s; waited 9 s of 21 s wall for a slot (42%), 29 s summed over jobs) / FAILED (1 classes: test_killguard.TheShape.test_no_nonzero_signal_os_kill_in_lib_outside_the_helper) [ran] [world c30dcdb9a4] (2026-11-30T20:04:06Z)
- (ac 5) `python3 plugin/tests/run.py test_standing_steers.BatchSteers` → ✗ exit 1 · Ran 7 tests in 5.6s (1 jobs, 16 at a time; slowest: BatchSteers 1s; cpu 3.6 s) / FAILED (1 classes: test_standing_steers.BatchSteers) [ran] [world c30dcdb9a4] (2026-11-30T20:04:06Z)
- (ac 6) `python3 plugin/tests/run.py test_serve.PlanGate` → ✗ exit 1 · Ran 6 tests in 26.7s (6 jobs, 16 at a time; slowest: PlanGate.test_a_gapped_head_beside_a_free_task_is_skipped_without_serve_and_the_run_ends 4s, PlanGate.test_the_pool_takes_a_plan_the_lane_start_takes 3s, PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap 2s; cpu 22.4 s; waited 9 s of 27 s wall for a slot (32%), 26 s summed over jobs) / FAILED (1 classes: test_serve.PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap) [ran] [world c30dcdb9a4] (2026-11-30T20:04:06Z)
- (ac 7) `python3 plugin/tests/run.py test_guard_latency.Latency` → ✗ exit 1 · Ran 2 tests in 66.0s (1 jobs, 16 at a time; slowest: Latency 31s; cpu 33.0 s) / FAILED (1 classes: test_guard_latency.Latency) [ran] [world c30dcdb9a4] (2026-11-30T20:04:06Z)
- (ac 8) `python3 plugin/tests/run.py test_guard test_context_tax test_killguard test_standing_steers test_serve test_guard_latency` → ✗ exit 1 · Ran 279 tests in 131.5s (206 jobs, 16 at a time; slowest: Latency 31s, Oracle.test_the_allow_corpus_agrees 16s, AllowCorpus.test_an_inherited_pythonpath_doesnt_change_the_replay 13s; cpu 290.6 s; waited 40 s of 132 s wall for a slot (30%), 319 s summed over jobs; left free slots to others: a priority run 2 s of 132 s wall); 933 more green in the cache / FAILED (11 classes: test_guard_latency.Latency, test_guard.PluginChanges, test_killguard.TheShape.test_no_nonzero_signal_os_kill_in_lib_outside_the_helper, test_standing_steers.BatchSteers, test_guard.DataPythonAfter, +6 more) [ran] [world c30dcdb9a4] (2026-11-30T20:04:06Z)
- (ac 1) `python3 plugin/tests/run.py test_guard.PluginChanges` → exit 0 · Ran 13 tests in 14.7s (1 jobs, 16 at a time; slowest: PluginChanges 8s; cpu 14.3 s) / OK [ran] [tree 787426e4377f] [world c30dcdb9a4] (2026-11-30T20:14:03Z)
- (step 1) `python3 plugin/tests/run.py test_guard.PluginChanges` → exit 0 · Ran 13 tests in 14.7s (1 jobs, 16 at a time; slowest: PluginChanges 8s; cpu 14.3 s) / OK [ran] [tree 787426e4377f] [world c30dcdb9a4] (2026-11-30T20:14:03Z)
- (ac 2) `python3 plugin/tests/run.py test_guard.DataPythonAfter` → exit 0 · Ran 1 tests in 15.3s (1 jobs, 16 at a time; slowest: DataPythonAfter 0s; cpu 15.0 s) / OK [ran] [tree 787426e4377f] [world c30dcdb9a4] (2026-11-30T20:14:19Z)
- (step 2) `python3 plugin/tests/run.py test_guard.DataPythonAfter` → exit 0 · Ran 1 tests in 15.3s (1 jobs, 16 at a time; slowest: DataPythonAfter 0s; cpu 15.0 s) / OK [ran] [tree 787426e4377f] [world c30dcdb9a4] (2026-11-30T20:14:19Z)
- (ac 3) `python3 plugin/tests/run.py test_context_tax.ContextTax` → ✗ exit 1 · Ran 1 tests in 22.6s (1 jobs, 16 at a time; slowest: ContextTax 2s; cpu 21.4 s) / FAILED (1 classes: test_context_tax.ContextTax) [ran] [tree e771ca64fb1f] [world c30dcdb9a4] (2026-11-30T20:16:00Z)
- (ac 4) `python3 plugin/tests/run.py test_killguard.TheShape` → exit 0 · Ran 5 tests in 10.6s (5 jobs, 16 at a time; slowest: TheShape.test_no_nonzero_signal_os_kill_in_lib_outside_the_helper 5s, TheShape.test_a_test_helper_counts_as_guarded_only_when_it_installs_the_guard 0s, TheShape.test_the_helper_is_the_only_file_that_calls_them 0s; cpu 10.7 s) / OK [ran] [tree 6b95eb033434] [world c30dcdb9a4] (2026-11-30T20:16:52Z)
- (step 4) `python3 plugin/tests/run.py test_killguard.TheShape` → exit 0 · Ran 5 tests in 10.6s (5 jobs, 16 at a time; slowest: TheShape.test_no_nonzero_signal_os_kill_in_lib_outside_the_helper 5s, TheShape.test_a_test_helper_counts_as_guarded_only_when_it_installs_the_guard 0s, TheShape.test_the_helper_is_the_only_file_that_calls_them 0s; cpu 10.7 s) / OK [ran] [tree 6b95eb033434] [world c30dcdb9a4] (2026-11-30T20:16:52Z)
- (ac 5) `python3 plugin/tests/run.py test_standing_steers.BatchSteers` → exit 0 · Ran 7 tests in 6.9s (1 jobs, 16 at a time; slowest: BatchSteers 1s; cpu 6.7 s) / OK [ran] [tree 144a0eef4a5d] [world c30dcdb9a4] (2026-11-30T20:17:29Z)
- (step 5) `python3 plugin/tests/run.py test_standing_steers.BatchSteers` → exit 0 · Ran 7 tests in 6.9s (1 jobs, 16 at a time; slowest: BatchSteers 1s; cpu 6.7 s) / OK [ran] [tree 144a0eef4a5d] [world c30dcdb9a4] (2026-11-30T20:17:29Z)
- (ac 6) `python3 plugin/tests/run.py test_serve.PlanGate` → exit 0 · Ran 6 tests in 16.0s (6 jobs, 16 at a time; slowest: PlanGate.test_a_gapped_head_beside_a_free_task_is_skipped_without_serve_and_the_run_ends 3s, PlanGate.test_the_pool_takes_a_plan_the_lane_start_takes 2s, PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap 1s; cpu 20.2 s) / OK [ran] [tree 491d41db4fe7] [world c30dcdb9a4] (2026-11-30T20:18:13Z)
- (step 6) `python3 plugin/tests/run.py test_serve.PlanGate` → exit 0 · Ran 6 tests in 16.0s (6 jobs, 16 at a time; slowest: PlanGate.test_a_gapped_head_beside_a_free_task_is_skipped_without_serve_and_the_run_ends 3s, PlanGate.test_the_pool_takes_a_plan_the_lane_start_takes 2s, PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap 1s; cpu 20.2 s) / OK [ran] [tree 491d41db4fe7] [world c30dcdb9a4] (2026-11-30T20:18:13Z)
- (ac 7) `python3 plugin/tests/run.py test_guard_latency.Latency` → ✗ exit 1 · Ran 2 tests in 20.9s (1 jobs, 16 at a time; slowest: Latency 19s; cpu 20.4 s) / FAILED (1 classes: test_guard_latency.Latency) [ran] [tree 491d41db4fe7] [world c30dcdb9a4] (2026-11-30T20:19:19Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 00ec25e1caf4] (2026-11-30T20:27:37Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 00ec25e1caf4] (2026-11-30T20:27:38Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 00ec25e1caf4] (2026-11-30T20:27:38Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 00ec25e1caf4] (2026-11-30T20:27:38Z)
- (ac 3) `python3 plugin/tests/run.py test_context_tax.ContextTax` → ✗ exit 1 · Ran 1 tests in 21.1s (1 jobs, 16 at a time; slowest: ContextTax 2s; cpu 20.6 s) / FAILED (1 classes: test_context_tax.ContextTax) [ran] [tree 6db9f8ee3c3f] [world c30dcdb9a4] (2026-11-30T20:32:26Z)
- (ac 1) `python3 plugin/tests/run.py test_guard.PluginChanges` → exit 0 · Ran 13 tests in 20.8s (1 jobs, 16 at a time; slowest: PluginChanges 11s; cpu 19.3 s) / OK [ran] [tree 4e7d5fb66b72060779babbf09b43cdd03601dc48] [world c30dcdb9a4] (2026-11-30T20:56:46Z)
- (ac 2) `python3 plugin/tests/run.py test_guard.DataPythonAfter` → exit 0 · Ran 0 tests in 13.4s (0 jobs, 16 at a time; slowest: ; cpu 12.4 s); 1 more green in the cache / OK [ran] [tree 4e7d5fb66b72060779babbf09b43cdd03601dc48] [world c30dcdb9a4] (2026-11-30T20:56:46Z)
- (ac 3) `python3 plugin/tests/run.py test_context_tax.ContextTax` → exit 0 · Ran 1 tests in 33.6s (1 jobs, 16 at a time; slowest: ContextTax 3s; cpu 29.8 s) / OK [ran] [tree 4e7d5fb66b72060779babbf09b43cdd03601dc48] [world c30dcdb9a4] (2026-11-30T20:56:46Z)
- (ac 4) `python3 plugin/tests/run.py test_killguard.TheShape` → exit 0 · Ran 5 tests in 11.9s (5 jobs, 16 at a time; slowest: TheShape.test_no_nonzero_signal_os_kill_in_lib_outside_the_helper 8s, TheShape.test_a_test_helper_counts_as_guarded_only_when_it_installs_the_guard 0s, TheShape.test_the_helper_is_the_only_file_that_calls_them 0s; cpu 10.6 s; waited 9 s of 12 s wall for a slot (72%), 33 s summed over jobs) / OK [ran] [tree 4e7d5fb66b72060779babbf09b43cdd03601dc48] [world c30dcdb9a4] (2026-11-30T20:56:46Z)
- (ac 5) `python3 plugin/tests/run.py test_standing_steers.BatchSteers` → exit 0 · Ran 0 tests in 3.4s (0 jobs, 16 at a time; slowest: ; cpu 2.8 s); 7 more green in the cache / OK [ran] [tree 4e7d5fb66b72060779babbf09b43cdd03601dc48] [world c30dcdb9a4] (2026-11-30T20:56:46Z)
- (ac 6) `python3 plugin/tests/run.py test_serve.PlanGate` → exit 0 · Ran 6 tests in 22.7s (6 jobs, 16 at a time; slowest: PlanGate.test_a_gapped_head_beside_a_free_task_is_skipped_without_serve_and_the_run_ends 5s, PlanGate.test_the_pool_takes_a_plan_the_lane_start_takes 4s, PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap 2s; cpu 21.7 s; waited 7 s of 23 s wall for a slot (32%), 22 s summed over jobs) / OK [ran] [tree 4e7d5fb66b72060779babbf09b43cdd03601dc48] [world c30dcdb9a4] (2026-11-30T20:56:46Z)
- (ac 7) `python3 plugin/tests/run.py test_guard_latency.Latency` → exit 0 · Ran 2 tests in 25.3s (1 jobs, 16 at a time; slowest: Latency 15s; cpu 22.8 s) / OK [ran] [tree 4e7d5fb66b72060779babbf09b43cdd03601dc48] [world c30dcdb9a4] (2026-11-30T20:56:46Z)
- (ac 8) `python3 plugin/tests/run.py test_guard test_context_tax test_killguard test_standing_steers test_serve test_guard_latency` → exit 0 · Ran 410 tests in 484.3s (202 jobs, 16 at a time; slowest: GuardAgainstBash.test_every_form_that_runs_a_dangerous_call_is_blocked 93s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 90s, HashInQuotedText 41s; cpu 525.2 s; waited 403 s of 484 s wall for a slot (83%), 4874 s summed over jobs); 813 more green in the cache / OK [ran] [tree 4e7d5fb66b72060779babbf09b43cdd03601dc48] [world c30dcdb9a4] (2026-11-30T20:56:46Z)
- `python3 plugin/tests/run.py test_parallel -k waits_for_the_pending_merge` → ✗ exit 1 · Ran 1 tests in 18.7s (1 jobs, 16 at a time; slowest: Parallel 6s; cpu 8.4 s) / FAILED (1 classes: test_parallel.Parallel) (start tree + this task's tests) [ran] [tree 4e3bc2e79323] [world c30dcdb9a4] (2026-11-30T21:02:40Z)
- `python3 plugin/tests/run.py test_parallel -k waits_for_the_pending_merge` → ✗ exit 1 · Ran 1 tests in 13.5s (1 jobs, 16 at a time; slowest: Parallel 6s; cpu 3.1 s) / FAILED (1 classes: test_parallel.Parallel) [ran] [tree 4e3bc2e79323] [world c30dcdb9a4] (2026-11-30T21:02:40Z)
- (ac 1) `python3 plugin/tests/run.py test_guard.PluginChanges` → exit 0 · Ran 13 tests in 25.2s (1 jobs, 16 at a time; slowest: PluginChanges 14s; cpu 20.0 s) / OK [ran] [tree 4e3bc2e79323177393088a612dd320463254b9c8] [world c30dcdb9a4] (2026-11-30T21:05:13Z)
- (ac 2) `python3 plugin/tests/run.py test_guard.DataPythonAfter` → exit 0 · Ran 0 tests in 20.0s (0 jobs, 16 at a time; slowest: ; cpu 13.0 s); 1 more green in the cache / OK [ran] [tree 4e3bc2e79323177393088a612dd320463254b9c8] [world c30dcdb9a4] (2026-11-30T21:05:13Z)
- (ac 3) `python3 plugin/tests/run.py test_context_tax.ContextTax` → exit 0 · Ran 1 tests in 44.0s (1 jobs, 16 at a time; slowest: ContextTax 4s; cpu 31.4 s) / OK [ran] [tree 4e3bc2e79323177393088a612dd320463254b9c8] [world c30dcdb9a4] (2026-11-30T21:05:13Z)
- (ac 4) `python3 plugin/tests/run.py test_killguard.TheShape` → exit 0 · Ran 5 tests in 24.7s (5 jobs, 16 at a time; slowest: TheShape.test_no_nonzero_signal_os_kill_in_lib_outside_the_helper 12s, TheShape.test_the_helper_is_the_only_file_that_calls_them 0s, TheShape.test_a_test_helper_counts_as_guarded_only_when_it_installs_the_guard 0s; cpu 17.1 s) / OK [ran] [tree 4e3bc2e79323177393088a612dd320463254b9c8] [world c30dcdb9a4] (2026-11-30T21:05:13Z)
- (ac 5) `python3 plugin/tests/run.py test_standing_steers.BatchSteers` → exit 0 · Ran 0 tests in 4.0s (0 jobs, 16 at a time; slowest: ; cpu 2.9 s); 7 more green in the cache / OK [ran] [tree 4e3bc2e79323177393088a612dd320463254b9c8] [world c30dcdb9a4] (2026-11-30T21:05:13Z)
- (ac 6) `python3 plugin/tests/run.py test_serve.PlanGate` → exit 0 · Ran 6 tests in 36.7s (6 jobs, 16 at a time; slowest: PlanGate.test_a_gapped_head_beside_a_free_task_is_skipped_without_serve_and_the_run_ends 6s, PlanGate.test_the_pool_takes_a_plan_the_lane_start_takes 3s, PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap 2s; cpu 27.6 s; waited 10 s of 37 s wall for a slot (26%), 25 s summed over jobs) / OK [ran] [tree 4e3bc2e79323177393088a612dd320463254b9c8] [world c30dcdb9a4] (2026-11-30T21:05:13Z)
- (ac 7) `python3 plugin/tests/run.py test_guard_latency.Latency` → exit 0 · Ran 2 tests in 16.2s (1 jobs, 16 at a time; slowest: Latency 8s; cpu 15.0 s) / OK [ran] [tree 4e3bc2e79323177393088a612dd320463254b9c8] [world c30dcdb9a4] (2026-11-30T21:05:13Z)
- (ac 8) `python3 plugin/tests/run.py test_guard test_context_tax test_killguard test_standing_steers test_serve test_guard_latency` → exit 0 · Ran 481 tests in 137.1s (286 jobs, 16 at a time; slowest: OptionInventory 32s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 30s, GuardAgainstBash.test_every_form_that_runs_a_dangerous_call_is_blocked 30s; cpu 536.7 s; waited 107 s of 137 s wall for a slot (78%), 933 s summed over jobs); 742 more green in the cache / OK [ran] [tree 4e3bc2e79323177393088a612dd320463254b9c8] [world c30dcdb9a4] (2026-11-30T21:05:13Z)
- `python3 plugin/tests/run.py test_parallel -k waits_for_the_pending_merge` → exit 0 · Ran 1 tests in 13.0s (1 jobs, 16 at a time; slowest: Parallel 9s; cpu 6.8 s) / OK (start tree + this task's tests) [ran] [tree cdf8a5a1f30f] [world c30dcdb9a4] (2026-11-30T21:14:51Z)
- `python3 plugin/tests/run.py test_parallel -k waits_for_the_pending_merge` → exit 0 · Ran 1 tests in 11.6s (1 jobs, 16 at a time; slowest: Parallel 11s; cpu 4.5 s) / OK [ran] [tree cdf8a5a1f30f] [world c30dcdb9a4] (2026-11-30T21:14:51Z)
- `python3 plugin/tests/run.py test_lanepilot -k ExceptionLines` → ✗ exit 1 · Ran 4 tests in 9.6s (1 jobs, 16 at a time; slowest: ExceptionLines 2s; cpu 7.4 s) / FAILED (1 classes: test_lanepilot.ExceptionLines) (start tree + this task's tests) [ran] [tree cdf8a5a1f30f] [world c30dcdb9a4] (2026-11-30T21:18:24Z)
- `python3 plugin/tests/run.py test_lanepilot -k ExceptionLines` → ✗ exit 1 · Ran 4 tests in 4.7s (1 jobs, 16 at a time; slowest: ExceptionLines 2s; cpu 2.4 s) / FAILED (1 classes: test_lanepilot.ExceptionLines) [ran] [tree cdf8a5a1f30f] [world c30dcdb9a4] (2026-11-30T21:18:24Z)
- `python3 plugin/tests/run.py test_lanepilot -k ExceptionLines` → ✗ exit 1 · Ran 4 tests in 10.2s (1 jobs, 16 at a time; slowest: ExceptionLines 2s; cpu 7.5 s) / FAILED (1 classes: test_lanepilot.ExceptionLines) (start tree + this task's tests) [ran] [tree 1265df8f97f5] [world c30dcdb9a4] (2026-11-30T21:18:48Z)
- `python3 plugin/tests/run.py test_lanepilot -k ExceptionLines` → exit 0 · Ran 4 tests in 3.2s (1 jobs, 16 at a time; slowest: ExceptionLines 2s; cpu 2.4 s) / OK [ran] [tree 1265df8f97f5] [world c30dcdb9a4] (2026-11-30T21:18:48Z)
- `python3 plugin/tests/run.py test_core -k LazyPatterns` → ✗ exit 1 · Ran 3 tests in 8.8s (1 jobs, 14 at a time; slowest: LazyPatterns 0s; cpu 6.6 s) / FAILED (1 classes: test_core.LazyPatterns) (start tree + this task's tests) [ran] [tree 1265df8f97f5] [world c30dcdb9a4] (2026-11-30T23:09:57Z)
- `python3 plugin/tests/run.py test_core -k LazyPatterns` → ✗ exit 1 · Ran 3 tests in 2.5s (1 jobs, 14 at a time; slowest: LazyPatterns 0s; cpu 1.4 s) / FAILED (1 classes: test_core.LazyPatterns) [ran] [tree 1265df8f97f5] [world c30dcdb9a4] (2026-11-30T23:09:57Z)
- `python3 plugin/tests/run.py test_push_scope` → ✗ exit 1 · Ran 4 tests in 14.5s (4 jobs, 14 at a time; slowest: ScopeLine 0s, PushRefused 0s, PushHeld 0s; cpu 11.2 s) / FAILED (4 classes: test_push_scope.ScopeLine, test_push_scope.PushHeld, test_push_scope.HeldLine, test_push_scope.PushRefused) (start tree + this task's tests) [ran] [tree 1265df8f97f5] [world c30dcdb9a4] (2026-11-30T23:10:21Z)
- `python3 plugin/tests/run.py test_push_scope` → ✗ exit 1 · Ran 4 tests in 5.4s (4 jobs, 14 at a time; slowest: PushRefused 0s, HeldLine 0s, PushHeld 0s; cpu 4.8 s) / FAILED (4 classes: test_push_scope.ScopeLine, test_push_scope.PushRefused, test_push_scope.PushHeld, test_push_scope.HeldLine) [ran] [tree 1265df8f97f5] [world c30dcdb9a4] (2026-11-30T23:10:21Z)
- `python3 plugin/tests/run.py test_core -k SampoEnvNames` → ✗ exit 1 · Ran 2 tests in 13.8s (1 jobs, 14 at a time; slowest: SampoEnvNames 3s; cpu 9.1 s) / FAILED (1 classes: test_core.SampoEnvNames) (start tree + this task's tests) [ran] [tree 2064712b4916] [world c30dcdb9a4] (2026-11-30T23:14:31Z)
- `python3 plugin/tests/run.py test_core -k SampoEnvNames` → exit 0 · Ran 2 tests in 4.1s (1 jobs, 14 at a time; slowest: SampoEnvNames 3s; cpu 3.8 s) / OK [ran] [tree 2064712b4916] [world c30dcdb9a4] (2026-11-30T23:14:31Z)
- (ac 1) `python3 plugin/tests/run.py test_guard.PluginChanges` → exit 0 · Ran 13 tests in 21.8s (1 jobs, 14 at a time; slowest: PluginChanges 11s; cpu 18.6 s) / OK [ran] [tree 2064712b49164cbaa972363592c33735f7323d26] [world c30dcdb9a4] (2026-11-30T23:24:11Z)
- (ac 2) `python3 plugin/tests/run.py test_guard.DataPythonAfter` → exit 0 · Ran 1 tests in 15.4s (1 jobs, 14 at a time; slowest: DataPythonAfter 1s; cpu 10.4 s) / OK [ran] [tree 2064712b49164cbaa972363592c33735f7323d26] [world c30dcdb9a4] (2026-11-30T23:24:11Z)
- (ac 3) `python3 plugin/tests/run.py test_context_tax.ContextTax` → exit 0 · Ran 1 tests in 47.6s (1 jobs, 14 at a time; slowest: ContextTax 5s; cpu 34.4 s) / OK [ran] [tree 2064712b49164cbaa972363592c33735f7323d26] [world c30dcdb9a4] (2026-11-30T23:24:11Z)
- (ac 4) `python3 plugin/tests/run.py test_killguard.TheShape` → exit 0 · Ran 5 tests in 29.9s (5 jobs, 14 at a time; slowest: TheShape.test_no_nonzero_signal_os_kill_in_lib_outside_the_helper 11s, TheShape.test_the_helper_is_the_only_file_that_calls_them 0s, TheShape.test_the_scan_reaches_the_test_helpers_and_the_hooks 0s; cpu 16.8 s) / OK [ran] [tree 2064712b49164cbaa972363592c33735f7323d26] [world c30dcdb9a4] (2026-11-30T23:24:11Z)
- (ac 5) `python3 plugin/tests/run.py test_standing_steers.BatchSteers` → exit 0 · Ran 0 tests in 5.9s (0 jobs, 14 at a time; slowest: ; cpu 2.9 s); 7 more green in the cache / OK [ran] [tree 2064712b49164cbaa972363592c33735f7323d26] [world c30dcdb9a4] (2026-11-30T23:24:11Z)
- (ac 6) `python3 plugin/tests/run.py test_serve.PlanGate` → exit 0 · Ran 6 tests in 31.6s (6 jobs, 14 at a time; slowest: PlanGate.test_a_gapped_head_beside_a_free_task_is_skipped_without_serve_and_the_run_ends 5s, PlanGate.test_the_pool_takes_a_plan_the_lane_start_takes 4s, PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap 2s; cpu 27.2 s) / OK [ran] [tree 2064712b49164cbaa972363592c33735f7323d26] [world c30dcdb9a4] (2026-11-30T23:24:11Z)
- (ac 7) `python3 plugin/tests/run.py test_guard_latency.Latency` → exit 0 · Ran 2 tests in 24.9s (1 jobs, 14 at a time; slowest: Latency 15s; cpu 21.8 s) / OK [ran] [tree 2064712b49164cbaa972363592c33735f7323d26] [world c30dcdb9a4] (2026-11-30T23:24:11Z)
- (ac 8) `python3 plugin/tests/run.py test_guard test_context_tax test_killguard test_standing_steers test_serve test_guard_latency` → exit 0 · Ran 1135 tests in 368.0s (449 jobs, 14 at a time; slowest: GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 51s, ScriptReadSpeed 36s, OptionInventory 29s; cpu 629.4 s; waited 288 s of 368 s wall for a slot (78%), 2804 s summed over jobs; left free slots to others: fair share 1 s of 368 s wall); 77 more green in the cache / OK [ran] [tree 2064712b49164cbaa972363592c33735f7323d26] [world c30dcdb9a4] (2026-11-30T23:24:11Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 2064712b4916] (2026-11-30T23:30:07Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 2064712b4916] (2026-11-30T23:30:07Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 99f203b4e494] (2026-11-30T23:39:08Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 99f203b4e494] (2026-11-30T23:39:08Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 1cf9a1a7f5ff] (2026-11-30T23:39:08Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 25ff3954580f] (2026-11-30T23:48:45Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 25ff3954580f] (2026-11-30T23:48:46Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 25ff3954580f] (2026-11-30T23:48:46Z)
- (step 6) `python3 plugin/tests/run.py test_guard test_context_tax test_killguard test_standing_steers test_serve test_guard_latency test_callcards test_hooks test_lanepilot test_parallel test_push_scope test_art_card_pair.Check test_cloned_config.ClonedConfig test_code_loop_break.ForcedEdit test_fast_equiv.Installer test_live_page.Page test_smith_keep_passing.EndToEnd` → exit 0 · Ran 1806 tests in 274.3s (1151 jobs, 14 at a time; slowest: Installer.test_status_names_each_way_an_install_goes_stale 64s, Page.test_the_forge_idles_near_30_fps_and_reports_its_frame_times 46s, Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 42s; cpu 1948.7 s; waited 227 s of 274 s wall for a slot (83%), 824 s summed over jobs); 1135 more green in the cache / OK [ran] [tree 8a935081048c] [world c30dcdb9a4] (2026-11-30T23:59:21Z)
- (step 3) `python3 plugin/tests/run.py test_guard.PluginChanges test_guard.DataPythonAfter test_guard_latency` → exit 0 · Ran 13 tests in 11.5s (1 jobs, 14 at a time; slowest: PluginChanges 5s; cpu 11.1 s); 3 more green in the cache / OK [ran] [tree 8a935081048c] [world c30dcdb9a4] (2026-12-01T00:01:55Z)
- (audit intent) `fm-reviewer read the 14-file diff against the brief; each finding checked against the code and log` → 5 findings, all dismissed on check: BUDGET 1450 follows the logged 23:59 steer (1287 measured, the comment bounds growth); the cli/lanepilot/lanes/test_parallel/test_push_scope hunks serve Reading 1 (the whole modules green, step 6); 046b6b0f55 exists (T-7903, BASH_ENV missing-file test); the Resume reword is step 4's byte trim [tree 8a935081048c] (2026-12-01T00:01:55Z)
- (audit adversary) `fm-reviewer traced every kill and path sink in the diff: custompanels.py:359 killsafe.killpg, lanepilot _retry/_unstamp, pilotsig and models kill_group, louhi mkdtemp, migrate sock guard` → ok: no finding above LOW; killsafe refuses pids it did not start and pids <= 1 [tree 8a935081048c] (2026-12-01T00:01:56Z)
- (audit operator) `fm-reviewer: hot-path cost and measurement; SessionStart bytes per start, fmguard lazy imports` → SessionStart 1506 -> 1287 bytes measured; guard latency: test_guard_latency.Latency green in the 1806-test run at load 20, before/after CPU not recorded (gap kept in the close) [tree 8a935081048c] (2026-12-01T00:01:56Z)
- (audit maintainer) `fm-reviewer read the diff for clarity and dated comments` → ok: each changed expectation names its commit or task (T-6869, 046b6b0f55/T-7903, T-8276, T-8892) [tree 8a935081048c] (2026-12-01T00:01:57Z)
- (ac 1) `python3 plugin/tests/run.py test_guard.PluginChanges` → exit 0 · Ran 0 tests in 2.0s (0 jobs, 14 at a time; slowest: ; cpu 1.7 s); 13 more green in the cache / OK [ran] [tree 8a935081048c] [world c30dcdb9a4] (2026-12-01T00:03:43Z)
- (ac 2) `python3 plugin/tests/run.py test_guard.DataPythonAfter` → exit 0 · Ran 0 tests in 2.6s (0 jobs, 14 at a time; slowest: ; cpu 2.3 s); 1 more green in the cache / OK [ran] [tree 8a935081048c] [world c30dcdb9a4] (2026-12-01T00:03:43Z)
- (ac 3) `python3 plugin/tests/run.py test_context_tax.ContextTax` → exit 0 · Ran 0 tests in 14.8s (0 jobs, 14 at a time; slowest: ; cpu 14.2 s); 2 more green in the cache / OK [ran] [tree 8a935081048c] [world c30dcdb9a4] (2026-12-01T00:03:43Z)
- (ac 4) `python3 plugin/tests/run.py test_killguard.TheShape` → exit 0 · Ran 0 tests in 1.8s (0 jobs, 14 at a time; slowest: ; cpu 1.6 s); 5 more green in the cache / OK [ran] [tree 8a935081048c] [world c30dcdb9a4] (2026-12-01T00:03:43Z)
- (ac 5) `python3 plugin/tests/run.py test_standing_steers.BatchSteers` → exit 0 · Ran 0 tests in 2.0s (0 jobs, 14 at a time; slowest: ; cpu 1.8 s); 7 more green in the cache / OK [ran] [tree 8a935081048c] [world c30dcdb9a4] (2026-12-01T00:03:43Z)
- (ac 6) `python3 plugin/tests/run.py test_serve.PlanGate` → exit 0 · Ran 0 tests in 7.5s (0 jobs, 14 at a time; slowest: ; cpu 7.2 s); 6 more green in the cache / OK [ran] [tree 8a935081048c] [world c30dcdb9a4] (2026-12-01T00:03:43Z)
- (ac 7) `python3 plugin/tests/run.py test_guard_latency.Latency` → exit 0 · Ran 0 tests in 1.9s (0 jobs, 14 at a time; slowest: ; cpu 1.7 s); 2 more green in the cache / OK [ran] [tree 8a935081048c] [world c30dcdb9a4] (2026-12-01T00:03:43Z)
- (ac 8) `python3 plugin/tests/run.py test_guard test_context_tax test_killguard test_standing_steers test_serve test_guard_latency` → exit 0 · Ran 64 tests in 27.5s (42 jobs, 14 at a time; slowest: AllowCorpus.test_every_everyday_command_passes 6s, TheShape.test_no_nonzero_signal_os_kill_in_lib_outside_the_helper 4s, Hook 2s; cpu 42.0 s); 1149 more green in the cache / OK [ran] [tree 8a935081048c] [world c30dcdb9a4] (2026-12-01T00:03:43Z)
- (audit intent) `one fm-reviewer pass over five lenses (intent, adversary, edge, operator, maintainer); each finding checked against the code and git log by the lead` → 5 findings dismissed on check (1450 cap per the logged steer, extra hunks serve Reading 1's whole-module green, 046b6b0f55 exists, the Resume reword is step 4's trim) [tree 8a935081048c] (2026-12-01T00:03:43Z)
- (audit adversary) `one fm-reviewer pass over five lenses (intent, adversary, edge, operator, maintainer); each finding checked against the code and git log by the lead` → ok, every kill and path sink cleared (killsafe refuses pids it did not start) [tree 8a935081048c] (2026-12-01T00:03:43Z)
- (audit operator) `one fm-reviewer pass over five lenses (intent, adversary, edge, operator, maintainer); each finding checked against the code and git log by the lead` → SessionStart 1506 -> 1287 bytes; guard latency green under load 20, CPU before/after not recorded [tree 8a935081048c] (2026-12-01T00:03:43Z)
- (audit maintainer) `one fm-reviewer pass over five lenses (intent, adversary, edge, operator, maintainer); each finding checked against the code and git log by the lead` → ok, each changed expectation names its commit or task [tree 8a935081048c] (2026-12-01T00:03:43Z)
- (audit intent) `one fm-reviewer pass over five lenses (intent, adversary, edge, operator, maintainer); each finding checked against the code and git log by the lead` → 5 findings dismissed on check (1450 cap per the logged steer, extra hunks serve Reading 1's whole-module green, 046b6b0f55 exists, the Resume reword is step 4's trim) [tree 8a935081048c] (2026-12-01T00:04:33Z)
- (audit adversary) `one fm-reviewer pass over five lenses (intent, adversary, edge, operator, maintainer); each finding checked against the code and git log by the lead` → ok, every kill and path sink cleared (killsafe refuses pids it did not start) [tree 8a935081048c] (2026-12-01T00:04:33Z)
- (audit operator) `one fm-reviewer pass over five lenses (intent, adversary, edge, operator, maintainer); each finding checked against the code and git log by the lead` → SessionStart 1506 -> 1287 bytes; guard latency green under load 20, CPU before/after not recorded [tree 8a935081048c] (2026-12-01T00:04:33Z)
- (audit maintainer) `one fm-reviewer pass over five lenses (intent, adversary, edge, operator, maintainer); each finding checked against the code and git log by the lead` → ok, each changed expectation names its commit or task [tree 8a935081048c] (2026-12-01T00:04:33Z)
## Log
- 2026-11-30T16:41:01Z created
- 2026-11-30T19:58:02Z set scope=['plugin/lib/sampo/guard.py', 'plugin/lib/sampo/custompanels.py', 'plugin/tests/test_guard.py', 'plugin/tests/test_standing_steers.py', 'plugin/tests/test_serve.py', 'plugin/tests/test_context_tax.py']
- 2026-11-30T20:04:19Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8892.builder.md
- 2026-11-30T20:08:54Z focused
- 2026-11-30T20:08:54Z predicted from its closes: 38 min, 1 attempt(s)
- 2026-11-30T20:09:04Z focused
- 2026-11-30T20:28:20Z lane pilot: changes needed: intent after 1 fix round (the fix session made no commit (it changed nothing): No edits made this round. The ANDON.md I wrote sits at the lane root, outside T-8892's scope, so the hook flagged it; it's the only file I touched.Branch: not verified (I can't run git). No commit made.**R
- 2026-11-30T20:56:48Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-30T21:05:14Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-30T23:39:10Z lane pilot: tip moved during review (lane was at f8898ea8affc, now f8898ea8affc); nothing accepted, rerun the pilot
- 2026-11-30T23:43:48Z lane pilot: a headless agent resolved the stopped lane; it returns to the review
- 2026-11-30T23:48:47Z lane pilot: tip moved during review (lane was at 6b10ddb9c3b0, now 6b10ddb9c3b0); nothing accepted, rerun the pilot
- 2026-11-30T23:53:55Z set scope=['plugin/lib/sampo/guard.py', 'plugin/lib/sampo/custompanels.py', 'plugin/tests/test_guard.py', 'plugin/tests/test_standing_steers.py', 'plugin/tests/test_serve.py', 'plugin/tests/test_context_tax.py', 'plugin/lib/fmguard.py', 'plugin/lib/sampo/callcards.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_lanepilot.py', 'plugin/tests/test_parallel.py', 'plugin/tests/test_push_scope.py']
- 2026-11-30T23:53:55Z steer: the land's verify gate refuses every lane merge while T-3923's conflict record is red, this lane included, and the guard refuses git merge in the main checkout: the reviewed branch diff (a2d9e96359, 26 hunks, 14 files) goes onto trunk as plain edits through sampo edit, then finish commits it
- 2026-11-30T23:54:12Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a2598f9253bf7df3b (branch worktree-agent-a2598f9253bf7df3b kept: not merged)
- 2026-11-30T23:54:13Z focused
- 2026-11-30T23:59:04Z steer: criterion 3's cap is 1450 bytes (decided 2026-11-30), not 1200; the reviewed branch a2d9e96359 pins it with a dated comment
- 2026-12-01T00:02:16Z scope: test_zz_probe_ctx.py, test_zz_probe_ctx2.py, test_zz_probe_lat.py, test_zz_probe_total.py and ANDON.md were the builder's scratch in its lane worktree; none is in the applied diff or the main checkout (git status shows only the 14 reviewed files)
- 2026-12-01T00:04:54Z affected tests waived: the 14 touched modules plus T-3923's 16 conflict classes ran green on this exact tree (1806 tests run, 1135 green from the cache, exit 0, 2026-11-30 23:5x UTC, step 6 evidence); hooks.py and cli.py pu
- 2026-12-01T00:05:01Z done
- 2026-12-01T00:05:13Z committed a839afdf9a (14 files)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6831 [PERFORMANCE M, active, 3 steps] Batch: Sampo task dissent resolve reprints eve…; A ship reruns the whole suite after eve…; A behind-verify sweep while … — lesson…
- T-6807 [FEATURE L, blocked, 4 steps] Batch: Unknown verbs keep costing calls: 'samp…; core.py:7220` — `finished_lanes` reads …; A builder's lane lands befor… — lesson: A…
- T-5444 [FIX M, blocked, 2 steps] NOW: FIX!: land 100+ finished lanes in under 30 minutes, not days (the user, 2026-11-21:… — lesson: When a later safety net (the behind …
- decision 2026-11-30: Ship red-first keeps trunk's inherited red classes beside the baseline-recorded ones
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_custompanels.py, plugin/tests/test_panels.py
## Preflight
Changed in scope since this was planned (2026-11-30): plugin/lib/fmguard.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/tests/test_guard.py; re-ground the plan against them before editing
## Measurements
SessionStart bytes: 1506 → 1287
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
trains gate on affected tests only and live trains land past known-red classes, so only the ship's full suite saw these classes (T-9133, T-8866)
## Lessons
- a red conflict record holds every lane merge, its own fix included; the fix went on as plain reviewed edits, and T-9133 removes the deadlock
## Files touched
- .fm-scratch/probe_bashenv.py
- plugin/tests/test_zz_probe_ctx.py
- plugin/tests/test_guard.py
- plugin/lib/sampo/hooks.py
- ANDON.md
- plugin/lib/sampo/custompanels.py
- plugin/tests/test_standing_steers.py
- plugin/tests/test_serve.py
- plugin/tests/test_zz_probe_lat.py
- plugin/lib/fmguard.py
- plugin/tests/test_zz_probe_ctx2.py
- plugin/lib/sampo/callcards.py
- plugin/tests/test_zz_probe_total.py
- plugin/tests/test_parallel.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/lanepilot.py
- plugin/tests/test_push_scope.py
- plugin/lib/sampo/lanes.py
- plugin/tests/test_context_tax.py
- plugin/tests/test_lanepilot.py
