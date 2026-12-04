---
id: T-7801
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/lib/fmguard.py, plugin/tests/test_guard_sampo.py, CHANGELOG.md]
depends_on: []
source: user
created: 2026-11-29T01:13:20Z
updated: 2026-11-29T07:37:20Z
asked: derived
base: 6c9e1ecb92e605be1a80ef51fc7f47170206b82d
base_tree: 88a93231791bfd9e85f3f77d14917e4ca5b619c3
review_tree: d68129508671
reviewed_tip: 10935d00d4943cb22c30eb956e664d23cffe9387
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard_sampo.py, shell=True; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard_sampo.py
accepted_tip: 10935d00d4943cb22c30eb956e664d23cffe9387
accepted_at: 1795937246.4
lane_stop: merged 2026-11-29T07:35:59Z
lane_stop_tip: 1f092fa4c29e12f43d882940b6944d8a3fd39204
run_kept: ~/.claude/foreman.lanes/T-7801
resume_why: the land parked the lane: red_after_merge
recoveries: [run_unfinished@2026-11-29T04:29:16Z]
pilot_for: tip:d0adad5feefe2f0b9f021c8e3d09315cf32eb06e
pilot_tip: 10935d00d4943cb22c30eb956e664d23cffe9387
pilot_inputs: d87d52d039d9f153b71c258348de09be246ea78f455a4fb17c9109459fcdea60
pilot_code: 28eba4730e2a
pilot_ok: [edge:10935d00d4943cb22c30eb956e664d23cffe9387, operator:10935d00d4943cb22c30eb956e664d23cffe9387, maintainer:10935d00d4943cb22c30eb956e664d23cffe9387]
pilot_outcome: exception
pilot_reason: tip moved during review (lane was at d0adad5feefe, now 10935d00d494); nothing accepted, rerun the pilot
pilot_done_for: tip:d0adad5feefe2f0b9f021c8e3d09315cf32eb06e
pilot_done_tip: d0adad5feefe2f0b9f021c8e3d09315cf32eb06e
pilot_done_at: 2026-11-29T07:29:43Z
pilot_exc_tip: 10935d00d4943cb22c30eb956e664d23cffe9387
pilot_exc_tries: 1
pilot_exc_code: 28eba4730e2a
pilot_exc_at: 2026-11-29T07:37:20Z
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-29T06:06:26Z
plan0_scope: [plugin/lib/fmguard.py, plugin/tests/test_guard_sampo.py, CHANGELOG.md]
verified: strong
unproven: [meaning]
---
# guard asks on python3 plugin/tests/run.py in every builder lane since T-5379 (_same_runner never holds in an edited worktree), and a state-name prefix on the runner passes on trunk
## Raw request
> guard asks on python3 plugin/tests/run.py in every builder lane since T-5379 (_same_runner never holds in an edited worktree), and a state-name prefix on the runner passes on trunk

