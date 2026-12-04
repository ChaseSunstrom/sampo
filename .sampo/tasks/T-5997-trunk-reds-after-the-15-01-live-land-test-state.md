---
id: T-5997
type: FIX
tier: S
status: done
priority: urgent
scope: [plugin/lib/sampo/ideas.py, plugin/lib/sampo/smith.py, plugin/tests/test_state_write_inventory.py, plugin/tests/test_smith_budget.py, plugin/tests/test_code_loop_break.py]
depends_on: []
source: discovered
created: 2026-11-22T21:38:12Z
updated: 2026-11-22T22:30:07Z
asked: derived
builder_model: sonnet
base: 8e97da2094075c453a31ffc2d34ea18ae27a6410
base_tree: 0a0883804e0b24993501fa309ee9b575885bbec7
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-22T21:38:26Z
plan0_scope: [plugin/lib/sampo/ideas.py, plugin/lib/sampo/smith.py, plugin/tests/test_state_write_inventory.py, plugin/tests/test_smith_budget.py, plugin/tests/test_code_loop_break.py]
builder_returned: 2026-11-22T21:44:39Z
pilot_for: 2026-11-22T21:44:39Z
review_tree: 7389b5a1c7b4
pilot_tip: baafd1eab187cfcd9b4f54ebb10f46d23bc0cede
pilot_done_for: 2026-11-22T21:44:39Z
reviewed_tip: baafd1eab187cfcd9b4f54ebb10f46d23bc0cede
ptier: trivial
ptier_why: tests only
accepted_at: 1795384055.5
lane_stop: merged 2026-11-22T21:52:22Z
verified: strong
---
# Trunk reds after the 15:01 live land: test_state_write_inventory (ideas.safe_root expanduser) and smith forcing (test_smith_budget Untouched/Carry, test_code_loop_break.Frontier)
## Raw request
> Trunk reds after the 15:01 live land: test_state_write_inventory (ideas.safe_root expanduser) and smith forcing (test_smith_budget Untouched/Carry, test_code_loop_break.Frontier)
## Interpretation
Both red on foreman/build now (run 2026-11-22 ~16:40). (a) T-5706 round 6 (2a966ad7d) landed unreviewed in the live land and added ideas.py:156 safe_root with expanduser reaching the real home; T-5706's tip is still red there. (b) a cloud run that explores without progress is forced to run tests ('looked N times without progress: forcing the test run') though Untouched/Carry/Frontier say a cloud run explores freely; find the landed commit that changed the forcing rule (git log -S on smith.py) and restore the cloud exemption or update the tests if the change was meant. Reading 2: excuse them as known red; ruled out.
## Assumptions (confidence)
## Acceptance criteria
- [x] all three modules pass on the lane tip — verify with `python3 plugin/tests/run.py test_state_write_inventory test_smith_budget test_code_loop_break`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: route safe_root through FOREMAN_HOME (or review it into REVIEWED with a reason if the real home is required); for smith, find the culprit commit and fix the rule. fails if: the forcing change was deliberate (then update the three tests and say why). 2) Revert the culprits. fails if: they carry wanted fixes. 3) Do less: inventory only. fails if: smith stays red. Choice 1.
## Risks and rollback
## Execution prompt
## Steps
1. [x] inventory: route or review ideas.safe_root
2. [x] smith: git log -S to find the forcing change, fix rule or tests
## Resume here
## Docs impact
none: test files only
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_state_write_inventory test_smith_budget test_code_loop_break 2>&1 | tail -40` → exit 0 · Ran 45 tests in 22.3s (45 jobs, 16 at a time; slowest: Progress.test_progress_the_t4151_shape_is_forced_to_run_the_test_then_to_edit_the_source 8s, Carry.test_carry_the_second_run_out_stops_as_before_and_says_what_is_left 8s, Looking.test_looking_a_run_of_the_test_after_an_edit_resets_the_count 8s; cpu 139.0 s; waited 12 s of 22 s wall for a slot (52%), 12 s summed over jobs); 7 more green in the cache / OK [ran] [tree 7389b5a1c7b4] [world c30dcdb9a4] (2026-11-22T21:40:45Z)
- (step 1) `python3 plugin/tests/run.py test_state_write_inventory test_smith_budget test_code_loop_break 2>&1 | tail -40` → exit 0 · Ran 45 tests in 22.3s (45 jobs, 16 at a time; slowest: Progress.test_progress_the_t4151_shape_is_forced_to_run_the_test_then_to_edit_the_source 8s, Carry.test_carry_the_second_run_out_stops_as_before_and_says_what_is_left 8s, Looking.test_looking_a_run_of_the_test_after_an_edit_resets_the_count 8s; cpu 139.0 s; waited 12 s of 22 s wall for a slot (52%), 12 s summed over jobs); 7 more green in the cache / OK [ran] [tree 7389b5a1c7b4] [world c30dcdb9a4] (2026-11-22T21:40:45Z)
- `python3 plugin/tests/run.py test_state_write_inventory test_smith_budget test_code_loop_break` → ✗ exit 1 · Ran 52 tests in 61.8s (46 jobs, 16 at a time; slowest: StateWriteInventory 8s, Progress.test_progress_the_t4151_shape_is_forced_to_run_the_test_then_to_edit_the_source 6s, Looking.test_looking_a_run_of_the_test_after_an_edit_resets_the_count 6s; cpu 152.6 s; waited 38 s of 62 s wall for a slot (61%), 383 s summed over jobs; left free slots to others: a priority run 2 s of 62 s wall) / FAILED (1 classes: test_state_write_inventory.StateWriteInventory) (start tree + this task's tests) [ran] [tree 7389b5a1c7b4] [world c30dcdb9a4] (2026-11-22T21:43:51Z)
- `python3 plugin/tests/run.py test_state_write_inventory test_smith_budget test_code_loop_break` → exit 0 · Ran 45 tests in 116.7s (45 jobs, 16 at a time; slowest: Progress.test_progress_the_t4151_shape_is_forced_to_run_the_test_then_to_edit_the_source 8s, Looking.test_looking_a_run_that_changes_a_file_does_not_count 7s, ForcedEdit.test_forced_edit_a_routine_the_do_tool_runs_counts_as_a_look_against_the_budget 7s; cpu 146.7 s; waited 97 s of 117 s wall for a slot (83%), 744 s summed over jobs; left free slots to others: a priority run 1 s of 117 s wall); 7 more green in the cache / OK [ran] [tree 7389b5a1c7b4] [world c30dcdb9a4] (2026-11-22T21:43:51Z)
- (audit intent) `fm-reviewer (haiku) read the diff and swept plugin/tests for loopback-spelled cloud fixtures` → met: cloud fixtures use a .invalid host through the fake as proxy; safe_root reviewed on purpose; no other fixture affected [tree 7389b5a1c7b4] (2026-11-22T21:47:33Z)
- (audit adversary) `fm-reviewer verified the proxy path and the .invalid host check` → ok: test-only; one LOW (safe_root ignores XDG_CACHE_HOME) captured for after T-5706 [tree 7389b5a1c7b4] (2026-11-22T21:47:33Z)
- (audit self) `fm-reviewer checked docstrings and scope` → ok [tree 7389b5a1c7b4] (2026-11-22T21:47:34Z)
- (ac 1) `python3 plugin/tests/run.py test_state_write_inventory test_smith_budget test_code_loop_break` → exit 0 · Ran 52 tests in 49.9s (52 jobs, 16 at a time; slowest: StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 10s, Progress.test_progress_a_failed_forced_turn_gives_half_the_budget_back_so_a_diagnosis_is_not_cut 9s, Progress.test_progress_the_t4151_shape_is_forced_to_run_the_test_then_to_edit_the_source 9s; cpu 164.4 s; waited 22 s of 50 s wall for a slot (45%), 142 s summed over jobs; left free slots to others: fair share 7 s of 50 s wall) / OK [ran] [tree 0018d016ea45] [world c30dcdb9a4] (2026-11-22T21:55:08Z)
- (step 2) `python3 plugin/tests/run.py test_state_write_inventory test_smith_budget test_code_loop_break` → exit 0 · Ran 52 tests in 49.9s (52 jobs, 16 at a time; slowest: StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 10s, Progress.test_progress_a_failed_forced_turn_gives_half_the_budget_back_so_a_diagnosis_is_not_cut 9s, Progress.test_progress_the_t4151_shape_is_forced_to_run_the_test_then_to_edit_the_source 9s; cpu 164.4 s; waited 22 s of 50 s wall for a slot (45%), 142 s summed over jobs; left free slots to others: fair share 7 s of 50 s wall) / OK [ran] [tree 0018d016ea45] [world c30dcdb9a4] (2026-11-22T21:55:08Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip baafd1eab)` → as recorded before the merge, after lane tip baafd1eab [tree 0018d016ea45] (2026-11-22T21:55:08Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip baafd1eab)` → as recorded before the merge, after lane tip baafd1eab [tree 0018d016ea45] (2026-11-22T21:55:08Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip baafd1eab)` → as recorded before the merge, after lane tip baafd1eab [tree 0018d016ea45] (2026-11-22T21:55:08Z)
## Log
- 2026-11-22T21:38:12Z created
- 2026-11-22T21:38:16Z set priority=urgent
- 2026-11-22T21:38:16Z set scope=['plugin/lib/sampo/ideas.py', 'plugin/lib/sampo/smith.py', 'plugin/tests/test_state_write_inventory.py', 'plugin/tests/test_smith_budget.py', 'plugin/tests/test_code_loop_break.py']
- 2026-11-22T21:38:18Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5997.builder.md
- 2026-11-22T21:38:26Z focused
- 2026-11-22T21:38:26Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-22T21:44:39Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-22T21:45:15Z lane pilot: pilot could not run: no JSON answer
- 2026-11-22T21:52:22Z merged worktree-agent-aa0ed9aca4ac741b8 in merge train
- 2026-11-22T21:54:06Z scope: widened by the lane diff reviewed and merged at tip baafd1eab (land)
- 2026-11-22T21:55:12Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T21:55:20Z done
- 2026-11-22T21:55:20Z land: close commit pending
- 2026-11-22T22:30:06Z committed 66a92a6a1 (1 file)
- 2026-11-22T22:30:07Z land: close committed
- 2026-11-22T22:30:07Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aa0ed9aca4ac741b8
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4206 [FIX M, done, 3 steps] FIX: sampo code's explore budget is dodged through run: on T-4151 (27B, M) the model… — lesson: A budget that switches off at the first pro…
- T-5978 [FIX S, active, 1 steps] Trunk red: test_state_write_inventory names five unreviewed real-home reads (pilotsig _claude_folder, smith _aider_claude and _cli_config…
- T-5968 [SECURITY M, planned, 1 steps] Live trains merge a lane before any review: once the pilot reviews headlessly, a lane trains only after its review is recorded
- decision 2026-11-22: T-5547 state guard: fail closed on any real state assignment unless every reached command is a bare-name text program (echo, printf, true, false, te…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_ideas.py
## Close fields
CHANGELOG: The cloud-profile tests now reach a remote host name through an HTTP proxy, since 0.0.0.0 is a loopback spelling, and ideas.safe_root is reviewed into the real-home list (T-5997).
TITLE: Trunk reds: safe_root reviewed, cloud-profile tests use a non-loopback host (T-5997)
LESSON: When a change widens what a predicate accepts (0.0.0.0 as loopback), grep the tests that built their fixture on the old edge case.
NUMBERS: none: test-only fix, three modules red to green
DOCS: none: test files only
WHY-NOT-CAUGHT: T-5884's live land ran no accept check, so these tests were never run against its loopback spellings
LENSES: cost: test-only, no per-call cost; error: fails closed (a proxy miss fails the cloud tests, not the product); races: none, the fake server's port is read from the profile it just wrote; test: test_smith_budget.Untouched.test_untouched_a_cloud_run_explores_freely_after_an_edit fails without the change; input: no untrusted text, the .invalid host never resolves and no stub pid reaches os.kill
## Measurements
none: test-only fix, three modules red to green
## Why not caught
T-5884's live land ran no accept check, so these tests were never run against its loopback spellings
## Lessons
- When a change widens what a predicate accepts (0.0.0.0 as loopback), grep the tests that built their fixture on the old edge case.
## Files touched
- plugin/tests/state_write_pins.json
- plugin/tests/test_state_write_inventory.py
- plugin/tests/test_smith_budget.py
- plugin/tests/test_code_loop_break.py
