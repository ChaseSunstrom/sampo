---
id: T-8600
type: FIX
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T05:38:51Z
updated: 2026-12-03T05:33:58Z
asked: derived
base: f2316e74e707a5b440ff9ad31ccef8b22541d0d0
base_tree: 8f0be0d5d02e5aa49289743e3b170694b166a6be
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-30T05:38:58Z
plan0_scope: []
pilot_for: 2026-12-01T16:32:39Z
review_tree: 0dc0041358d2
pilot_tip: f758ac6c9b72dba6e9bc5bb2bec738d034920221
pilot_inputs: 97161fec1815588c0d411261c035c7edb40c3e4c9d8e72997921cb466a133ca6
pilot_code: 5d33f6b018c3
pilot_ok: [intent:f758ac6c9b72dba6e9bc5bb2bec738d034920221, edge:f758ac6c9b72dba6e9bc5bb2bec738d034920221, operator:f758ac6c9b72dba6e9bc5bb2bec738d034920221, maintainer:f758ac6c9b72dba6e9bc5bb2bec738d034920221]
pilot_reason: changes needed: adversary after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
pilot_done_at: 2026-12-01T16:58:41Z
pilot_exc_tip: f758ac6c9b72dba6e9bc5bb2bec738d034920221
pilot_exc_tries: 1
pilot_exc_code: 5d33f6b018c3
pilot_exc_at: 2026-12-01T23:34:01Z
builder_model: haiku
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard.py, plugin/tests/test_guard_sampo.py; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard.py, plugin/tests/test_guard_sampo.py
verified: strong
pilot_started: 1796080870
resolves: [changes_asked@2026-11-30T23:21:11Z, changes_asked@2026-11-30T23:21:39Z]
changes_asked: a2f2b91cbfe433e0e
changes_asked_tree: 0dc0041358d2
resolve_reported: cap
pilot_done_for: 2026-12-01T16:32:39Z
pilot_done_tip: dfa483854aeb4344ee7c867f8db0f0a030e302c4
pilot_outcome: exception
parked_tip: 4455d6c3c076d5cc66e0a569675a7aa97a388fcb
parked_for: T-9554
lane_branch: worktree-agent-a87216d723c6250a3
verify_gaps: []
dead_ask_said: f758ac6c9b72dba6e9bc5bb2bec738d034920221
changes_asked_at: 2026-12-02T01:28:56Z
run_kept: ~/.claude/foreman/.claude/worktrees/agent-a87216d723c6250a3
inferred_deps: [T-8359]
inferred_why: T-8359: named in its request
resume_model: sonnet
builder: 2026-12-03T05:33:58Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# FIX: guard review findings on T-8359 (glue, indirect, nameref, wrapper table, docs)
## Raw request
> FIX: guard review findings on T-8359 (glue, indirect, nameref, wrapper table, docs)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] T-7206 and T-8359 guard tests pass — verify with `python3 -m unittest plugin.tests.test_guard_sampo`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] fix each review finding in plugin/lib/fmguard.py and its test
## Resume here
<!-- auto -->
- 2026-12-02T01:28:01Z steps 1/1 done
- git: worktree-agent-a87216d723c6250a3; 0 uncommitted
- touched since last checkpoint: plugin/tests/test_guard_sampo.py, plugin/lib/fmguard.py, CHANGELOG.md
## Docs impact
## Verification evidence
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 9a93513b6368] (2026-11-30T06:30:26Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 9a93513b6368] (2026-11-30T06:30:27Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 9a93513b6368] (2026-11-30T06:30:29Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 9bac8249fb86] (2026-11-30T06:38:15Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 9bac8249fb86] (2026-11-30T06:38:15Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 9bac8249fb86] (2026-11-30T06:38:16Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 9bac8249fb86] (2026-11-30T06:38:16Z)
- (step 1) `PYTHONPATH=plugin/tests python3 -m unittest plugin.tests.test_guard_sampo` → exit 0 · Ran 102 tests in 66.993s / OK [ran] [tree d091cd11a615] [world c30dcdb9a4] (2026-11-30T21:54:12Z)
- `PYTHONPATH=plugin/tests python3 -m unittest plugin.tests.test_guard_sampo.StateEnvAsk.test_t8600_a_wrapper_between_the_pipe_and_the_shell_still_feeds_it plugin.tests.test_guard_sampo.StateEnvAsk.test_t8600_a_computed_run_behind_a_compound_keyword_is_read_like_one_at_the_start` → ✗ exit 1 · Ran 2 tests in 0.197s / FAILED (failures=11) (start tree + this task's tests) [ran] [tree d091cd11a615] [world c30dcdb9a4] (2026-11-30T21:54:22Z)
- `PYTHONPATH=plugin/tests python3 -m unittest plugin.tests.test_guard_sampo.StateEnvAsk.test_t8600_a_wrapper_between_the_pipe_and_the_shell_still_feeds_it plugin.tests.test_guard_sampo.StateEnvAsk.test_t8600_a_computed_run_behind_a_compound_keyword_is_read_like_one_at_the_start` → exit 0 · Ran 2 tests in 0.048s / OK [ran] [tree d091cd11a615] [world c30dcdb9a4] (2026-11-30T21:54:22Z)
- (step 1) `PYTHONPATH=plugin/tests python3 -m unittest plugin.tests.test_guard_sampo.StateEnvAsk.test_t8359_review_forms_ask plugin.tests.test_guard_sampo.StateEnvAsk.test_t7206_indirect_and_undeclared_forms_ask` → exit 0 · Ran 2 tests in 0.094s / OK [ran] [tree d091cd11a615] [world c30dcdb9a4] (2026-11-30T21:55:12Z)
- (step 1) `python3 -m unittest plugin.tests.test_guard_sampo.StateEnvAsk.test_t8359_review_forms_ask plugin.tests.test_guard_sampo.StateEnvAsk.test_t7206_indirect_and_undeclared_forms_ask` → exit 0 · Ran 2 tests in 29.4s (2 jobs, 16 at a time; slowest: StateEnvAsk.test_t7206_indirect_and_undeclared_forms_ask 0s, StateEnvAsk.test_t8359_review_forms_ask 0s; cpu 6.4 s; waited 20 s of 29 s wall for a slot (68%), 40 s summed over jobs) / OK [ran] [tree d091cd11a615] [world c30dcdb9a4] (2026-11-30T21:56:08Z)
- (ac 1) `python3 -m unittest plugin.tests.test_guard_sampo` → ✗ exit 1 · Ran 10 tests in 78.9s (2 jobs, 16 at a time; slowest: SameAsFm 27s, StateEnvAsk 18s; cpu 36.5 s; waited 20 s of 79 s wall for a slot (26%), 40 s summed over jobs) / FAILED (1 classes: test_guard_sampo.StateEnvAsk) [ran] [tree d091cd11a615] [world c30dcdb9a4] (2026-11-30T21:58:30Z)
- (ac 1) `python3 -m unittest plugin.tests.test_guard_sampo` → ✗ exit 1 · Ran 10 tests in 108.3s (2 jobs, 16 at a time; slowest: SameAsFm 33s, StateEnvAsk 27s; cpu 57.7 s; waited 24 s of 108 s wall for a slot (22%), 44 s summed over jobs) / FAILED (1 classes: test_guard_sampo.StateEnvAsk) [ran] [tree 3729a36c93a8] [world c30dcdb9a4] (2026-11-30T22:22:45Z)
- (ac 1) `python3 -m unittest plugin.tests.test_guard_sampo` → ✗ exit 1 · Ran 101 tests in 138.4s (2 jobs, 16 at a time; slowest: StateEnvAsk 43s, SameAsFm 18s; cpu 61.8 s; waited 31 s of 138 s wall for a slot (22%), 34 s summed over jobs) / FAILED (1 classes: test_guard_sampo.StateEnvAsk) [ran] [tree 3729a36c93a8] [world c30dcdb9a4] (2026-11-30T22:25:48Z)
- (step 1) `python3 -m unittest plugin.tests.test_guard_sampo` → exit 0 · Ran 101 tests in 71.4s (92 jobs, 14 at a time; slowest: SameAsFm 23s, StateEnvAsk.test_round9_each_process_substitution_slice_is_length_bounded 17s, StateEnvAsk.test_a_huge_word_is_searched_for_the_program_not_returned_whole 16s; cpu 86.3 s; waited 33 s of 71 s wall for a slot (46%), 334 s summed over jobs) / OK [ran] [tree 179626f4a98a] [world c30dcdb9a4] (2026-11-30T22:34:15Z)
- (ac 1) `python3 -m unittest plugin.tests.test_guard_sampo` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T22:34:15Z [ran] [tree 179626f4a98a] [world c30dcdb9a4] (2026-11-30T22:34:40Z)
- (audit adversary) `re-read each pilot finding against the merged rewrite (the other session's round 4 kept my pipe-wrapper and nameref fixes); fixed the { brace start lost to an empty ^ match; guard_sampo 101 OK; test_guard's DataPythonAfter and LaneAutoFocus are red on HEAD too (captured T-9115, T-7320)` → | env sh, | sudo -u bob sh, xargs sh -c and { HOME=/x $CMD; } now ask; | HOME=/x sort and HOME=/x env | sort still pass [tree 179626f4a98a] (2026-11-30T22:34:40Z)
- (audit edge) `re-read each pilot finding against the merged rewrite (the other session's round 4 kept my pipe-wrapper and nameref fixes); fixed the { brace start lost to an empty ^ match; guard_sampo 101 OK; test_guard's DataPythonAfter and LaneAutoFocus are red on HEAD too (captured T-9115, T-7320)` → 20000-repeat | env, | sudo -u, | a/ stay linear [tree 179626f4a98a] (2026-11-30T22:34:40Z)
- (audit self) `re-read each pilot finding against the merged rewrite (the other session's round 4 kept my pipe-wrapper and nameref fixes); fixed the { brace start lost to an empty ^ match; guard_sampo 101 OK; test_guard's DataPythonAfter and LaneAutoFocus are red on HEAD too (captured T-9115, T-7320)` → no findings [tree 179626f4a98a] (2026-11-30T22:34:40Z)
- (ac 1) `python3 -m unittest plugin.tests.test_guard_sampo` → exit 0 · Ran 0 tests in 16.7s (0 jobs, 14 at a time; slowest: ; cpu 12.3 s); 101 more green in the cache / OK [ran] [tree 9dff0f0a7fdc4c331ad790fbc47462cc12f11a95] [world c30dcdb9a4] (2026-11-30T22:36:27Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 9dff0f0a7fdc] (2026-11-30T22:43:47Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 9dff0f0a7fdc] (2026-11-30T22:43:47Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 9dff0f0a7fdc] (2026-11-30T22:46:10Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree a023df79c6d0] (2026-11-30T22:55:17Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a023df79c6d0] (2026-11-30T22:55:18Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree a023df79c6d0] (2026-11-30T22:55:18Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree a023df79c6d0] (2026-11-30T22:55:18Z)
- (ac 1) `python3 -m unittest plugin.tests.test_guard_sampo` → exit 0 · Ran 102 tests in 96.0s (93 jobs, 14 at a time; slowest: SameAsFm 27s, StateEnvAsk.test_a_huge_word_is_searched_for_the_program_not_returned_whole 16s, StateEnvAsk.test_round9_each_process_substitution_slice_is_length_bounded 13s; cpu 122.4 s; waited 47 s of 96 s wall for a slot (49%), 460 s summed over jobs) / OK [ran] [tree a023df79c6d0ded4ea00a3e6dcec9bd74214a118] [world c30dcdb9a4] (2026-11-30T23:04:34Z)
- (ac 1) `python3 -m unittest plugin.tests.test_guard_sampo` → exit 0 · Ran 104 tests in 60.9s (95 jobs, 14 at a time; slowest: SameAsFm 14s, StateEnvAsk.test_round9_each_process_substitution_slice_is_length_bounded 12s, StateEnvAsk.test_a_huge_word_is_searched_for_the_program_not_returned_whole 12s; cpu 98.4 s; waited 40 s of 61 s wall for a slot (66%), 437 s summed over jobs; left free slots to others: a priority run 12 s of 61 s wall) / OK [ran] [tree ae82854ad6350e87ac4bf5ec181b2f961a832a46] [world c30dcdb9a4] (2026-11-30T23:40:47Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree ae82854ad635] (2026-11-30T23:52:32Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree ae82854ad635] (2026-11-30T23:52:33Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 46d76821e43b] (2026-12-01T00:04:44Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 46d76821e43b] (2026-12-01T00:04:44Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 46d76821e43b] (2026-12-01T00:04:45Z)
- (ac 1) `python3 -m unittest plugin.tests.test_guard_sampo` → ✗ exit 1 · Ran 109 tests in 102.745s / FAILED (failures=1) [ran] [tree 7e462f7247b5] [world c30dcdb9a4] (2026-12-01T16:15:31Z)
- (ac 1) `python3 -m unittest plugin.tests.test_guard_sampo` → exit 0 · Ran 114 tests in 67.174s / OK [ran] [tree 6ea705386c8d] [world c30dcdb9a4] (2026-12-01T16:26:33Z)
- (ac 1) `python3 -m unittest plugin.tests.test_guard_sampo` → exit 0 · Ran 114 tests in 69.733s / OK [ran] [tree d6da1c635755] [world c30dcdb9a4] (2026-12-01T16:32:29Z)
- (ac 1) `python3 -m unittest plugin.tests.test_guard_sampo` → exit 0 · Ran 112 tests in 69.5s (103 jobs, 14 at a time; slowest: SameAsFm 21s, StateEnvAsk.test_round9_each_process_substitution_slice_is_length_bounded 12s, StateEnvAsk.test_a_huge_word_is_searched_for_the_program_not_returned_whole 12s; cpu 82.6 s; waited 50 s of 70 s wall for a slot (72%), 520 s summed over jobs) / OK [ran] [tree d6da1c635755accb540baae381298bae96123ef3] [world c30dcdb9a4] (2026-12-01T16:33:52Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree d6da1c635755] (2026-12-01T16:43:30Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree d6da1c635755] (2026-12-01T16:43:33Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree b5bf94337482] (2026-12-01T16:58:39Z)
- (ac 1) `python3 -m unittest plugin.tests.test_guard_sampo` → exit 0 · Ran 113 tests in 108.9s (104 jobs, 14 at a time; slowest: StateEnvAsk.test_a_huge_word_is_searched_for_the_program_not_returned_whole 56s, SameAsFm 33s, StateEnvAsk.test_round9_each_process_substitution_slice_is_length_bounded 18s; cpu 104.5 s; waited 55 s of 109 s wall for a slot (51%), 562 s summed over jobs; left free slots to others: a priority run 4 s of 109 s wall) / OK [ran] [tree b5bf94337482abb932db88c55c7091c321a8830a] [world c30dcdb9a4] (2026-12-01T18:55:33Z)
- (audit intent) `fm audit run (cached verdict)` → ok [tree b5bf94337482] (2026-12-01T18:57:38Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree b5bf94337482] (2026-12-01T23:23:13Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree b5bf94337482] (2026-12-01T23:23:13Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree b5bf94337482] (2026-12-01T23:23:14Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree b5bf94337482] (2026-12-01T23:23:14Z)
- (step 1) `python3 -m unittest plugin.tests.test_guard_sampo` → exit 0 · Ran 115 tests in 78.3s (106 jobs, 14 at a time; slowest: StateEnvAsk.test_a_huge_word_is_searched_for_the_program_not_returned_whole 45s, SameAsFm 24s, StateEnvAsk.test_round9_each_process_substitution_slice_is_length_bounded 14s; cpu 100.8 s; waited 46 s of 78 s wall for a slot (59%), 495 s summed over jobs) / OK [ran] [tree 60342fdfda79] [world c30dcdb9a4] (2026-12-02T01:06:12Z)
- (step 1) `python3 -m unittest plugin.tests.test_guard_sampo` → exit 0 · Ran 115 tests in 87.1s (106 jobs, 14 at a time; slowest: StateEnvAsk.test_a_huge_word_is_searched_for_the_program_not_returned_whole 48s, SameAsFm 25s, StateEnvAsk.test_round9_each_process_substitution_slice_is_length_bounded 13s; cpu 103.6 s; waited 70 s of 87 s wall for a slot (80%), 746 s summed over jobs; left free slots to others: a priority run 1 s of 87 s wall) / OK [ran] [tree b917c2dcb415] [world c30dcdb9a4] (2026-12-02T01:14:38Z)
- (step 1) `python3 -m unittest plugin.tests.test_guard_sampo` → exit 0 · Ran 116 tests in 114.2s (107 jobs, 14 at a time; slowest: StateEnvAsk.test_a_huge_word_is_searched_for_the_program_not_returned_whole 56s, SameAsFm 29s, StateEnvAsk.test_round9_each_process_substitution_slice_is_length_bounded 16s; cpu 101.1 s; waited 102 s of 114 s wall for a slot (90%), 1145 s summed over jobs) / OK [ran] [tree 0dc0041358d2] [world c30dcdb9a4] (2026-12-02T01:25:25Z)
- (step 1) `python3 -m unittest plugin.tests.test_guard_sampo` → exit 0 · Ran 117 tests in 70.4s (108 jobs, 14 at a time; slowest: StateEnvAsk.test_a_huge_word_is_searched_for_the_program_not_returned_whole 42s, SameAsFm 24s, StateEnvAsk.test_round9_each_process_substitution_slice_is_length_bounded 15s; cpu 98.7 s; waited 50 s of 70 s wall for a slot (71%), 554 s summed over jobs) / OK [ran] [tree 4bd2541fb221] [world c30dcdb9a4] (2026-12-02T01:39:05Z)
- (step 1) `python3 -m unittest plugin.tests.test_guard plugin.tests.test_guard_read_modes plugin.tests.test_wrapper_sets plugin.tests.test_guard_overrefusal plugin.tests.test_guard_verb` → exit 0 · Ran 883 tests in 905.8s (242 jobs, 14 at a time; slowest: GuardAgainstBash.test_every_form_that_runs_a_dangerous_call_is_blocked 46s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 41s, ScriptReadSpeed 41s; cpu 464.4 s; waited 887 s of 906 s wall for a slot (98%), 11610 s summed over jobs; left free slots to others: a priority run 97 s of 906 s wall); 117 more green in the cache / OK [ran] [tree 4bd2541fb221] [world c30dcdb9a4] (2026-12-02T01:54:18Z)
## Log
- 2026-11-30T05:38:51Z created
- 2026-11-30T05:38:58Z focused
- 2026-11-30T05:38:58Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-30T05:39:10Z focused
- 2026-11-30T06:38:17Z lane pilot: changes needed: adversary after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T07:08:35Z lane pilot: reviewed at 6a424a4d791a, changes needed: waiting for the builder's next commit
- 2026-11-30T08:04:39Z lane pilot: reviewed at 6a424a4d791a, changes needed: waiting for the builder's next commit
- 2026-11-30T12:15:50Z lane pilot: reviewed at 6a424a4d791a, changes needed: waiting for the builder's next commit
- 2026-11-30T14:29:36Z lane pilot: reviewed at 6a424a4d791a, changes needed: waiting for the builder's next commit
- 2026-11-30T16:25:26Z lane pilot: reviewed at 6a424a4d791a, changes needed: waiting for the builder's next commit
- 2026-11-30T17:55:16Z lane pilot: reviewed at 6a424a4d791a, changes needed: waiting for the builder's next commit
- 2026-11-30T19:01:36Z lane pilot: reviewed at 6a424a4d791a, changes needed: waiting for the builder's next commit
- 2026-11-30T21:54:19Z scope: CHANGELOG.md line for the pipe-wrapper ask (T-8359's own entry)
- 2026-11-30T22:35:12Z done
- 2026-11-30T22:35:31Z committed 1d466d2028 (4 files)
- 2026-11-30T22:36:08Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T22:46:11Z lane pilot: tip moved during review (lane was at 6676f9badf8b, now e4a1094d6aa1); nothing accepted, rerun the pilot
- 2026-11-30T23:04:35Z lane pilot: reviewed at e4a1094d6aa1, changes needed: waiting for the builder's next commit
- 2026-11-30T23:39:44Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-12-01T00:04:46Z lane pilot: changes needed: adversary, edge after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-12-01T00:13:52Z lane pilot: reviewed at e83bb6b44ce6, changes needed: waiting for the builder's next commit
- 2026-12-01T00:15:56Z lane pilot: lane pilot resolve gave up on the changes the review asked for after 2 tries (causes: unknown, unknown): the lane waits for a person
- 2026-12-01T01:09:34Z blocked: the lane pilot left it at 'changes needed: waiting for the builder's next commit'; open findings: (intent): LOW plugin/lib/fmguard.py:8361 The diff adds CLAUDE_CONFIG_DIR and CLAUDE_PLUGIN_DATA as watched state names, which the request's categories (glue, indirect, na / (intent): LOW plugin/tests/test_guard.py:6370 The acceptance criterion runs only plugin.tests.test_guard_sampo, but the glue fix' (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-01T01:37:04Z lane pilot: reviewed at e83bb6b44ce6, changes needed: waiting for the builder's next commit
- 2026-12-01T03:30:31Z lane pilot: reviewed at e83bb6b44ce6, changes needed: waiting for the builder's next commit
- 2026-12-01T15:55:34Z builder stopped: lane ~/.claude/foreman.lanes/T-8359 removed, work kept on foreman/T-8359
- 2026-12-01T15:55:42Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8600.builder.md
- 2026-12-01T16:12:25Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a87216d723c6250a3: its start point is now this checkout's (was 58b0dbfe7); work done in the other is not in this diff
- 2026-12-01T16:12:25Z focused
- 2026-12-01T16:12:41Z focused
- 2026-12-01T16:58:41Z lane pilot: changes needed: adversary, edge, operator, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-12-01T17:00:44Z blocked: the lane pilot gave up resolving its park; open findings: (adversary): MEDIUM plugin/lib/fmguard.py:8842 The earlier eval finding is only partly fixed: _EVAL_AT (8840-8841) takes NAME=value words and one wrapper before eval but no / +12 more findings (sampo task show T-8600); the pilot's findings: changes needed: adversary, edge, operator, maintainer after 1 fix round (1 fix round spent); marked c (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-01T18:02:44Z unblocked: builder gave up on an older trunk; retry: drop TMPDIR from Rule A with a test; needs an adversary review before accept
- 2026-12-02T01:02:24Z focused
- 2026-12-02T01:02:56Z hypothesis: one shared value pattern (_ASSIGN_VALUE) for _INDIRECT_START/_EVAL_AT/_PIPE_START plus a comment-aware continuation join fixes the open adversary/edge/operator/maintainer findings; rules out: a separate bug in _glue_printed. Test: new asserts in test_guard_sampo
- 2026-12-02T11:12:22Z blocked: T-8600 stopped a third time (stalled 15+ min) after 2 recoveries: attempt 1 at 2026-12-01T18:28:18Z (?); attempt 2 at 2026-12-02T00:30:56Z (?)
- 2026-12-03T05:30:08Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a87216d723c6250a3 (branch worktree-agent-a87216d723c6250a3 kept: not merged)
- 2026-12-03T05:31:32Z unblocked
- 2026-12-03T05:33:58Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8600.builder.md
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8359 [SECURITY M, done, 2 steps] Batch: A command name split across a substitut…; The state-env ask (T-5379) misses indir… — lesson: A literal echo or printf in a comm…
- T-6797 [CLEAN M, blocked, 2 steps] Batch: Wrapper sets outside the guard drift fr…; fastbuild.corpus and test_fast_equiv ke… — lesson: a flag after any wrapper hides the…
- research T-8359-review: Verdict:** changes needed. Two T-7206 bypasses and the explicit `declare -n` ask gap are plausible from code reading, but none has been run becau…
- decision 2026-11-30: T-8359: the ?-(assignment run) indirect regex is made non-overlapping
- similar past tasks were M: consider --tier M
- the similar finished task took 2 steps
## Files touched
- plugin/tests/test_guard.py
- plugin/lib/fmguard.py
- plugin/tests/test_guard_sampo.py
