---
id: T-8041
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/fmguard.py, plugin/lib/sampo/prove.py, plugin/tests/test_guard_overrefusal.py, plugin/tests/test_guard_sampo.py, plugin/tests/fixtures/guard_allow.jsonl]
depends_on: []
source: discovered
created: 2026-11-29T14:13:09Z
updated: 2026-11-29T16:25:50Z
asked: derived
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_guard_overrefusal.py plugin/tests/test_guard_sampo.py -q, python3 -m pytest plugin/tests/test_guard.py plugin/tests/test_guard_cases.py -q, python3 -m pytest plugin/tests/test_prove.py -q]
base: 56d584e1f6eed5e4e7afbd6598ead2997db9da7a
base_tree: 10585fbf4d3754fc65593bcdd5de3767c946dfcd
reviewed_tip: 6914b5db46a4d4c7610cd43b7d3d99fcfaf868b5
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard_sampo.py; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard_sampo.py
accepted_tip: 6914b5db46a4d4c7610cd43b7d3d99fcfaf868b5
accepted_at: 1795966592.0
lane_stop: merged 2026-11-29T16:08:45Z
run_kept: ~/.claude/foreman.lanes/T-8041
resume_why: its builder stopped with nothing running in its lane for 0.6 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it
recoveries: [run_unfinished@2026-11-29T16:09:14Z]
verified: strong
start_refused: T-8041 is done
---
# Guard false positives on test-runner commands: run.py named in a grep pattern/operand or in a quoted sampo task evidence/prove --run counts as a runner rewrite; cd + relative runner path is no runner (TMPDIR refusal)
## Raw request
> Guard false positives on test-runner commands: run.py named in a grep pattern/operand or in a quoted sampo task evidence/prove --run counts as a runner rewrite; cd + relative runner path is no runner (TMPDIR refusal)
## Interpretation
Reading 1: The rewrite check flags any command whose text contains run.py, so harmless mentions fail. Fix it by recognizing benign mention shapes (run.py as a grep pattern or operand, as a cat/head/tail/wc operand, or quoted after --run in sampo task evidence/prove) and by resolving a cd into a Sampo worktree followed by a relative runner path as a real runner invocation, while keeping the write shapes asking. Reading 2: Only step 1 is in scope now, the failing tests, and steps 2 and 3 wait for a later turn. Reading 1 holds. The criteria command runs test_guard_state against both benign and write shapes, so it can only pass once the classifier change is in, and the brief lists all three steps as one task.
## Assumptions (confidence)
## Acceptance criteria
- [x] the benign shapes pass and the write shapes still ask — verify with `python3 plugin/tests/run.py test_guard_sampo`
## Non-goals
## Approach (options → choice → why)
1. use what exists: Add the benign-mention shapes as cases in the existing test_guard_state suite and count them inside state_env_run before the rewrite check, reusing the shell tokenizer already used there. Fails if: the tokenizer does not expose quoting, so the --run operand cannot be told apart from an unquoted runner path. 2. do less: Add an exact-match allowlist for the three named shapes only and leave cd handling for a later task. Likely outcome: the listed benign shapes pass and the write shapes still ask, but other grep and cat variants with unusual flags may still false-positive, and the cd case stays open. 3. new module: Write a separate parser for mention detection and call it from the guard. Likely outcome: the logic duplicates the tokenizer, adds a second place where write shapes can slip through, and takes longer than the brief warrants. Choice 1 (65%): the existing tokenizer and test suite already cover the write shapes, so extending them keeps the change small and the failure mode visible. Option 2 is the fallback if the tokenizer turns out not to preserve quoting.
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing tests for the benign mention shapes (grep pattern/operand, cat/head/tail/wc operand, quoted --run of task evidence/prove) and the write shapes that must still ask
2. [x] count benign mentions in state_env_run and subtract them from the rewrite check
3. [x] cd into a Sampo worktree + relative runner path counts as the runner when the cd target resolves statically
## Resume here
## Docs impact
none: the lane's commits change no docs file (drafted by the land)
## Verification evidence
- `python3 plugin/tests/run.py test_guard_sampo` → exit 0 · Ran 88 tests in 32.7s (79 jobs, 16 at a time; slowest: SameAsFm 15s, StateEnvAsk.test_a_huge_word_is_searched_for_the_program_not_returned_whole 10s, StateEnvAsk.test_round9_each_process_substitution_slice_is_length_bounded 10s; cpu 73.2 s; waited 12 s of 33 s wall for a slot (36%), 129 s summed over jobs) / OK (start tree: baseline, a test-only repair of a trunk red) [ran] [tree ad0e3b4b31a4] [world c30dcdb9a4] (2026-11-29T14:26:46Z)
- `python3 plugin/tests/run.py test_guard_sampo` → ✗ exit 1 · Ran 90 tests in 27.6s (81 jobs, 16 at a time; slowest: SameAsFm 15s, StateEnvAsk.test_a_huge_word_is_searched_for_the_program_not_returned_whole 10s, StateEnvAsk.test_round9_each_process_substitution_slice_is_length_bounded 10s; cpu 73.9 s) / FAILED (2 classes: test_guard_sampo.StateEnvAsk.test_a_cd_to_a_written_path_keeps_the_runner, test_guard_sampo.StateEnvAsk.test_a_mention_that_only_reads_the_runner_or_runs_it_through_sampo_passes) [ran] [tree ad0e3b4b31a4] [world c30dcdb9a4] (2026-11-29T14:26:46Z)
- `python3 -m unittest plugin.tests.test_guard_sampo.StateEnvAsk.test_a_mention_that_only_reads_the_runner_or_runs_it_through_sampo_passes plugin.tests.test_guard_sampo.StateEnvAsk.test_a_cd_to_a_written_path_keeps_the_runner` → ✗ exit 1 · Ran 2 tests in 7.5s (2 jobs, 16 at a time; slowest: StateEnvAsk.test_a_mention_that_only_reads_the_runner_or_runs_it_through_sampo_passes 0s, StateEnvAsk.test_a_cd_to_a_written_path_keeps_the_runner 0s; cpu 6.9 s) / FAILED (2 classes: test_guard_sampo.StateEnvAsk.test_a_mention_that_only_reads_the_runner_or_runs_it_through_sampo_passes, test_guard_sampo.StateEnvAsk.test_a_cd_to_a_written_path_keeps_the_runner) (start tree + this task's tests) [ran] [tree 9ccb42bdc870] [world c30dcdb9a4] (2026-11-29T15:08:27Z)
- `python3 -m unittest plugin.tests.test_guard_sampo.StateEnvAsk.test_a_mention_that_only_reads_the_runner_or_runs_it_through_sampo_passes plugin.tests.test_guard_sampo.StateEnvAsk.test_a_cd_to_a_written_path_keeps_the_runner` → exit 0 · Ran 0 tests in 4.2s (0 jobs, 16 at a time; slowest: ; cpu 3.9 s); 80 more green in the cache / OK [ran] [tree 9ccb42bdc870] [world c30dcdb9a4] (2026-11-29T15:08:27Z)
- (step 2) `python3 ~/.claude/foreman.lanes/T-8041/plugin/tests/run.py test_guard_sampo` → exit 0 · Ran 0 tests in 3.2s (0 jobs, 16 at a time; slowest: ; cpu 3.0 s); 90 more green in the cache / OK [ran] [tree 9ccb42bdc870] [world c30dcdb9a4] (2026-11-29T15:08:40Z)
- (step 3) `python3 ~/.claude/foreman.lanes/T-8041/plugin/tests/run.py test_guard_sampo` → exit 0 · Ran 0 tests in 4.3s (0 jobs, 16 at a time; slowest: ; cpu 4.1 s); 90 more green in the cache / OK [ran] [tree 9ccb42bdc870] [world c30dcdb9a4] (2026-11-29T15:08:52Z)
- (audit adversary) `fm-reviewer adversary pass over the runner reads-only waiver; its one HIGH (a duplicate --run hides an unread write, argparse runs the last value) fixed with three refusal cases (--run twice, --run= twice, mixed); test_guard_sampo 90/90 green` → 1 HIGH found and fixed; none left [tree c42831df0413] (2026-11-29T15:17:50Z)
- (audit intent) `read the brief's two false positives (a runner mention that only reads run.py; cd /abs && relative runner) against the diff: both shapes now pass in StateEnvAsk tests while every write/redirect/alias/substitution shape still asks` → both false positives gone; every rewrite shape still asked [tree c42831df0413] (2026-11-29T15:17:50Z)
- (audit adversary) `fm-reviewer round 2 read _reads_only_seg and the waiver flag sets at 6914b5db46: value flags need a plain value matching [A-Za-z0-9][\w.:-]*, unknown flags, abbreviations, -- and = on a bool flag fail closed, --run is judged recursively` → no input the waiver passes writes or replaces run.py or runs a second command; approve [tree 3532bb3d0cc4] (2026-11-29T15:36:29Z)
- (audit intent) `the waiver now refuses a command-shaped --step/--ac value in both the = and the next-word forms, the round-1 finding; 921 tests in test_guard_sampo, test_guard_pipes and test_guard ran with only the known env reds PluginChanges and DataPythonAfter` → matches the task: a reads-only sampo evidence/prove call stays waived, a smuggled command does not [tree 3532bb3d0cc4] (2026-11-29T15:36:30Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_sampo` → exit 0 · Ran 90 tests in 43.2s (81 jobs, 16 at a time; slowest: SameAsFm 17s, StateEnvAsk.test_round9_each_process_substitution_slice_is_length_bounded 11s, StateEnvAsk.test_a_huge_word_is_searched_for_the_program_not_returned_whole 10s; cpu 72.9 s; waited 20 s of 43 s wall for a slot (47%), 231 s summed over jobs; left free slots to others: fair share 10 s of 43 s wall) / OK [ran] [tree 582e91f6e7ee] [world c30dcdb9a4] (2026-11-29T16:10:03Z)
- (step 1) `python3 plugin/tests/run.py test_guard_sampo` → exit 0 · Ran 90 tests in 43.2s (81 jobs, 16 at a time; slowest: SameAsFm 17s, StateEnvAsk.test_round9_each_process_substitution_slice_is_length_bounded 11s, StateEnvAsk.test_a_huge_word_is_searched_for_the_program_not_returned_whole 10s; cpu 72.9 s; waited 20 s of 43 s wall for a slot (47%), 231 s summed over jobs; left free slots to others: fair share 10 s of 43 s wall) / OK [ran] [tree 582e91f6e7ee] [world c30dcdb9a4] (2026-11-29T16:10:03Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6914b5db46)` → as recorded before the merge, after lane tip 6914b5db46 [tree 582e91f6e7ee] (2026-11-29T16:10:03Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6914b5db46)` → as recorded before the merge, after lane tip 6914b5db46 [tree 582e91f6e7ee] (2026-11-29T16:10:03Z)
## Log
- 2026-11-29T14:13:09Z created
- 2026-11-29T14:13:53Z planning pass: wrote interpretation, approach from one model call
- 2026-11-29T14:14:00Z planning pass: scope plugin/lib/fmguard.py, plugin/lib/sampo/prove.py, plugin/tests/test_guard_overrefusal.py, plugin/tests/test_guard_sampo.py, plugin/tests/fixtures/guard_allow.jsonl
- 2026-11-29T14:16:20Z lane: ~/.claude/foreman.lanes/T-8041 on foreman/T-8041
- 2026-11-29T14:17:44Z criterion 1 verify: `python3 plugin/tests/run.py test_guard_state` → `python3 plugin/tests/run.py test_guard_sampo`
- 2026-11-29T16:08:45Z merged foreman/T-8041 in merge train
- 2026-11-29T16:08:51Z steps settled (land): step 1 took criterion 1's run (python3 plugin/tests/run.py test_guard_sampo)
- 2026-11-29T16:10:12Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-29T16:10:18Z done
- 2026-11-29T16:10:18Z land: close commit pending
- 2026-11-29T16:25:48Z committed 192a26ae45 (1 file)
- 2026-11-29T16:25:49Z land: close committed
- 2026-11-29T16:25:50Z lane removed: ~/.claude/foreman.lanes/T-8041
## Follow-ups captured
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
none: not given by the lane's builder (drafted by the land; no catch-it-earlier follow-up is filed)
## Lessons
- none: not given by the lane's builder (drafted by the land; its code is on trunk)
## Files touched
- plugin/lib/fmguard.py
- plugin/tests/test_guard_sampo.py
