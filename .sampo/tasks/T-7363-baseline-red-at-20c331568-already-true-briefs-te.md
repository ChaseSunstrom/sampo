---
id: T-7363
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/prove.py, plugin/tests/test_lane_brief.py, plugin/tests/test_proof_red_on_unfixed.py, plugin/tests/test_proof.py, plugin/tests/test_close_gates.py]
depends_on: []
source: discovered
created: 2026-11-27T13:51:52Z
updated: 2026-11-28T13:47:28Z
asked: derived
planned_by: run-plan
plan_verify: [python3 -m unittest discover -s plugin/tests -p test_lane_brief.py, python3 -m unittest discover -s plugin/tests -p test_proof_red_on_unfixed.py, python3 -m unittest discover -s plugin/tests -p test_proof.py]
group: AlreadyTrue red on base
base: 9dcd0aec5ccb1f44135f09e172c123ff37fe0260
base_tree: b3a9c53b376a2a78ba6a037680bbb09c08b87892
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-28T10:22:38Z
plan0_scope: [plugin/lib/sampo/prove.py, plugin/tests/test_lane_brief.py, plugin/tests/test_proof_red_on_unfixed.py, plugin/tests/test_proof.py]
builder_model: haiku
review_tree: 4c8e08375fd4
ptier: trivial
ptier_why: tests only
verified: strong
builder_returned: 2026-11-28T11:24:05Z
returned_tip: f0a4936b28bda97c1521c0bbc69e8fc5c8442078
pilot_for: 2026-11-28T11:24:05Z
pilot_reason: fm audit run: no verdict for intent (refused: its Read or Grep was denied again, so it has no verdict, finding or audit)
pilot_done_at: 2026-11-28T12:53:27Z
pilot_exc_tip: f0a4936b28bda97c1521c0bbc69e8fc5c8442078
pilot_exc_tries: 2
pilot_outcome: exception
pilot_done_for: 2026-11-28T11:24:05Z
pilot_done_tip: f0a4936b28bda97c1521c0bbc69e8fc5c8442078
lane_stop: merged 2026-11-28T13:47:22Z
---
# Baseline red at 20c331568, already-true briefs: test_lane_brief.AlreadyTrue (8 tests) refused by 'its verify selects only tests that predate this task', plus PostMergeProof and proof_red_on_unfixed overlay
## Raw request
> Baseline red at 20c331568, already-true briefs: test_lane_brief.AlreadyTrue (8 tests) refused by 'its verify selects only tests that predate this task', plus PostMergeProof and proof_red_on_unfixed overlay
## Interpretation
Reading 1: each red test in AlreadyTrue, PostMergeProof and proof_red_on_unfixed is a real regression, so find the culprit commit and fix its code so the tests pass on trunk. Reading 2: the culprit commit deliberately changed the rule, so the tests are stale and their pins should be updated. Reading 1 holds: the brief asks for code fixes first and pins only where the culprit changed the rule on purpose, and the 'verify selects only tests that predate this task' refusal reads as a real defect in the verify path rather than an intended rule change.
## Assumptions (confidence)
## Acceptance criteria
- [x] AlreadyTrue, PostMergeProof and proof_red_on_unfixed.Run pass on trunk — verify with `python3 plugin/tests/run.py test_lane_brief.AlreadyTrue test_close_gates.PostMergeProof test_proof_red_on_unfixed.Run`
## Non-goals
## Approach (options → choice → why)
1. use what exists: run the three classes alone on trunk with plugin/tests/run.py, bisect with git log over the touched files to name each culprit commit, then fix code in that commit's area. Fails if: the bisect lands on a merge commit that mixes several changes, which needs manual splitting. 2. do less: pin the 8 AlreadyTrue tests and the other reds to current output without finding culprits. Likely outcome: the brief's pin rule is broken, and the refusal logic that the brief names stays unexplained. 3. do more: rewrite the verify selection so it accepts any test id. Fails if: it changes gate semantics beyond this brief and reopens the predates-this-task protection. Choice 1 (80%): bisect each class to its culprit, fix code first, and pin only where the culprit's commit message or diff shows a deliberate rule change. Option 2 skips the diagnosis the brief requires, and option 3 changes gate behavior beyond scope.
## Risks and rollback
## Execution prompt
## Steps
1. [x] run the classes alone on trunk; for each red name the culprit commit and whether code or pin is wrong
2. [x] fix each (code first; a pin only when the culprit deliberately changed the rule, with its reason), one commit per culprit
## Resume here
<!-- auto -->
- 2026-11-28T10:45:09Z steps 2/2 done
- git: foreman/T-7363; 0 uncommitted
- failures met: ugrep: warning: t0_a0.log: no such file or directory; ls: cannot access '.git': not a directory
## Docs impact
none: test-only changes; no user-facing behaviour or docs change
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lane_brief.AlreadyTrue test_close_gates.PostMergeProof test_proof_red_on_unfixed.Run` → exit 0 · Ran 50 tests in 29.3s (50 jobs, 16 at a time; slowest: PostMergeProof.test_post_merge_proof_is_for_the_exact_names_command_only 9s, PostMergeProof.test_post_merge_red_pending_running_or_reverted_proves_nothing 7s, PostMergeProof.test_a_green_excused_by_unrelated_or_flaky_proves_no_criterion_naming_the_excused_module 5s; cpu 97.7 s; waited 11 s of 29 s wall for a slot (39%), 81 s summed over jobs) / OK [ran] [tree cef2437cde42] [world c30dcdb9a4] (2026-11-28T10:42:34Z)
- (step 2) `python3 plugin/tests/run.py test_lane_brief.AlreadyTrue test_close_gates.PostMergeProof test_proof_red_on_unfixed.Run` → exit 0 · Ran 0 tests in 9.4s (0 jobs, 16 at a time; slowest: ; cpu 9.1 s); 50 more green in the cache / OK [ran] [tree cef2437cde42] [world c30dcdb9a4] (2026-11-28T10:42:51Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_brief.AlreadyTrue test_close_gates.PostMergeProof test_proof_red_on_unfixed.Run` → exit 0 · Ran 0 tests in 12.3s (0 jobs, 16 at a time; slowest: ; cpu 11.7 s); 50 more green in the cache / OK [ran] [tree cef2437cde42] [world c30dcdb9a4] (2026-11-28T10:44:00Z)
- (audit intent) `sampo:fm-reviewer a0afce23235c09109` → approve with nits, 3 findings [tree cef2437cde42] (2026-11-28T10:46:20Z)
- (audit adversary) `sampo:fm-reviewer a0afce23235c09109` → approve with nits, 0 findings [tree cef2437cde42] (2026-11-28T10:46:20Z)
- (audit intent) `read the diff against the brief: fixes are test-only, pins match the culprits' deliberate rules` → approve with nits; 3 LOW comment/fixture nits, fixed (real() docstring, SUITE_ENV comment, T-0009 to T-9999) [tree f23cb5ebabca] (2026-11-28T10:47:27Z)
- (audit adversary) `traced the diff for new sinks, subprocess and env leaks; checked louhi.py destructive sinks` → no new sink or env leak; SAMPO_NO_SUITE_SLOT passed per call; louhi sinks pre-existing, captured as T-7674 [tree f23cb5ebabca] (2026-11-28T10:47:28Z)
- (audit edge) `ran the edited classes: AlreadyTrue and PostMergeProof cases (same-tree, other-tree, past CACHE_DAYS, bare and named selections)` → AlreadyTrue 23 OK, PostMergeProof 16 OK after the nit fixes [tree f23cb5ebabca] (2026-11-28T10:47:28Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_brief.AlreadyTrue test_close_gates.PostMergeProof test_proof_red_on_unfixed.Run` → exit 0 · Ran 50 tests in 24.9s (50 jobs, 16 at a time; slowest: PostMergeProof.test_post_merge_proof_is_for_the_exact_names_command_only 10s, PostMergeProof.test_post_merge_red_pending_running_or_reverted_proves_nothing 7s, PostMergeProof.test_a_green_excused_by_unrelated_or_flaky_proves_no_criterion_naming_the_excused_module 5s; cpu 94.7 s; waited 11 s of 25 s wall for a slot (44%), 77 s summed over jobs) / OK [ran] [tree f23cb5ebabca] [world c30dcdb9a4] (2026-11-28T10:47:58Z)
- `python3 plugin/tests/run.py test_lane_brief.AlreadyTrue test_close_gates.PostMergeProof test_proof_red_on_unfixed.Run` → ✗ exit 1 · Ran 50 tests in 52.8s (50 jobs, 16 at a time; slowest: PostMergeProof.test_post_merge_proof_is_for_the_exact_names_command_only 10s, PostMergeProof.te … y_names_only_the_declared_files, test_close_gates.PostMergeProof.test_post_merge_green_on_another_code_tree_or_long_ago_proves_nothing, test_lane_brief.AlreadyTrue.test_an_all_green_task_past_the_size_cap_closes_and_is_never_size_checked, test_lane_brief.AlreadyTrue.test_brief_ready_closes_the_true_one_and_briefs_the_other, test_lane_brief.AlreadyTrue.test_every_criterion_green_closes_the_task_with_the_runs_as_evidence_and_no_builder, +7 more) (start tree: baseline, a test-only repair of a trunk red) [ran] [tree f23cb5ebabca] [world c30dcdb9a4] (2026-11-28T10:49:19Z)
- `python3 plugin/tests/run.py test_lane_brief.AlreadyTrue test_close_gates.PostMergeProof test_proof_red_on_unfixed.Run` → exit 0 · Ran 0 tests in 12.4s (0 jobs, 16 at a time; slowest: ; cpu 11.7 s); 50 more green in the cache / OK [ran] [tree f23cb5ebabca] [world c30dcdb9a4] (2026-11-28T10:49:19Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_brief.AlreadyTrue test_close_gates.PostMergeProof test_proof_red_on_unfixed.Run` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T10:49:19Z [ran] [tree f23cb5ebabca] [world c30dcdb9a4] (2026-11-28T10:49:30Z)
- (audit self) `self + sampo:fm-reviewer (intent, adversary, edge); 3 nits fixed, re-run 50 OK` → no findings [tree f23cb5ebabca] (2026-11-28T10:49:30Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_brief.AlreadyTrue test_close_gates.PostMergeProof test_proof_red_on_unfixed.Run` → exit 0 · Ran 50 tests in 74.4s (50 jobs, 16 at a time; slowest: PostMergeProof.test_post_merge_proof_is_for_the_exact_names_command_only 9s, PostMergeProof.test_post_merge_red_pending_running_or_reverted_proves_nothing 6s, PostMergeProof.test_a_green_excused_by_unrelated_or_flaky_proves_no_criterion_naming_the_excused_module 5s; cpu 98.4 s; waited 52 s of 74 s wall for a slot (70%), 685 s summed over jobs; left free slots to others: a priority run 13 s of 74 s wall) / OK [ran] [tree 4c8e08375fd480a8f56f39df49289a7f0fa8b2a3] [world c30dcdb9a4] (2026-11-28T11:25:21Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 4c8e08375fd4] (2026-11-28T13:31:21Z)
## Log
- 2026-11-27T13:51:52Z created
- 2026-11-27T13:52:09Z set priority=urgent
- 2026-11-27T14:00:29Z planning pass: wrote interpretation, approach from one model call
- 2026-11-27T14:00:46Z planning pass: scope plugin/lib/sampo/prove.py, plugin/tests/test_lane_brief.py, plugin/tests/test_proof_red_on_unfixed.py, plugin/tests/test_proof.py
- 2026-11-28T10:22:36Z lane: ~/.claude/foreman.lanes/T-7363 on foreman/T-7363
- 2026-11-28T10:22:38Z focused
- 2026-11-28T10:22:38Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-28T10:28:50Z set scope=['plugin/lib/sampo/prove.py', 'plugin/tests/test_lane_brief.py', 'plugin/tests/test_proof_red_on_unfixed.py', 'plugin/tests/test_proof.py', 'plugin/tests/test_close_gates.py']
- 2026-11-28T10:28:50Z scope widened to plugin/tests/test_close_gates.py: PostMergeProof's other-tree record is the pin for T-5732 (its own task's merge proves on a later tree; test_land_settle covers that)
- 2026-11-28T10:51:21Z done
- 2026-11-28T10:51:30Z committed eeb1b0237 (3 files)
- 2026-11-28T11:24:05Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T12:04:22Z lane pilot: fm audit run: no verdict for intent (refused: its Read or Grep was denied again, so it has no verdict, finding or audit), adversary (refused: its Read or Grep was denied again, so it has no verdict, finding or audit)
- 2026-11-28T12:53:27Z lane pilot: fm audit run: no verdict for intent (refused: its Read or Grep was denied again, so it has no verdict, finding or audit), adversary (refused: its Read or Grep was denied again, so it has no verdict, finding or audit)
- 2026-11-28T13:47:22Z merged foreman/T-7363 in merge train
- 2026-11-28T13:47:28Z lane removed: ~/.claude/foreman.lanes/T-7363
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7366 [FIX M, done, 2 steps] Baseline red at 20c331568, misc: local_shadow rollup key case (S/feature vs S/FEATURE) breaks Record and site ProvingData, watchdog Ticks N…
- T-7365 [FIX M, planned, 2 steps] Baseline red at 20c331568, lanes: DerivedChangelog accepts a refused report and a None subject, Lanes worktree binding, RecoverAfterStop…
- T-7362 [FIX M, planned, 2 steps] Baseline red at 20c331568, inventory guards: lanes._headless_spawn skips the claude gate and launcher, lanes._start unplaced, train excu…
- decision 2026-11-27: T-5691: the cap-held lane's retry is already on HEAD: wait_checks re-polls it (readmit), so the land does not exit without retrying. StaleRetryAfter…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_prove.py
## Why not caught
the culprit commits each changed a deliberate rule without updating its tests, and the suite was not run on every commit between them
## Lessons
- A pinned test whose fixture predates the gate's own rule goes red silently: fixtures must create what they test after the task (T-6361); a bare run.py criterion in a test must not queue on the machine's suite slot (SAMPO_NO_SUITE_SLOT)
## Files touched
- plugin/tests/test_lane_brief.py
- plugin/tests/test_close_gates.py
- plugin/tests/test_proof_red_on_unfixed.py
