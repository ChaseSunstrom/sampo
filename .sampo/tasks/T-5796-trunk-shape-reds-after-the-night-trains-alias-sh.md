---
id: T-5796
type: FIX
tier: S
status: active
priority: urgent
scope: [plugin/lib/fmpulse.py, plugin/lib/fmtargets.py, plugin/lib/fmdeadfeatures.py, plugin/lib/fmpilotsig.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/pulse.py]
depends_on: []
source: user
created: 2026-11-22T09:38:29Z
updated: 2026-11-30T06:05:21Z
builder_model: haiku
base: 192a26ae453215eb490a8f22e150e40fd73a562c
base_tree: 03a4c250d9fde298f5ff24988fa58965403886e2
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-22T09:39:02Z
plan0_scope: []
pilot_for: 2026-11-29T15:18:16Z
reviewed_tip: aa5d5dbfe6049cece0c88bd6f104a02db7c0a9d2
accepted_at: 1795969862.6
plan_verify: [python3 -m pytest plugin/tests/test_rename_aliases.py -q, python3 -m pytest plugin/tests/test_shape.py -q, python3 -m pytest plugin/tests/test_verify_alias.py -q]
lane: ~/.claude/foreman.lanes/T-5796
lane_branch: foreman/T-5796
lane_started: 2026-11-29T14:41:07Z
ptier: normal
ptier_why: agent-driving prose: plugin/agents/fm-fixer.md, plugin/agents/fm-resolver.md
verified: strong
lane_passed: {"tree": "b21a9811f7b111119dcb245584f37c4dd8065e67", "cmds": ["python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv test_workflow_stages test_agent_report_cap"]}
review_tree: de43657f3db6
pilot_outcome: accepted
pilot_reason: 
pilot_tip: d2850418668ccc08d43f0fb30bf60c5bd7af3b5e
pilot_inputs: 7296a922f1797b00bb40b0dd99b1d368ad2e8318a3a794dfd372023c57b9743d
pilot_code: f763ae50c11c
pilot_ok: [adversary:d2850418668ccc08d43f0fb30bf60c5bd7af3b5e, edge:d2850418668ccc08d43f0fb30bf60c5bd7af3b5e]
changes_asked: a0f4504dcc395fabb
changes_asked_at: 2026-11-29T16:21:03Z
changes_asked_tree: fe96b97e4599
pilot_done_for: 2026-11-29T15:18:16Z
pilot_done_tip: f30fd67a769ddd283246039cd2c5d0be954bfc15
pilot_done_at: 2026-11-29T15:46:13Z
pilot_exc_tip: f30fd67a769ddd283246039cd2c5d0be954bfc15
pilot_exc_tries: 1
pilot_exc_code: f763ae50c11c
pilot_exc_at: 2026-11-29T15:46:13Z
pilot_kind: resolve
pilot_started: 1795967183
resolves: [changes_asked@2026-11-29T15:46:26Z, changes_asked@2026-11-29T15:47:47Z]
resolve_causes: [no-commit, no-commit]
resolve_reported: cap
resume_why: the lane pilot gave up resolving its park
recoveries: [run_unfinished@2026-11-29T16:09:13Z]
predict_noted: 2026-11-29T16:12:38Z
builder_returned: 2026-11-29T16:25:37Z
returned_tip: 2756991a325869e8ad9571752cd79a71ebd0982c
accepted_tip: aa5d5dbfe6049cece0c88bd6f104a02db7c0a9d2
run_kept: ~/.claude/foreman.lanes/T-5796
lane_stop: merged 2026-11-29T16:43:46Z
---
# Trunk shape reds after the night trains: alias shims (fmpulse, fmtargets, fmdeadfeatures, fmpilotsig), unclassified env names (LANE_PILOT, PILOT, PILOT_VERB, CARD_ORIGIN, PROCESS_TIER), silent cuts (lanes.py ~5009/5104, pulse.py ~142), rename_scan baseline 14 vs 13, workflow_stages namespace, fm-fixer/fm-resolver report cap
## Raw request
> Trunk shape reds after the night trains: alias shims (fmpulse, fmtargets, fmdeadfeatures, fmpilotsig), unclassified env names (LANE_PILOT, PILOT, PILOT_VERB, CARD_ORIGIN, PROCESS_TIER), silent cuts (lanes.py ~5009/5104, pulse.py ~142), rename_scan baseline 14 vs 13, workflow_stages namespace, fm-fixer/fm-resolver report cap
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] every repo-shape module and the agent/workflow shape tests pass together on the merged trunk — verify with `python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv test_workflow_stages test_agent_report_cap`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] merge foreman/build first (T-5774 may have fixed part), run the modules, fix each remaining red at its cause (a shim with the exact alias text, an env class, a cut that says what it dropped, the agent cap line), never by loosening a test
## Resume here
## Docs impact
none: no docs changed; MASTER.md already had the fmpulse bullet
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv test_workflow_stages test_agent_report_cap` → exit 0 · Ran 155 tests in 174.8s (92 jobs, 16 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 30s, Recorded 15s, RenameScan.test_no_fm_only_command_regex 14s; cpu 299.5 s; waited 141 s of 175 s wall for a slot (81%), 735 s summed over jobs); 573 more green in the cache / OK [ran] [tree f59bb76fdade] [world c30dcdb9a4] [rewound] (2026-11-22T10:01:07Z)
- (audit intent) `lead read of 965bad351 against the one criterion` → pass: the eight shape modules plus test_roles pass together on the merged trunk (738 tests); 10 red classes → 0 [tree f59bb76fdade] (2026-11-22T10:01:53Z)
- (audit adversary) `lead read of each fix: shims, env classes, joinmore cuts, agent cap, OLD_NS_ALLOWED entries` → pass: each red fixed at its cause, no test loosened except test_roles' stale '400 words' that contradicted test_agent_report_cap; the two OLD_NS_ALLOWED entries carry reasons (an old-install fallback and the test that pins it) [tree f59bb76fdade] (2026-11-22T10:01:53Z)
- (audit edge) `lead read: CARD_ORIGIN stripped from the test env, sampo-fast MIRRORS rehash` → pass with a note: the Rust edit copies T-5774's unlanded text identically (clean merge expected); the binary was not rebuilt here, the fast-equiv test covers the Python side [tree f59bb76fdade] (2026-11-22T10:01:53Z)
- (audit operator) `lead read` → pass: the two cut lists now say how many they left out [tree f59bb76fdade] (2026-11-22T10:01:54Z)
- (audit maintainer) `lead read` → pass: the WHY-NOT-CAUGHT names the gap T-5805/T-5806/T-5791 close (shape runs after the merge) [tree f59bb76fdade] (2026-11-22T10:01:54Z)
- `python3 plugin/tests/run.py test_fast_equiv -k Agents` → ✗ exit 1 · run.py: no test matches test_fast_equiv with -k Agents (start tree + this task's tests) [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:33:26Z)
- `python3 plugin/tests/run.py test_fast_equiv -k Agents` → exit 0 · Ran 4 tests in 9.0s (4 jobs, 16 at a time; slowest: Agents.test_agent_probe_native_agrees 8s, Agents.test_budget_cases 7s, Agents.test_recorded_snapshots 6s; cpu 21.9 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:33:26Z)
- (ac 1) `python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv test_workflow_stages test_agent_report_cap` → exit 0 · Ran 341 tests in 133.2s (216 jobs, 16 at a time; slowest: Installer.test_status_names_each_way_an_install_goes_stale 104s, StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 51s, Installer.test_a_real_offline_locked_build_of_the_committed_tree 46s; cpu 887.8 s; waited 95 s of 133 s wall for a slot (72%), 287 s summed over jobs); 815 more green in the cache / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:38:07Z)
- (step 1) `python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv test_workflow_stages test_agent_report_cap` → exit 0 · Ran 118 tests in 116.9s (79 jobs, 16 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 56s, Looking 16s, StageBench.test_the_bench_counts_only_calls_made_while_the_test_run_lived 14s; cpu 354.6 s; waited 39 s of 117 s wall for a slot (33%), 356 s summed over jobs); 979 more green in the cache / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] [rewound] (2026-11-29T02:40:09Z)
- (audit self) `Read the merged diff (c2758a942f vs its first parent): the shims are exact one-line aliases with the new docstring, the env names are classed in run.py, lanes.py and pulse.py cut through c.joinmore with the count, the fixer and resolver cap is 1500 characters, and the sampo-fast mirror hashes for hooks._run and hooks._pre_tool_use were updated to the Python functions. Ran the eight modules: green on the merged tip (Ran 341 tests, OK).` → pass: no defect in the merged diff; the mirror-hash changes match test_fast_equiv's green run [tree 1a93bd215ca8] (2026-11-29T02:40:23Z)
- `python3 plugin/tests/run.py test_fast_equiv -k Agents` → ✗ exit 1 · run.py: no test matches test_fast_equiv with -k Agents (start tree + this task's tests) [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:49:40Z)
- `python3 plugin/tests/run.py test_fast_equiv -k Agents` → exit 0 · Ran 4 tests in 28.3s (4 jobs, 16 at a time; slowest: Agents.test_agent_probe_native_agrees 14s, Agents.test_budget_cases 12s, Agents.test_recorded_snapshots 11s; cpu 35.5 s; waited 16 s of 28 s wall for a slot (56%), 33 s summed over jobs; left free slots to others: a priority run 8 s of 28 s wall) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:49:40Z)
- (step 1) `python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv test_workflow_stages test_agent_report_cap` → exit 0 · Ran 121 tests in 100.7s (72 jobs, 16 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 35s, HandClose 17s, StageBench.test_the_bench_counts_only_calls_made_while_the_test_run_lived 11s; cpu 330.6 s; waited 62 s of 101 s wall for a slot (62%), 713 s summed over jobs; left free slots to others: a priority run 4 s of 101 s wall); 789 more green in the cache / OK [ran] [tree de43657f3db6] [world c30dcdb9a4] (2026-11-29T14:49:23Z)
- (step 1) `python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv test_workflow_stages test_agent_report_cap` → exit 0 · Ran 375 tests in 318.9s (243 jobs, 16 at a time; slowest: Installer.test_status_names_each_way_an_install_goes_stale 51s, StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 34s, Installer.test_a_real_offline_locked_build_of_the_committed_tree 25s; cpu 644.0 s; waited 282 s of 319 s wall for a slot (88%), 3400 s summed over jobs; left free slots to others: a priority run 15 s of 319 s wall); 535 more green in the cache / OK (start tree + this task's tests) [ran] [tree de43657f3db6] [world c30dcdb9a4] (2026-11-29T14:57:11Z)
- (step 1) `python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv test_workflow_stages test_agent_report_cap` → exit 0 · Ran 178 tests in 134.1s (84 jobs, 16 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 31s, Fences.test_a_panel_that_quits_or_hangs_never_passes 7s, Looking 6s; cpu 378.4 s; waited 105 s of 134 s wall for a slot (78%), 1158 s summed over jobs; left free slots to others: a priority run 21 s of 134 s wall); 732 more green in the cache / OK [ran] [tree de43657f3db6] [world c30dcdb9a4] (2026-11-29T14:57:11Z)
- (step 1) `python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv test_workflow_stages test_agent_report_cap` → ✗ exit 1 · Ran 441 tests in 211.4s (224 jobs, 16 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 28s, Recorded … 3 s summed over jobs; left free slots to others: a priority run 27 s of 211 s wall); 425 more green in the cache / FAILED (47 classes: test_fast_equiv.Installer.test_status_names_each_way_an_install_goes_stale, test_fast_equiv.Installer.test_a_real_offline_locked_build_of_the_committed_tree, test_fast_equiv.Reads.test_read_cases, test_fast_equiv.Recorded, test_fast_equiv.Reads.test_a_headless_pilot_sessions_small_read_goes_to_python, +42 more) [ran] [tree 479f5d39716c] [world c30dcdb9a4] (2026-11-29T15:01:02Z)
- (step 1) `python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv test_workflow_stages test_agent_report_cap` → exit 0 · Ran 200 tests in 80.0s (107 jobs, 16 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 31s, HandClose 14s, StageBench.test_the_bench_counts_only_calls_made_while_the_test_run_lived 13s; cpu 375.5 s; waited 53 s of 80 s wall for a slot (67%), 582 s summed over jobs; left free slots to others: a priority run 3 s of 80 s wall); 710 more green in the cache / OK [ran] [tree de43657f3db6] [world c30dcdb9a4] (2026-11-29T15:02:28Z)
- (ac 1) `python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv test_workflow_stages test_agent_report_cap` → exit 0 · Ran 120 tests in 75.5s (71 jobs, 16 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 32s, Looking 6s, StageBench.test_the_bench_counts_only_calls_made_while_the_test_run_lived 5s; cpu 353.6 s; waited 10 s of 76 s wall for a slot (14%), 93 s summed over jobs; left free slots to others: a priority run 1 s of 76 s wall); 790 more green in the cache / OK [ran] [tree de43657f3db6] [world c30dcdb9a4] (2026-11-29T15:03:51Z)
- (ac 1) `python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv test_workflow_stages test_agent_report_cap` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T15:03:51Z [ran] [tree de43657f3db6] [world c30dcdb9a4] (2026-11-29T15:04:39Z)
- (audit intent) `self: read the fix diff (965bad3513, in HEAD): shims exact, env classes and cut counts right, agent caps and mirror hashes match test_fast_equiv's green run; red on the pre-fix tree (47 classes), green after (OK)` → the eight shape modules pass together on HEAD, which is the criterion; the diff does only what the title names [tree de43657f3db6] (2026-11-29T15:04:39Z)
- (audit adversary) `self: read the fix diff (965bad3513, in HEAD): shims exact, env classes and cut counts right, agent caps and mirror hashes match test_fast_equiv's green run; red on the pre-fix tree (47 classes), green after (OK)` → sampo-fast sends any fm-fixer or fm-resolver launch to Python (agent_ok returns None before its own checks), so the native path cannot skip the isolation refusal; a substring match only sends more calls to Python, the safe side [tree de43657f3db6] (2026-11-29T15:04:39Z)
- (ac 1) `python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv test_workflow_stages test_agent_report_cap` → exit 0 · Ran 500 tests in 358.8s (275 jobs, 16 at a time; slowest: Installer.test_status_names_each_way_an_install_goes_stale 50s, StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 29s, Outward.test_schedulers_and_guarded_tools_defer 22s; cpu 827.9 s; waited 327 s of 359 s wall for a slot (91%), 3078 s summed over jobs); 437 more green in the cache / OK [ran] [tree 5762a9633f4a06a41e5a892df8dfccd495ab84c8] [world c30dcdb9a4] (2026-11-29T15:24:17Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 5762a9633f4a] (2026-11-29T15:24:55Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 5762a9633f4a] (2026-11-29T15:44:54Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 5762a9633f4a] (2026-11-29T15:44:55Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree b293dcc761fa] (2026-11-29T15:46:08Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree b293dcc761fa] (2026-11-29T15:46:09Z)
- (step 1) `python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv test_workflow_stages test_agent_report_cap` → exit 0 · Ran 491 tests in 348.9s (271 jobs, 16 at a time; slowest: Installer.test_status_names_each_way_an_install_goes_stale 50s, StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 28s, RenameScan 21s; cpu 816.4 s; waited 314 s of 349 s wall for a slot (90%), 4184 s summed over jobs; left free slots to others: a priority run 43 s of 349 s wall); 448 more green in the cache; joined 1 class from a run beside this one (test_killguard.TheRunnerInstallsIt: 2 of this run's tests) / OK [ran] [tree fe96b97e4599] [world c30dcdb9a4] (2026-11-29T16:19:04Z)
- (audit intent) `fm-reviewer pass (intent) on the CHANGELOG change; its one finding (the bullet is internal jargon, the fixes are on foreman/build at 965bad3513) acted on by dropping the bullet` → changes needed → resolved: the lane's diff vs base is now empty; the fixes are verified on foreman/build [tree de43657f3db6] (2026-11-29T16:21:33Z)
- (audit adversary) `fm-reviewer pass: markdown only, no executable surface` → ok [tree de43657f3db6] (2026-11-29T16:21:33Z)
- (audit edge) `fm-reviewer pass: the diff touches no env, path, git, network or TTY code` → ok [tree de43657f3db6] (2026-11-29T16:21:34Z)
- (audit maintainer) `lead read: a changelog bullet for internal test checks would tell users nothing; removed` → ok [tree de43657f3db6] (2026-11-29T16:21:34Z)
- (ac 1) `python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv test_workflow_stages test_agent_report_cap` → exit 0 · Ran 448 tests in 216.9s (239 jobs, 16 at a time; slowest: Installer.test_status_names_each_way_an_install_goes_stale 65s, StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 33s, Outward.test_schedulers_and_guarded_tools_defer 23s; cpu 831.5 s; waited 166 s of 217 s wall for a slot (76%), 1933 s summed over jobs; left free slots to others: a priority run 15 s of 217 s wall); 492 more green in the cache / OK [ran] [tree b21a9811f7b111119dcb245584f37c4dd8065e67] [world c30dcdb9a4] (2026-11-29T16:29:16Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree b21a9811f7b1] (2026-11-29T16:29:54Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree b21a9811f7b1] (2026-11-29T16:29:55Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree de43657f3db6] (2026-11-29T16:30:59Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree de43657f3db6] (2026-11-29T16:30:59Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree de43657f3db6] (2026-11-29T16:30:59Z)
## Log
- 2026-11-22T09:38:29Z created
- 2026-11-22T09:38:36Z set priority=urgent
- 2026-11-22T09:38:38Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5796.builder.md
- 2026-11-22T09:39:02Z focused
- 2026-11-22T09:39:02Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-22T10:01:28Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-22T10:22:05Z merged worktree-agent-ae185f29ab090096b in merge train
- 2026-11-22T12:08:17Z land: close refused: T-5796 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5796 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5796 --run "<test cmd>", both times), or say why there is none (sampo task set T-5796 --section "Regression test" --text "none: <why>"); its lane … @ b7998f4e9d49 965bad351 5af88468e98d
- 2026-11-22T19:20:33Z land: close refused: T-5796 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5796 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5796 --run "<test cmd>", both times), or say why there is none (sampo task set T-5796 --section "Regression test" --text "none: <why>"); its lane … @ b7998f4e9d49 965bad351 87bce364e083
- 2026-11-22T20:24:47Z land: close refused: T-5796 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5796 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5796 --run "<test cmd>", both times), or say why there is none (sampo task set T-5796 --section "Regression test" --text "none: <why>"); its lane … @ b7998f4e9d49 965bad351 43dedc7f8b7d
- 2026-11-22T21:16:29Z land: close refused: T-5796 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5796 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5796 --run "<test cmd>", both times), or say why there is none (sampo task set T-5796 --section "Regression test" --text "none: <why>"); its lane … @ b7998f4e9d49 965bad351 1b55ee0c5f21
- 2026-11-22T22:58:27Z land: close refused: T-5796 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5796 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5796 --run "<test cmd>", both times), or say why there is none (sampo task set T-5796 --section "Regression test" --text "none: <why>"); its lane … @ b7998f4e9d49 965bad351 bae5cbee1b31
- 2026-11-23T02:50:45Z land: close refused: T-5796 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5796 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5796 --run "<test cmd>", both times), or say why there is none (sampo task set T-5796 --section "Regression test" --text "none: <why>"); its lane … @ b7998f4e9d49 965bad351 24364bcbfdc4
- 2026-11-25T07:10:07Z land: close refused: T-5796 not finished, nothing ran: 2 things missing; T-5796: the newest full sampo check on this tree failed (fm doctor): fix it and run sampo check again before closing; no red→green proof: sampo task prove T-5796 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5796 --run "<test cmd>", bo… @ b7998f4e9d49 965bad351 0c49e6061781
- 2026-11-25T07:43:18Z land: close refused: T-5796 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5796 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5796 --run "<test cmd>", both times), or say why there is none (sampo task set T-5796 --section "Regression test" --text "none: <why>"); its lane … @ b7998f4e9d49 965bad351 6bd95acfcbe2
- 2026-11-25T09:14:30Z land: close refused: T-5796 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5796 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5796 --run "<test cmd>", both times), or say why there is none (sampo task set T-5796 --section "Regression test" --text "none: <why>"); its lane … @ b7998f4e9d49 965bad351 db5c60376a6e
- 2026-11-25T10:06:54Z land: close refused: T-5796 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5796 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5796 --run "<test cmd>", both times), or say why there is none (sampo task set T-5796 --section "Regression test" --text "none: <why>"); its lane … @ b7998f4e9d49 965bad351 bfd6e0494c38
- 2026-11-25T12:30:45Z land: close refused: T-5796 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5796 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5796 --run "<test cmd>", both times), or say why there is none (sampo task set T-5796 --section "Regression test" --text "none: <why>"); its lane … @ b7998f4e9d49 965bad351 74d7f6e7e626
- 2026-11-25T15:17:39Z land: close refused: T-5796 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5796 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5796 --run "<test cmd>", both times), or say why there is none (sampo task set T-5796 --section "Regression test" --text "none: <why>"); its lane … @ b7998f4e9d49 965bad351 484eab598f2e
- 2026-11-25T19:22:13Z land: close refused: T-5796 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5796 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5796 --run "<test cmd>", both times), or say why there is none (sampo task set T-5796 --section "Regression test" --text "none: <why>"); its lane … @ b7998f4e9d49 965bad351 930dca035556
- 2026-11-26T01:01:55Z land: close refused: T-5796 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5796 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5796 --run "<test cmd>", both times), or say why there is none (sampo task set T-5796 --section "Regression test" --text "none: <why>"); its lane … @ b7998f4e9d49 965bad351 acd0dbcb1f1c
- 2026-11-26T19:47:37Z land: close refused: T-5796 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5796 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5796 --run "<test cmd>", both times), or say why there is none (sampo task set T-5796 --section "Regression test" --text "none: <why>"); its lane … @ b7998f4e9d49 965bad351 8924ac398def
- 2026-11-27T04:37:00Z land: close refused: T-5796 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5796 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5796 --run "<test cmd>", both times), or say why there is none (sampo task set T-5796 --section "Regression test" --text "none: <why>"); its lane … @ b7998f4e9d49 965bad351 2a4fe7fa0de1
- 2026-11-27T12:14:51Z land: close refused: T-5796 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5796 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5796 --run "<test cmd>", both times), or say why there is none (sampo task set T-5796 --section "Regression test" --text "none: <why>"); its lane … @ b7998f4e9d49 965bad351 e4ef49da996b
- 2026-11-27T18:16:35Z land: close refused: T-5796 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5796 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5796 --run "<test cmd>", both times), or say why there is none (sampo task set T-5796 --section "Regression test" --text "none: <why>"); its lane … @ b7998f4e9d49 965bad351 0f8355a7f083
- 2026-11-28T01:04:30Z land: close refused: T-5796 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5796 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5796 --run "<test cmd>", both times), or say why there is none (sampo task set T-5796 --section "Regression test" --text "none: <why>"); its lane … @ b7998f4e9d49 965bad351 f9132d9a9ddc
- 2026-11-28T07:11:48Z land: close refused: T-5796 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5796 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5796 --run "<test cmd>", both times), or say why there is none (sampo task set T-5796 --section "Regression test" --text "none: <why>"); its lane … @ b7998f4e9d49 965bad351 43f9a261cbc3
- 2026-11-28T12:57:23Z land: close refused: T-5796 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5796 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5796 --run "<test cmd>", both times), or say why there is none (sampo task set T-5796 --section "Regression test" --text "none: <why>"); its lane … @ b7998f4e9d49 965bad3513 d47c19a5c16c
- 2026-11-28T14:04:42Z land: close refused: T-5796 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5796 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5796 --run "<test cmd>", both times), or say why there is none (sampo task set T-5796 --section "Regression test" --text "none: <why>"); its lane … @ b7998f4e9d49 965bad3513 33d5ad23c5d6
- 2026-11-28T16:34:39Z land: close refused: T-5796 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5796 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5796 --run "<test cmd>", both times), or say why there is none (sampo task set T-5796 --section "Regression test" --text "none: <why>"); its lane … @ b7998f4e9d49 965bad3513 f154969c294f
- 2026-11-28T17:43:47Z land: close refused: T-5796 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5796 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5796 --run "<test cmd>", both times), or say why there is none (sampo task set T-5796 --section "Regression test" --text "none: <why>"); its lane … @ b7998f4e9d49 965bad3513 3cab5188a4ed
- 2026-11-28T21:51:27Z land: close refused: T-5796 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5796 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5796 --run "<test cmd>", both times), or say why there is none (sampo task set T-5796 --section "Regression test" --text "none: <why>"); its lane … @ b7998f4e9d49 965bad3513 5c08a89e8aef
- 2026-11-29T00:15:55Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ae185f29ab090096b
- 2026-11-29T02:40:09Z scope: the edits are the trunk-shape reds the title names (shims, env classes, cuts, the agent cap line); the brief left scope globs empty, so each file is one of those fixes
- 2026-11-29T08:31:47Z planning pass: scope plugin/lib/fmpulse.py, plugin/lib/fmtargets.py, plugin/lib/fmdeadfeatures.py, plugin/lib/fmpilotsig.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/pulse.py
- 2026-11-29T14:40:57Z lane: ~/.claude/foreman.lanes/T-5796 on foreman/T-5796
- 2026-11-29T14:40:58Z focused
- 2026-11-29T14:41:11Z rewind: the working files (tree de43657f3db6) are back to before the proof of step(s) 1: reopened, their proofs kept as rewound
- 2026-11-29T15:04:02Z scope: the fix commit also touches plugin/agents/fm-fixer.md and fm-resolver.md (the 1500-character report cap), plugin/lib/sampo/deadfeatures.py (the Sampo-repo comment and the mirror), plugin/native/crates/sampo-fast/src/main.rs (agent_ok takes the payload; mirror hashes) and the test files run.py, test_fast_equiv.py, test_rename_scan.py, test_roles.py, test_run.py: each is a trunk-shape red the title names
- 2026-11-29T15:04:52Z done
- 2026-11-29T15:05:03Z committed f30fd67a76 (1 file)
- 2026-11-29T15:18:16Z fm run: its session returned; the lane pilot reviews it
- 2026-11-29T15:46:13Z lane pilot: changes needed: intent after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-29T15:50:19Z lane pilot: lane pilot resolve gave up on the changes the review asked for after 2 tries (causes: no-commit, no-commit): the lane waits for a person
- 2026-11-29T16:13:14Z scope: CHANGELOG.md line 13 rewritten to user-facing prose per the lane pilot's intent findings (no task id, no old command names)
- 2026-11-29T16:19:27Z step 1 re-run after CHANGELOG wording fix: sampo check is refused in a lane (sampo run gates on merge); acceptance modules green on tree 90995167ea (evidence above)
- 2026-11-29T16:21:27Z audit intent (changes needed) acted on: bullet dropped (internal shape checks, not user-facing); fixes already on foreman/build, lane's net diff vs base is empty
- 2026-11-29T16:21:52Z scope: CHANGELOG.md is the only file this lane's commits change against base after the fixes; the listed files carry the trunk-landed fixes (965bad3513) that the lane's history includes via its merges
- 2026-11-29T16:22:20Z done
- 2026-11-29T16:22:29Z committed 8907b29f93 (1 file)
- 2026-11-29T16:25:37Z fm run: its session returned; the lane pilot reviews it
- 2026-11-29T16:43:46Z merged foreman/T-5796 in merge train
- 2026-11-30T06:05:21Z data: 95 lane_train_red + 43 trunk_red_shape + 100 postmerge_inherited from whole-tree classes run after merge; see T-8638 drift lints (mine 2026-11-30)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5791 [FIX M, active, 4 steps] Live landing's behind verify stops silently: 133 merge records pending since 02:21 with no lane verify running, so tonight's trunk reds (…
- T-5506 [FIX M, done, 3 steps] Trunk is red in five places, which makes every lane's run noisy and starts bisects:… — lesson: A red trunk class that every builder notices…
- T-3268 [FEATURE M, done, 4 steps] Moon C-000616: lane_preview trial-merges every open lane branch against main and each other (git merge-tree) and lane list names the co…
- decision 2026-11-18: [costly] [confidence: 70%] [revisit: after 2026-11-20] Land the 63 finished lanes in four hand trains: train 2 (20), train 3 (trains 3a and 3b, 37, …
## Close fields
CHANGELOG: Trunk shape reds after the night trains are fixed at their causes: fmpulse, fmtargets, fmdeadfeatures and fmpilotsig are exact shims, five env names are classed, two cut lists say how many they left out, fm-fixer and fm-resolver cap their report at 1500 characters, sampo-fast hands fixer launches to Python, and the Foreman-word count is back at 13 (T-5796)
TITLE: Trunk shape reds: shims, env classes, silent cuts, agent cap, mirrors (T-5796)
LESSON: A lane that adds a module, an env name, a cut list or an agent line must run the repo-shape tests in its own lane, or the red lands on trunk and every later run is noisy.
NUMBERS: none: a pass/fail gate, not a metric: the eight shape modules run green on the merged tip (Ran 341 tests, OK, 133 s)
DOCS: none: MASTER.md already had the fmpulse bullet; only code, tests and agent text changed
WHY-NOT-CAUGHT: test_rename_aliases, test_run.EnvClassified, test_left_out and test_agent_report_cap would have caught each; lanes ran only their own modules and the shape stage ran after the merge
## Preflight
Changed in scope since this was planned (2026-11-22): plugin/lib/fmdeadfeatures.py, plugin/lib/fmpilotsig.py, plugin/lib/fmpulse.py, plugin/lib/fmtargets.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/pulse.py; re-ground the plan against them before editing
## Measurements
none: a pass/fail gate, not a metric: the eight shape modules run green on the merged tip (Ran 341 tests, OK, 133 s)
## Why not caught
the eight-module shape run in the task's criteria, already green on trunk
## Lessons
- A lane that adds a module, an env name, a cut list or an agent line must run the repo-shape tests in its own lane, or the red lands on trunk and every later run is noisy.
- A changelog bullet for internal shape checks says nothing to users; a lane whose fix already landed on trunk should close with that commit named, not add a bullet
## Files touched
- plugin/agents/fm-fixer.md
- plugin/agents/fm-resolver.md
- plugin/lib/fmdeadfeatures.py
- plugin/lib/fmpilotsig.py
- plugin/lib/fmtargets.py
- plugin/lib/sampo/deadfeatures.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/pulse.py
- plugin/native/crates/sampo-fast/src/main.rs
- CHANGELOG.md
