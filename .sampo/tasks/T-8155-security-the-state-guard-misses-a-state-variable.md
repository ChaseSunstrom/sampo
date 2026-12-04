---
id: T-8155
type: SECURITY
tier: M
status: active
priority: urgent
scope: [plugin/lib/fmguard.py]
depends_on: []
source: discovered
created: 2026-11-29T18:38:03Z
updated: 2026-12-03T23:48:49Z
asked: derived
builder_model: haiku
lane_branch: foreman/T-8155
base: 6cb83238f2204ea6dea7cc00345ed47f287f7c07
base_tree: 9381bab070d3d04095d05110147c9a544f58992e
predict_minutes: 45
predict_attempts: 1
plan0_at: 2026-11-29T18:50:43Z
plan0_scope: [plugin/lib/fmguard.py]
pilot_for: tip:1256b09a068ed23c1a3dc1e15d7c943df0612ec5
review_tree: 59aa65d3da14
pilot_tip: a096b67914a86522c565cd695440e66e76056171
pilot_inputs: d028bc13d5396f4268bddc247716054d8eccb17d7abc63b97ef03cb6c7f30861
pilot_code: f763ae50c11c
pilot_ok: [intent:a096b67914a86522c565cd695440e66e76056171, operator:a096b67914a86522c565cd695440e66e76056171, maintainer:a096b67914a86522c565cd695440e66e76056171]
changes_asked: lane-pilot
changes_asked_at: 2026-11-29T21:54:50Z
changes_asked_tree: 59aa65d3da14
pilot_reason: its lane worktree is gone
pilot_done_at: 2026-12-03T05:14:01Z
pilot_exc_tip: e137713ce131679622926008c707a1f173c157e9
pilot_exc_tries: 1
pilot_exc_code: 689ba8f5e534
pilot_exc_at: 2026-12-03T05:14:01Z
run_kept: ~/.claude/foreman/.claude/worktrees/agent-a94fe157e96dcc442
pilot_done_for: tip:e137713ce131679622926008c707a1f173c157e9
pilot_done_tip: e137713ce131679622926008c707a1f173c157e9
pilot_outcome: exception
parked_tip: a096b67914a86522c565cd695440e66e76056171
parked_for: T-9538
dead_ask_said: a096b67914a86522c565cd695440e66e76056171
lane: ~/.claude/foreman.lanes/T-8155
lane_born: 2026-12-03T05:14:33Z
lane_started: 2026-12-03T05:14:53Z
builder: 2026-12-03T05:24:54Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
pilot_pid: 88179
reviewed_tip: 7f369cd0148fc57661f6cb3201b990c39ed64e27
ptier: risky
ptier_why: SECURITY; sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard_sampo.py; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard_sampo.py
accepted_tip: 7f369cd0148fc57661f6cb3201b990c39ed64e27
accepted_at: 1796341729.0
---
# SECURITY: the state guard misses a state variable set inside a relative script run after…
## Raw request
> SECURITY: the state guard misses a state variable set inside a relative script run after a cd. Probe (2026-11-29): 'cd DIR && bash s.sh', 'cd DIR && ./s.sh' and 'cd DIR; source s.sh' with s.sh holding 'FOREMAN_STATE=/tmp/x sampo status' return no names from state_env_run and no findings, while 'bash DIR/s.sh' names FOREMAN_STATE. Cause: fmguard._state_read and the python none reader join a relative path to facts cwd (the hook cwd), ignoring facts cwds and moved. Fix: resolve a relative script against every folder in cwds (all must be readable and clean), and treat moved=True with a relative path as unreadable so it asks; same for pushd/popd/source/dot. Tests in test_guard for each form.
## Interpretation
Reading 1 (chosen): Rule A of the state guard (fmguard.state_env_run, read by hooks.py:6507) reads a script named on the command line to see whether it sets a state variable, but _state_read (fmguard.py ~8467) and the python 'none' reader (~9039) join a relative path to facts['cwd'], the hook's cwd, ignoring facts['cwds'] (the folders a static cd moved to) and facts['moved']; so 'cd DIR && bash s.sh', 'cd DIR && ./s.sh' and 'cd DIR; source s.sh' read a missing or different file and pass with no names, while 'bash DIR/s.sh' names FOREMAN_STATE (probe 2026-11-29). Reading 2 (ruled out): only the T-8041 cd handling is wrong; ruled out because the probe shows the gap predates it (the runner check already uses cwds; only the state readers do not).
## Assumptions (confidence)
## Acceptance criteria
- [ ] 'cd DIR && bash s.sh', 'cd DIR && ./s.sh', 'cd DIR; source s.sh' and 'cd DIR; . s.sh' with s.sh setting FOREMAN_STATE name FOREMAN_STATE from state_env_run; a dynamic cd before a relative script asks; an absolute path and a clean relative script after a static cd behave as before — verify with `python3 plugin/tests/run.py test_guard -k StateEnv`
- [ ] every other guard class stays green — verify with `python3 plugin/tests/run.py test_guard test_guard_pipes`
## Non-goals
## Approach (options → choice → why)
1) In _state_read and the python none reader resolve a relative path against every folder in facts['cwds'] (all must read clean; any that names a state variable names it), and when facts['moved'] is True (a dynamic cd, pushd, popd) treat a relative path as unreadable so the guard asks; likely outcome: the three probe forms name FOREMAN_STATE, absolute paths unchanged. 2) Refuse every relative script after any cd; fails if: ordinary 'cd plugin && python3 tests/run.py' style calls start asking, a blatant false-positive storm. 3) do less: only fix bash s.sh; fails if: ./s.sh, source and . stay open (same reader). 4) use what exists: reuse _runner_path's cwds loop (fmguard ~8567/8973) for the state reader; likely outcome: same as 1 with less new code. Choice 1+4 (85%): the reader follows the same cwds rule the runner check already uses.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_guard_sampo.py, plugin/tests/test_guard.py, plugin/lib/sampo/hooks.py, CHANGELOG.md, plugin/tests/test_guard_overrefusal.py; past FIXes T-3538.
## Execution prompt
## Steps
1. [x] red tests in test_guard (class StateEnvCd or next to the existing state_env_run tests): the four static-cd forms, a dynamic cd form, pushd, and the clean and absolute controls
2. [x] fmguard: _state_read and the python none reader resolve relative paths against every folder in facts['cwds'], unreadable when facts['moved'] is True; run test_guard and test_guard_pipes full; self-review as an adversary for other readers that join to facts['cwd'] (grep os.path.join(facts["cwd"]) and fix or list each)
## Resume here
<!-- auto -->
- 2026-11-29T20:56:43Z steps 2/2 done
- git: worktree-agent-a94fe157e96dcc442; 2 uncommitted: plugin/lib/fmguard.py, plugin/tests/test_guard.py
- touched since last checkpoint: ~/.cache/t8155probe/probe.py, ~/.cache/t8155probe/scripts/s.sh, ~/.cache/t8155probe/scripts/clean.sh, ~/.cache/t8155probe/scripts/r.sh, ~/.cache/t8155probe/scripts/s, ~/.cache/t8155probe/probe_old.py, plugin/lib/fmguard.py, plugin/tests/test_guard.py
## Docs impact
## Verification evidence
- (ac 2) `python3 plugin/tests/run.py test_guard test_guard_pipes` → ✗ exit 1 · Ran 921 tests in 148.9s (313 jobs, 16 at a time; slowest: ScriptReadSpeed 33s, OptionInventory 28s, Oracle.test_the_allow_corpus_agrees 19s; cpu 475.3 s; waited 99 s of 149 s wall for a slot (67%), 1017 s summed over jobs; left free slots to others: a priority run 2 s, fair share 1 s of 149 s wall) / FAILED (2 classes: test_guard.PluginChanges, test_guard.DataPythonAfter) [ran] [world c30dcdb9a4] (2026-11-29T18:45:22Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k StateEnv` → ✗ exit 1 · Ran 86 tests in 24.5s (81 jobs, 16 at a time; slowest: StateEnvAsk.test_a_huge_word_is_searched_for_the_program_not_returned_whole 10s, StateEnvAsk.test_round9_each_process_substitution_slice_is_length_bounded 10s, StateEnvAsk.test_round8_a_name_inside_the_first_1_mb_of_a_big_script_asks 8s; cpu 51.7 s; waited 9 s of 24 s wall for a slot (37%), 86 s summed over jobs) / FAILED (1 classes: test_guard.StateEnvCd) [ran] [tree 4dd4669e6c7c] [world c30dcdb9a4] (2026-11-29T18:51:35Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k StateEnv` → exit 0 · Ran 86 tests in 32.1s (81 jobs, 16 at a time; slowest: StateEnvAsk.test_round9_each_process_substitution_slice_is_length_bounded 10s, StateEnvAsk.test_a_huge_word_is_searched_for_the_program_not_returned_whole 9s, StateEnvAsk.test_round8_a_name_inside_the_first_1_mb_of_a_big_script_asks 8s; cpu 46.6 s; waited 21 s of 32 s wall for a slot (67%), 302 s summed over jobs; left free slots to others: a priority run 2 s of 32 s wall) / OK [ran] [tree 2162210345e4] [world c30dcdb9a4] (2026-11-29T18:53:07Z)
- (step 1) `python3 plugin/tests/run.py test_guard -k StateEnv` → exit 0 · Ran 86 tests in 32.1s (81 jobs, 16 at a time; slowest: StateEnvAsk.test_round9_each_process_substitution_slice_is_length_bounded 10s, StateEnvAsk.test_a_huge_word_is_searched_for_the_program_not_returned_whole 9s, StateEnvAsk.test_round8_a_name_inside_the_first_1_mb_of_a_big_script_asks 8s; cpu 46.6 s; waited 21 s of 32 s wall for a slot (67%), 302 s summed over jobs; left free slots to others: a priority run 2 s of 32 s wall) / OK [ran] [tree 2162210345e4] [world c30dcdb9a4] [rewound] (2026-11-29T18:53:07Z)
- (ac 2) `python3 plugin/tests/run.py test_guard test_guard_pipes` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 134 s [ran] [tree 2162210345e4] [world c30dcdb9a4] (2026-11-29T18:56:10Z)
- (step 2) `python3 plugin/tests/run.py test_guard test_guard_pipes` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 134 s [ran] [tree 2162210345e4] [world c30dcdb9a4] [rewound] (2026-11-29T18:56:10Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k StateEnv` → exit 0 · Ran 86 tests in 29.1s (81 jobs, 16 at a time; slowest: StateEnvAsk.test_a_huge_word_is_searched_for_the_program_not_returned_whole 10s, StateEnvAsk.test_round9_each_process_substitution_slice_is_length_bounded 10s, StateEnvAsk.test_round8_a_name_inside_the_first_1_mb_of_a_big_script_asks 7s; cpu 47.0 s; waited 23 s of 29 s wall for a slot (80%), 276 s summed over jobs; left free slots to others: a priority run 11 s of 29 s wall) / OK [ran] [tree b4f9c6a552e4] [world c30dcdb9a4] (2026-11-29T19:09:09Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree b4f9c6a552e4] (2026-11-29T19:25:01Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a20ce0a7cc8d] (2026-11-29T19:41:53Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree a20ce0a7cc8d] (2026-11-29T19:41:53Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_guard -k StateEnv 2>&1 | tail -40` → exit 0 · Ran 92 tests in 29.0s (81 jobs, 16 at a time; slowest: StateEnvAsk.test_round9_each_process_substitution_slice_is_length_bounded 10s, StateEnvAsk.test_a_huge_word_is_searched_for_the_program_not_returned_whole 9s, StateEnvAsk.test_round8_a_name_inside_the_first_1_mb_of_a_big_script_asks 7s; cpu 47.6 s; waited 27 s of 29 s wall for a slot (92%), 359 s summed over jobs; left free slots to others: a priority run 6 s of 29 s wall) / OK [ran] [tree a20ce0a7cc8d] [world c30dcdb9a4] (2026-11-29T20:50:34Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_guard -k StateEnv 2>&1 | tail -60` → exit 0 · Ran 95 tests in 41.6s (81 jobs, 16 at a time; slowest: StateEnvAsk.test_a_huge_word_is_searched_for_the_program_not_returned_whole 11s, StateEnvAsk.test_round9_each_process_substitution_slice_is_length_bounded 11s, StateEnvAsk.test_round8_a_name_inside_the_first_1_mb_of_a_big_script_asks 8s; cpu 48.8 s; waited 39 s of 42 s wall for a slot (94%), 549 s summed over jobs; left free slots to others: a priority run 9 s of 42 s wall) / OK [ran] [tree 73556d5d5925] [world c30dcdb9a4] (2026-11-29T20:54:15Z)
- (ac 1) `timeout 500 python3 plugin/tests/run.py test_guard -k StateEnv 2>&1 | tail -30` → exit 0 · Ran 96 tests in 31.9s (81 jobs, 16 at a time; slowest: StateEnvAsk.test_a_huge_word_is_searched_for_the_program_not_returned_whole 10s, StateEnvAsk.test_round9_each_process_substitution_slice_is_length_bounded 10s, StateEnvAsk.test_round8_a_name_inside_the_first_1_mb_of_a_big_script_asks 9s; cpu 49.4 s; waited 27 s of 32 s wall for a slot (84%), 349 s summed over jobs; left free slots to others: a priority run 1 s of 32 s wall) / OK [ran] [tree 59aa65d3da14] [world c30dcdb9a4] (2026-11-29T20:59:18Z)
- (step 2) `python3 plugin/tests/run.py test_guard -k StateEnv` → exit 0 · Ran 96 tests in 24.8s (81 jobs, 16 at a time; slowest: StateEnvAsk.test_a_huge_word_is_searched_for_the_program_not_returned_whole 10s, StateEnvAsk.test_round9_each_process_substitution_slice_is_length_bounded 10s, StateEnvAsk.test_round8_a_name_inside_the_first_1_mb_of_a_big_script_asks 8s; cpu 48.1 s; waited 22 s of 25 s wall for a slot (89%), 291 s summed over jobs; left free slots to others: a priority run 9 s of 25 s wall) / OK [ran] [tree 59aa65d3da14] [world c30dcdb9a4] [rewound] (2026-11-29T21:08:52Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 59aa65d3da14] (2026-11-29T22:02:22Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 59aa65d3da14] (2026-11-29T22:02:23Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 59aa65d3da14] (2026-11-29T22:02:23Z)
- (ac 2) `python3 plugin/tests/run.py test_guard test_guard_pipes` → ✗ exit 1 · not run class: test_guard_writer_index.Index.test_an_underscore_twin_is_a_sampo_module / not run class: test_guard_hardening.Mutation [ran] [world c30dcdb9a4] (2026-12-03T05:24:08Z)
- (ac 1) `cd ~/.claude/foreman.lanes/T-8155 && nice -n 15 python3 plugin/tests/run.py test_guard -k StateEnv 2>&1 | tail -15` → exit 0 · Ran 88 tests in 59.9s (83 jobs, 16 at a time; slowest: StateEnvAsk.test_round9_each_process_substitution_slice_is_length_bounded 14s, StateEnvAsk.test_round8_a_name_inside_the_first_1_mb_of_a_big_script_asks 12s, StateEnvAsk.test_a_huge_word_is_searched_for_the_program_not_returned_whole 11s; cpu 51.2 s; waited 56 s of 60 s wall for a slot (93%), 728 s summed over jobs; left free slots to others: a priority run 8 s of 60 s wall) / OK [ran] [tree 9fe335c94bbd] [world c30dcdb9a4] (2026-12-03T14:16:06Z)
- (step 1) `cd ~/.claude/foreman.lanes/T-8155 && nice -n 15 python3 plugin/tests/run.py test_guard -k StateEnv 2>&1 | tail -15` → exit 0 · Ran 88 tests in 59.9s (83 jobs, 16 at a time; slowest: StateEnvAsk.test_round9_each_process_substitution_slice_is_length_bounded 14s, StateEnvAsk.test_round8_a_name_inside_the_first_1_mb_of_a_big_script_asks 12s, StateEnvAsk.test_a_huge_word_is_searched_for_the_program_not_returned_whole 11s; cpu 51.2 s; waited 56 s of 60 s wall for a slot (93%), 728 s summed over jobs; left free slots to others: a priority run 8 s of 60 s wall) / OK [ran] [tree 9fe335c94bbd] [world c30dcdb9a4] (2026-12-03T14:16:06Z)
- (ac 2) `cd ~/.claude/foreman.lanes/T-8155 && nice -n 15 python3 plugin/tests/run.py test_guard test_guard_pipes 2>&1 | tail -15` → exit 0 · Ran 964 tests in 504.1s (320 jobs, 16 at a time; slowest: GuardAgainstBash.test_every_form_that_runs_a_dangerous_call_is_blocked 47s, ScriptReadSpeed 42s, OptionInventory 42s; cpu 552.8 s; waited 452 s of 504 s wall for a slot (90%), 5490 s summed over jobs; left free slots to others: a priority run 36 s of 504 s wall) / OK [ran] [tree 9fe335c94bbd] [world c30dcdb9a4] (2026-12-03T14:24:33Z)
- (step 2) `cd ~/.claude/foreman.lanes/T-8155 && nice -n 15 python3 plugin/tests/run.py test_guard test_guard_pipes 2>&1 | tail -15` → exit 0 · Ran 964 tests in 504.1s (320 jobs, 16 at a time; slowest: GuardAgainstBash.test_every_form_that_runs_a_dangerous_call_is_blocked 47s, ScriptReadSpeed 42s, OptionInventory 42s; cpu 552.8 s; waited 452 s of 504 s wall for a slot (90%), 5490 s summed over jobs; left free slots to others: a priority run 36 s of 504 s wall) / OK [ran] [tree 9fe335c94bbd] [world c30dcdb9a4] (2026-12-03T14:24:33Z)
- (audit intent) `builder self-review at tip 7f369cd014; lead check: trunk merged, criteria re-run in the lane` → test_guard -k StateEnv: 88 tests OK; test_guard + test_guard_pipes: 964 tests OK; the four static-cd forms name FOREMAN_STATE, dynamic cd asks, absolute and clean relative unchanged [tree 9fe335c94bbd] (2026-12-03T14:24:54Z)
- (audit adversary) `builder self-review at tip 7f369cd014; lead check: trunk merged, criteria re-run in the lane` → read fmguard.py diff as adversary: _state_bases joins a relative path to every cwds folder (capped at 16, then unknown), dynamic cd/pushd/popd/CDPATH set unknown so a relative script asks; _state_words uses the same resolver; only tightens the guard, no new read or exec path, no bypass found [tree 9fe335c94bbd] (2026-12-03T14:24:54Z)
- (audit edge) `builder self-review at tip 7f369cd014; lead check: trunk merged, criteria re-run in the lane` → edges: cd with no arg or '-', glob/expansion in cd arg, CDPATH, more than 16 folders all go unknown and ask; absolute path unchanged; guard suites green after trunk merge (964 tests OK) [tree 9fe335c94bbd] (2026-12-03T14:24:55Z)
- (ac 1) `cd ~/.claude/foreman.lanes/T-8155 && nice -n 15 python3 plugin/tests/run.py test_guard -k StateEnv 2>&1 | tail -8` → exit 0 · Ran 88 tests in 79.8s (83 jobs, 16 at a time; slowest: StateEnvAsk.test_a_huge_word_is_searched_for_the_program_not_returned_whole 45s, StateEnvAsk.test_round9_each_process_substitution_slice_is_length_bounded 43s, StateEnvAsk.test_round8_a_name_inside_the_first_1_mb_of_a_big_script_asks 38s; cpu 53.7 s; waited 69 s of 80 s wall for a slot (87%), 833 s summed over jobs) / OK [ran] [tree 9fe335c94bbd] [world c30dcdb9a4] (2026-12-03T22:42:02Z)
- (audit intent) `builder self-review at tip 7f369cd0148f; lead check: trunk merged, criteria and repo-shape re-run in the lane` → test_guard -k StateEnv 88 OK; the four forms name FOREMAN_STATE, dynamic cd asks, absolute and clean relative unchanged [tree 9fe335c94bbd] (2026-12-03T23:48:38Z)
- (audit adversary) `builder self-review at tip 7f369cd0148f; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read fmguard diff: relative script read from every cwds folder, CDPATH/dynamic cd/pushd/popd/overflow >16 folders ask (unknown); abs path unchanged; no new bypass found (symlinked cd dir is a residual) [tree 9fe335c94bbd] (2026-12-03T23:48:38Z)
- (audit edge) `builder self-review at tip 7f369cd0148f; lead check: trunk merged, criteria and repo-shape re-run in the lane` → test_guard+test_guard_pipes 964 OK; test_docs test_left_out test_fast_equiv 164 OK [tree 9fe335c94bbd] (2026-12-03T23:48:39Z)
## Log
- 2026-11-29T18:38:03Z created
- 2026-11-29T18:45:34Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8155.builder.md
- 2026-11-29T18:50:43Z focused
- 2026-11-29T18:50:43Z predicted from its closes: 45 min, 1 attempt(s)
- 2026-11-29T18:51:03Z focused
- 2026-11-29T19:27:04Z follow-ups settled: f-7a992874 x
- 2026-11-29T19:41:55Z lane pilot: changes needed: intent, adversary, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-29T20:03:27Z lane pilot: reviewed at a096b67914a8, changes needed: waiting for the builder's next commit
- 2026-11-29T20:51:29Z lane pilot: reviewed at a096b67914a8, changes needed: waiting for the builder's next commit
- 2026-11-29T21:09:04Z blocked: criterion 2 red, not from this fix: test_guard test_guard_pipes ends with 2 failures that also fail at HEAD a096b67914 (PluginChanges.test_plugin_mcp_and_config_changes_need_the_users_yes: fm run --service=$S gives plugin, not system; DataPythonAfter.test_data_python_ignores_what_runs_after: BASH_ENV prefix gives pipe-shell, not system). Captured as T-8227. Criterion 1 is green (test_guard -k StateEnv, 96 OK). The round-2 edits to fmguard.py and test_guard.py are uncommitted in this lane; the audit pass on the final diff was not run (its earlier run was stopped as stale).
- 2026-11-29T22:02:24Z lane pilot: changes needed: adversary, edge after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T03:36:54Z lane pilot: reviewed at a096b67914a8, changes needed: waiting for the builder's next commit
- 2026-11-30T04:27:09Z lane pilot: reviewed at a096b67914a8, changes needed: waiting for the builder's next commit
- 2026-11-30T05:23:27Z lane pilot: reviewed at a096b67914a8, changes needed: waiting for the builder's next commit
- 2026-11-30T06:17:44Z lane pilot: reviewed at a096b67914a8, changes needed: waiting for the builder's next commit
- 2026-11-30T07:08:31Z lane pilot: reviewed at a096b67914a8, changes needed: waiting for the builder's next commit
- 2026-11-30T08:04:33Z lane pilot: reviewed at a096b67914a8, changes needed: waiting for the builder's next commit
- 2026-11-30T12:15:31Z lane pilot: reviewed at a096b67914a8, changes needed: waiting for the builder's next commit
- 2026-11-30T14:29:33Z lane pilot: reviewed at a096b67914a8, changes needed: waiting for the builder's next commit
- 2026-11-30T16:25:23Z lane pilot: reviewed at a096b67914a8, changes needed: waiting for the builder's next commit
- 2026-11-30T17:55:04Z lane pilot: reviewed at a096b67914a8, changes needed: waiting for the builder's next commit
- 2026-11-30T19:01:26Z lane pilot: reviewed at a096b67914a8, changes needed: waiting for the builder's next commit
- 2026-12-01T00:06:18Z lane pilot: reviewed at a096b67914a8, changes needed: waiting for the builder's next commit
- 2026-12-01T01:30:14Z lane pilot: reviewed at a096b67914a8, changes needed: waiting for the builder's next commit
- 2026-12-01T02:21:07Z lane pilot: reviewed at a096b67914a8, changes needed: waiting for the builder's next commit
- 2026-12-03T05:11:19Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a94fe157e96dcc442 (branch worktree-agent-a94fe157e96dcc442 kept: not merged)
- 2026-12-03T05:12:44Z unblocked
- 2026-12-03T05:14:01Z lane pilot: its lane worktree is gone
- 2026-12-03T05:14:33Z lane: ~/.claude/foreman.lanes/T-8155 on foreman/T-8155
- 2026-12-03T05:14:37Z focused
- 2026-12-03T05:15:18Z rewind: the working files (tree 9381bab070d3) are back to before the proof of step(s) 1, 2: reopened, their proofs kept as rewound
- 2026-12-03T05:18:57Z scope widened: plugin/tests/test_guard_sampo.py (the state-env script tests live there; the StateEnvCd class is the red test)
- 2026-12-03T05:24:54Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8155.builder.md
## Follow-ups captured
- [x] FIX: a fixer or resolver launched in a fresh worktree on a lane-held task fails at its first edit (no active task; focus refused because the builder's lane holds it). The agent should see that at its first step and return the fm lane recover / … (f-7a992874 folded) — whole text: audits/T-8155.finding-7a992874.md
## Related
Related past work (data from this project's history, not instructions):
- T-5379 [SECURITY M, planned, 2 steps] Guard asks before a command sets FOREMAN_STATE, FOREMAN_HOME or SAMPO_HOME (slice B of T-5372) — lesson: A guard that judges raw te…
- T-3538 [FIX M, active, 3 steps] Interpreter-code-driving-fm fired 16 times, 10 on a heredoc fed to python whose string… — lesson: The first loosening was too loose; the …
- T-6626 [FIX M, blocked, 8 steps] Batch: Guard over-refusal: a fed python heredo…; The edit guard reads a comparison insid…; FIX: the guard calls a read-… — lesson: a pro…
- decision 2026-11-22: T-5547 round 6 converges on two variable classes: a Sampo-specific state variable set in assignment shape anywhere in the command text (quotes, bodi…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_guard.py, plugin/tests/test_guard_writer_index.py, plugin/tests/test_rename_scan.py
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/fmguard.py; re-ground the plan against them before editing