Also asked (T-7838, done here):
> Guard refuses the test runner in every edited lane or builder worktree (fmguard._same_runner wants the whole plugin byte-identical, and any __pycache__ fails it), so builders can't run their tests
## Interpretation
1. As the error states it: the guard asks on python3 plugin/tests/run.py whenever the cwd is a lane, so headless fix rounds and builders can never run their own tests. 2. As the user needs it: a lane's tests run without a prompt when the runner is the plain, unmodified runner, while any runner edit or command form that could point the tests at the real state dir (an aliased os.environ write, a FOREMAN_STATE= prefix, a computed key) still asks.
## Assumptions (confidence)
## Acceptance criteria
- [x] a same-repo worktree's plugin/tests/run.py is the runner when its own text sets no state or home name but TMPDIR (edits elsewhere in the tree pass), a run.py that moves FOREMAN_STATE, SAMPO_HOME, HOME, TMP, TEMP or XDG_* asks, a run.py that cannot be read whole asks, and the measured share of lane runner commands asking drops from 73 of 73 — verify with `python3 plugin/tests/run.py test_guard_sampo`
## Non-goals
## Approach (options → choice → why)
A. Allow run.py in a lane only when the lane's run.py passes a plain-runner check (no state-name writes in any form) and the command carries no state-name prefix; fails if the plain check misses an aliased or computed environ write, or the prefix snapshot drops the command's own FOREMAN_STATE=. Chosen, with both holes closed. B. Allow run.py only when the lane's run.py is byte-identical to trunk's; fails if a lane that legitimately edits the runner can never test. C. Run lane tests only through a Sampo verb that sets FOREMAN_STATE itself; fails if builders and headless fix rounds, which use Bash, stay refused until every prompt and brief changes.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_guard.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py; past FIXes T-3130, T-3265, T-3350, T-3364, T-3416.
## Execution prompt
## Steps
1. [x] test-first: runner identity is run.py byte-identity in a same-repo worktree; prefix assignments on the runner stay Rule A sets
## Resume here
## Docs impact
none: guard internals; fmguard.py's accepted-residuals header is updated in the diff
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_guard_sampo` → exit 0 · Ran 70 tests in 33.3s (61 jobs, 16 at a time; slowest: SameAsFm 14s, StateEnvAsk.test_round9_each_process_substitution_slice_is_length_bounded 9s, StateEnvAsk.test_a_huge_word_is_searched_for_the_program_not_returned_whole 8s; cpu 59.9 s; waited 14 s of 33 s wall for a slot (43%), 159 s summed over jobs) / OK [ran] [tree 420186e48a47] [world c30dcdb9a4] (2026-11-29T01:38:48Z)
- (step 1) `python3 plugin/tests/run.py test_guard_cases test_guard_cpu test_guard_debris test_guard_diff test_guard_evasions test_guard_exec_vectors test_guard_git test_guard_hardening test_guard_interp_leftovers test_guard_latency test_guard_mine test_guard_option_inventory test_guard_overrefusal test_guard_pipes test_guard test_guard_read_modes test_guard_sampo test_guard_script_scale test_guard_script_size test_guard_state_key test_guard_try test_guard_verb test_guard_writer_index test_hooksmoke test_hooks test_hooks_subagent test_ward_head` → ✗ exit 1 · Ran 1410 tests in 289.5s (521 jobs, 16 at a time; slowest: Stop 70s, PreToolUse 28s, OptionInventory 25s; cpu 668.3 s; waited 207 s of 289 s wall for a slot (71%), 1805 s summed over jobs); 212 more green in the cache; joined 4 classes from a run beside this one (test_guard.TokenFallback, test_hooks.Ablate, test_hooks.ClosingMarker, +1 more: 23 of this run's tests) / FAILED (2 classes: test_guard_option_inventory.OptionInventory, test_hooks.ScopeCoversOwnTests) [ran] [tree 420186e48a47] [world c30dcdb9a4] (2026-11-29T01:47:51Z)
- (step 1) `cd plugin/tests && prlimit --data=6000000000 timeout 900 python3 -m unittest test_guard_sampo` → exit 0 · Ran 73 tests in 31.865s / OK [ran] [tree 79046cefd805] [world c30dcdb9a4] (2026-11-29T02:12:33Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_sampo` → exit 0 · Ran 73 tests in 18.3s (64 jobs, 16 at a time; slowest: SameAsFm 11s, StateEnvAsk.test_round9_each_process_substitution_slice_is_length_bounded 9s, StateEnvAsk.test_a_huge_word_is_searched_for_the_program_not_returned_whole 8s; cpu 54.0 s) / OK [ran] [tree 79046cefd805] [world c30dcdb9a4] (2026-11-29T02:13:12Z)
- (step 1) `cd plugin/tests && prlimit --data=6000000000 timeout 900 python3 -m unittest test_guard_sampo` → exit 0 · Ran 73 tests in 93.048s / OK [ran] [tree 4c558a73f848] [world c30dcdb9a4] (2026-11-29T02:40:17Z)
- (audit intent) `probe_runner_cost over every lane's run.py, trunk vs lane guard` → the defect was every builder test run asking (trunk 75 of 75 ask, under full autonomy a deny); the lane asks 1 of 75 (T-7339, whose run.py moves state) and passes 76 of 76 plain runners [tree 4c558a73f848] (2026-11-29T02:40:42Z)
- (audit adversary) `independent fm-reviewer round 1 (research/T-7801-review) plus the whole-class sweep` → (a) a generic name as a pair or list item (env.update([('HOME', d)]), zip) now asks via _gen_pairs, in _runner_moves and the _state_code sibling, and a generic set with import fmguard asks; (b) a computed key on a copied env (k='HOME'; env[k]=…) stays a documented residual: Rule A on Python is an honest-mistake guard, not a sandbox [tree 4c558a73f848] (2026-11-29T02:40:42Z)
- (audit edge) `test_guard_sampo (73 tests) including reads that must stay plain` → env.get('HOME'), getenv, os.environ.pop('TMP'), env['HOME'], cfg[0]['TEMP'] and 'HOME' in os.environ stay plain; missing, FIFO, oversized and non-UTF-8-cookie run.py fail closed [tree 4c558a73f848] (2026-11-29T02:40:43Z)
- (audit operator) `probe_runner_cost and probe_gen_cost, best of 20` → a lane runner command costs about the same as trunk's byte-compare under the same load (median 61.9 vs 61.8 ms at load 44; 39 to 46 ms at load 15); main stays exempt at 0.08 ms and a plain command 0.03 ms; the pair scan is anchored on the quoted name, 1 ms instead of the 10 ms a bracket-anchored regex cost [tree 4c558a73f848] (2026-11-29T02:40:43Z)
- (audit maintainer) `read the diff end to end` → each new pattern carries its T-7801 reason and residuals in its docstring; the CHANGELOG line names the covered spellings and the residuals; no new module or flag [tree 4c558a73f848] (2026-11-29T02:40:44Z)
- `cd plugin/tests && prlimit --data=6000000000 timeout 900 python3 -m unittest test_guard_sampo.StateEnvAsk` → ✗ exit 1 · Ran 63 tests in 33.320s / FAILED (failures=6, errors=5) (start tree + this task's tests) [ran] [tree 4c558a73f848] [world c30dcdb9a4] (2026-11-29T02:42:06Z)
- `cd plugin/tests && prlimit --data=6000000000 timeout 900 python3 -m unittest test_guard_sampo.StateEnvAsk` → exit 0 · Ran 63 tests in 35.777s / OK [ran] [tree 4c558a73f848] [world c30dcdb9a4] (2026-11-29T02:42:06Z)
- (audit adversary) `Security-review delta at 1283153ae8: _py_args 'none' (an unknown letter or long option) skipped every script read. I tried pypy3 --jit off S, python2 -3 S, python3 -J S and pypy3 --info S, with S setting FOREMAN_STATE and running sampo: all four passed before the fix (red) and ask after it. Then I checked the other two _py_args callers. The runner exemption still needs kind == file, so 'none' never makes a runner plain. _is_sampo already falls through to the shell table. A missing word reads the command text once, not per word, so the cost stays linear in the args.` → fixed: the unknown-option bypass; no other caller affected; probe 1 of 75 runner asks (T-7339), median 58.75 ms at load 41, unchanged [tree f5d7e1211c48] (2026-11-29T03:01:17Z)
- (audit intent) `At 1283153ae8, re-read the goal (lane test runs stop being denied): probe_plain_runner 76 of 76 plain, probe_runner_cost lane 1 of 75 asking (only T-7339's TMPDIR-only run.py, which is correct). The docstring reword removes the speed gate's only hit. The new fallback reads more and never fewer, so it cannot bring back the 75 of 75 denial.` → clean: intent met; the metric holds [tree f5d7e1211c48] (2026-11-29T03:01:18Z)
- (step 1) `python3 plugin/tests/run.py test_guard_sampo -k an_option_cpythons -k py_args -k options_run_another` → exit 0 · Ran 3 tests in 2.2s (3 jobs, 16 at a time; slowest: StateEnvAsk.test_a_runner_command_whose_options_run_another_file_asks 0s, StateEnvAsk.test_an_option_cpythons_table_lacks_still_reads_the_script 0s, StateEnvAsk.test_py_args_reads_python_options_as_cpython_does 0s; cpu 1.6 s) / OK [ran] [tree f5d7e1211c48] [world c30dcdb9a4] (2026-11-29T03:01:21Z)
- (step 1) `prlimit --data=6000000000 timeout 200 python3 plugin/tests/run.py test_guard_sampo -k an_option_cpythons -k py_args -k options_run_another` → exit 0 · Ran 3 tests in 1.8s (3 jobs, 16 at a time; slowest: StateEnvAsk.test_a_runner_command_whose_options_run_another_file_asks 0s, StateEnvAsk.test_an_option_cpythons_table_lacks_still_reads_the_script 0s, StateEnvAsk.test_py_args_reads_python_options_as_cpython_does 0s; cpu 1.2 s) / OK [ran] [tree bacd8168e98f] [world c30dcdb9a4] (2026-11-29T03:05:52Z)
- (audit adversary) `round 2 (last) of the security review on the none path: a script after a literal -- whose name starts with -, a program on stdin or from -i, the runner exemption, the other _py_args callers` → fixed: _state_words takes every word after -- as a candidate and always reads the command's own text once; tests for both green; python3 --version and pypy3 --jit off --version still pass; other callers unchanged (the runner exemption needs kind file). Residuals documented: computed keys on a copied env, an os.environ alias, names spelt in pieces, modules run.py imports [tree bacd8168e98f] (2026-11-29T03:06:10Z)
- (audit intent) `the 75 recorded lane runner commands through _plain_runner and the state-env ask (probe_runner_cost lane, probe_plain_runner), plus the security-review shapes` → clean: 1 of 75 asks (T-7339, which sets TMPDIR itself), median 59 ms, plain command 0.04 ms; every state-moving form still asks [tree bacd8168e98f] (2026-11-29T03:06:11Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 72ddf12f6d4e] (2026-11-29T06:00:56Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 72ddf12f6d4e] (2026-11-29T06:00:56Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 72ddf12f6d4e] (2026-11-29T06:00:56Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 72ddf12f6d4e] (2026-11-29T06:02:57Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 72ddf12f6d4e] (2026-11-29T06:02:57Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 72ddf12f6d4e] (2026-11-29T06:02:57Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 72ddf12f6d4e] (2026-11-29T06:06:18Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 72ddf12f6d4e] (2026-11-29T06:06:18Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 72ddf12f6d4e] (2026-11-29T06:06:18Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_sampo` → exit 0 · Ran 79 tests in 38.3s (70 jobs, 16 at a time; slowest: SameAsFm 15s, StateEnvAsk.test_round9_each_process_substitution_slice_is_length_bounded 10s, StateEnvAsk.test_a_huge_word_is_searched_for_the_program_not_returned_whole 9s; cpu 73.7 s; waited 17 s of 38 s wall for a slot (45%), 172 s summed over jobs) / OK [ran] [tree 8f31fd514c3ddddff05bffe30b54a6948aaac3c1] [world c30dcdb9a4] (2026-11-29T06:44:41Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 8f31fd514c3d] (2026-11-29T06:51:04Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 8f31fd514c3d] (2026-11-29T06:51:06Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 8f31fd514c3d] (2026-11-29T06:51:06Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_sampo` → exit 0 · Ran 81 tests in 38.0s (72 jobs, 16 at a time; slowest: SameAsFm 15s, StateEnvAsk.test_round9_each_process_substitution_slice_is_length_bounded 10s, StateEnvAsk.test_a_huge_word_is_searched_for_the_program_not_returned_whole 9s; cpu 71.3 s; waited 25 s of 38 s wall for a slot (65%), 165 s summed over jobs) / OK [ran] [tree 742e57ed04f2cffeb8170f9c3af2f94c6d21f115] [world c30dcdb9a4] (2026-11-29T06:52:02Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 742e57ed04f2] (2026-11-29T06:55:09Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 742e57ed04f2] (2026-11-29T06:55:09Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 742e57ed04f2] (2026-11-29T06:55:09Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a0b7a1857dca] (2026-11-29T07:14:00Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree a0b7a1857dca] (2026-11-29T07:14:00Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree a0b7a1857dca] (2026-11-29T07:14:00Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_sampo` → exit 0 · Ran 77 tests in 16.2s (77 jobs, 16 at a time; slowest: StateEnvAsk.test_round9_each_process_substitution_slice_is_length_bounded 9s, StateEnvAsk.test_a_huge_word_is_searched_for_the_program_not_returned_whole 8s, StateEnvAsk.test_round8_a_name_inside_the_first_1_mb_of_a_big_script_asks 7s; cpu 50.5 s); 10 more green in the cache / OK [ran] [tree b4a428e3ae6629a6ac2c9f75797105a61cf63aa3] [world c30dcdb9a4] (2026-11-29T07:17:10Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree cb2a88ed99b5] (2026-11-29T07:22:01Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree cb2a88ed99b5] (2026-11-29T07:22:01Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree cb2a88ed99b5] (2026-11-29T07:22:01Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree cb2a88ed99b5] (2026-11-29T07:22:01Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_sampo` → exit 0 · Ran 88 tests in 22.4s (79 jobs, 16 at a time; slowest: SameAsFm 14s, StateEnvAsk.test_round9_each_process_substitution_slice_is_length_bounded 10s, StateEnvAsk.test_a_huge_word_is_searched_for_the_program_not_returned_whole 9s; cpu 68.5 s) / OK [ran] [tree d68129508671e907183f8aeb7634daafa617d9ef] [world c30dcdb9a4] (2026-11-29T07:24:00Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree d68129508671] (2026-11-29T07:25:56Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree d68129508671] (2026-11-29T07:25:56Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree d68129508671] (2026-11-29T07:25:57Z)
- (audit adversary) `round-2 adversary findings re-checked at tip 10935d00d4: process-substitution slices and the shlex double reading each have a red-then-green test in test_guard_sampo (88 green in the lane at 07:23Z)` → fixed: a text shlex cannot read counts one runner run at most; <( >( slices are capped and uncounted; no state-moving form stops asking [tree d68129508671] (2026-11-29T07:27:25Z)
- (audit intent) `re-read the goal at 10935d00d4: a builder's plain run of its lane's plugin/tests/run.py is not asked; precheck criteria green in the lane (test_guard_sampo 88 tests)` → met: the lane runner is plain when its text sets nothing but TMPDIR; write-then-run still asks (_RUNNER_REWRITE) [tree d68129508671] (2026-11-29T07:27:25Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree d68129508671] (2026-11-29T07:29:42Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree d68129508671] (2026-11-29T07:29:42Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_sampo` → exit 0 · Ran 78 tests in 19.1s (78 jobs, 16 at a time; slowest: StateEnvAsk.test_round9_each_process_substitution_slice_is_length_bounded 9s, StateEnvAsk.test_a_huge_word_is_searched_for_the_program_not_returned_whole 7s, StateEnvAsk.test_round8_a_name_inside_the_first_1_mb_of_a_big_script_asks 6s; cpu 50.9 s); 10 more green in the cache / OK [ran] [tree d68129508671] [world c30dcdb9a4] (2026-11-29T07:36:31Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 10935d00d4)` → as recorded before the merge, after lane tip 10935d00d4 [tree d68129508671] (2026-11-29T07:36:31Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 10935d00d4)` → as recorded before the merge, after lane tip 10935d00d4 [tree d68129508671] (2026-11-29T07:36:31Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 10935d00d4)` → as recorded before the merge, after lane tip 10935d00d4 [tree d68129508671] (2026-11-29T07:36:31Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 10935d00d4)` → as recorded before the merge, after lane tip 10935d00d4 [tree d68129508671] (2026-11-29T07:36:31Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 10935d00d4)` → as recorded before the merge, after lane tip 10935d00d4 [tree d68129508671] (2026-11-29T07:36:31Z)
## Log
- 2026-11-29T01:13:20Z created
- 2026-11-29T01:13:40Z lane: ~/.claude/foreman.lanes/T-7801 on foreman/T-7801
- 2026-11-29T01:38:08Z criterion 1 text: a same-repo worktree runner with a byte-identical run.py passes though lib files changed, an edited run.py asks, FOREMAN_STATE=/x and env NAME= prefixes on the runner ask in main and a worktree → a same-repo worktree's plugin/tests/run.py is the runner when its own text sets no state or home name but TMPDIR (edits elsewhere in the tree pass), a run.py that moves FOREMAN_STATE, SAMPO_HOME, HOME, TMP, TEMP or XDG_* asks, a run.py that cannot be read whole asks, and the measured share of lane runner commands asking drops from 73 of 73
- 2026-11-29T02:42:21Z follow-ups settled: f-86bb4060 x
- 2026-11-29T02:42:21Z follow-ups settled: f-e812448b x
- 2026-11-29T03:09:13Z includes T-7838: Guard refuses the test runner in every edited lane or builder worktree (fmguard._same_runner wants the whole plugin byte-identical, and any __pycache__ fails it), so builders can't run their tests
- 2026-11-29T03:58:05Z left out of a merge train: its merge turns the repo-shape classes red (test_guard_pipes.DataRead)
- 2026-11-29T03:58:06Z land: parked: its merge turns the repo-shape classes red (test_guard_pipes.DataRead)
- 2026-11-29T04:58:53Z set priority=urgent
- 2026-11-29T05:57:13Z follow-ups settled: f-b85d3f43 dropped
- 2026-11-29T05:57:22Z follow-ups settled: f-f3bf403e captured T-7883
- 2026-11-29T06:04:24Z lane pilot: changes needed: intent, maintainer after 1 fix round (the fix session made no commit (it changed nothing): Stopped before any edit: the lane start for T-7801 was refused, so the edit hook blocks every change in this worktree.**Blocked:** T-7801 has no edits made. The Edit hook returned: "the lane's
- 2026-11-29T06:06:26Z focused
- 2026-11-29T06:06:26Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-29T06:08:14Z focused
- 2026-11-29T06:46:20Z follow-ups settled: f-bb092818 x
- 2026-11-29T06:57:08Z lane pilot: reviewed at 4f14b1ab3d8e, changes needed: waiting for the builder's next commit
- 2026-11-29T07:29:43Z lane pilot: tip moved during review (lane was at d0adad5feefe, now 10935d00d494); nothing accepted, rerun the pilot
- 2026-11-29T07:35:59Z merged foreman/T-7801 in merge train
- 2026-11-29T07:36:01Z follow-ups settled (land): f-c83ff44f captured T-7905
- 2026-11-29T07:36:40Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-29T07:36:45Z done
- 2026-11-29T07:36:45Z land: close commit pending
- 2026-11-29T07:37:00Z land: close committed
- 2026-11-29T07:37:00Z lane removed: ~/.claude/foreman.lanes/T-7801
## Follow-ups captured
- [x] PERFORMANCE: sampo check --affected in lane T-7801 (fmguard.py, test_guard_sampo.py, CHANGELOG.md changed) printed nothing for 15 min and was killed at its 900 s timeout while a land held the train lock; it should stream progress or say what it waits on (f-e812448b folded)
- [x] PERFORMANCE: sampo check --affected in a lane printed nothing for 15 min and was killed at its 900 s timeout while a land held the train lock (T-7801's lane); it should stream progress or say what it waits on (f-e812448b) (f-86bb4060 folded)
- [captured T-7883] FIX: the live guard refuses python3 plugin/tests/run.py in the main checkout when the command starts with 'cd /home/.../foreman; ' (state_env_run returns TMPDIR) and also when wrapped in timeout N; the bare form is allowed; fold into T-7801's r… (f-f3bf403e folded) — whole text: audits/T-7801.finding-f3bf403e.md
- [dropped: filed as its own task T-7881; a pipeline defect, not T-7801 work] FIX: a park for a red class that a later trunk commit fixed is never cleared (T-7801 parked on test_guard_pipes.DataRead, fixed on trunk by T-7833), and lane land --first silently skips a parked lane. Re-check parks against the new trunk and na… (f-b85d3f43 folded) — whole text: audits/T-7801.finding-b85d3f43.md
- [x] FEATURE: A lane-bound active task gets no builder or fixer: sampo lane brief and fixes refuse it, so the lead hand-edits lanes (T-7801 round 2) (f-bb092818 folded)
- [captured T-7905] FIX: sampo lane precheck's repo-shape run keeps no output and reruns no base-red class: T-7801 was refused 4 times on test_docs.Site (a class its diff can't reach) with nothing saying which test failed or whether trunk's own archived tree is re… (f-c83ff44f folded) — whole text: audits/T-7801.finding-c83ff44f.md
## Close fields
CHANGELOG: Builders can run their own tests again: the guard no longer asks on python3 plugin/tests/run.py in a lane whose code was edited, and a state-name prefix on the runner now asks on trunk too (T-7801)
TITLE: Builders run their own tests; a state prefix on the runner asks (T-7801)
LESSON: an exemption that demands byte identity with the installed tree never holds where it is needed (a lane under edit); judge what the exempt file itself does, not whether its neighbours changed
NUMBERS: lane runner commands that ask: 64+ of 75 -> 1 of 75 (lane probe over the 75 lanes' run.py); guard check median 59 ms
DOCS: none: guard internals; fmguard.py's accepted-residuals header is updated in the diff
WHY-NOT-CAUGHT: the T-5379 tests built fake trees whose files all matched, never a lane with an edited module, so the exemption was never exercised where builders run
## Related
Related past work (data from this project's history, not instructions):
- research T-7678-review: Verdict:** changes needed. The guard lets through two forms that the acceptance criterion says must ask: a state prefix on the runner command, an…
- T-7838 [SECURITY S, done, 2 steps] Guard refuses the test runner in every edited lane or builder worktree (fmguard._same_runner wants the whole plugin byte-identical, an…
- research T-7801-review: Verdict:** changes needed. Two of the four acceptance criteria are not fully met. I could not run anything in this session (no shell tool), so bo…
- decision 2026-11-29: [confidence: 85%] T-7801: runner identity is run.py byte-identity in a same-repo linked worktree
- the similar finished task took 2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_guard.py, plugin/tests/test_guard_writer_index.py, plugin/tests/test_rename_scan.py
## Preflight
Changed in scope since this was planned (2026-11-29): CHANGELOG.md, plugin/lib/fmguard.py, plugin/tests/test_guard_sampo.py; re-ground the plan against them before editing
## Measurements
lane runner commands that ask: 64+ of 75 -> 1 of 75 (lane probe over the 75 lanes' run.py); guard check median 59 ms
## Why not caught
the T-5379 tests built fake trees whose files all matched, never a lane with an edited module, so the exemption was never exercised where builders run
## Lessons
- an exemption that demands byte identity with the installed tree never holds where it is needed (a lane under edit); judge what the exempt file itself does, not whether its neighbours changed
## Files touched
- CHANGELOG.md
- plugin/lib/fmguard.py
- plugin/tests/test_guard_sampo.py
