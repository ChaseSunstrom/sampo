---
id: T-6241
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T07:43:38Z
updated: 2026-11-25T09:01:56Z
asked: derived
group: trunk red baseline
builder_model: haiku
base: dd5c82727e5ba66ab538e79fd8bd2b335ba727dc
base_tree: c7ba86c0b4b35b4a74db5075d59563454b3757d6
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-25T08:04:51Z
plan0_scope: []
builder_returned: 2026-11-25T08:20:36Z
pilot_for: 2026-11-25T08:20:36Z
review_tree: 378cd28d6496
pilot_ok: [adversary:d066275923e4a2765d2f41aae050fd1b4dddcc54]
changes_asked: lane-pilot
changes_asked_at: 2026-11-25T08:21:42Z
changes_asked_tree: 378cd28d6496
pilot_outcome: exception
pilot_done_for: 2026-11-25T08:20:36Z
pilot_done_tip: d066275923e4a2765d2f41aae050fd1b4dddcc54
lane_stop: merged 2026-11-25T08:30:54Z
ptier: small
ptier_why: claimed S
verified: strong
---
# Trunk red: 3 more classes since the 07:00 baseline (test_exam.LeanKindGateHookDelay planted growth not refused; test_readme_figures.Rendered works-check exit != 0; test_state_write_inventory.StateWriteInventory unreviewed real-home derivation) — find which landing turned each red (T-6226, T-6227) and fix at the cause
## Raw request
> Trunk red: 3 more classes since the 07:00 baseline (test_exam.LeanKindGateHookDelay planted growth not refused; test_readme_figures.Rendered works-check exit != 0; test_state_write_inventory.StateWriteInventory unreviewed real-home derivation) — find which landing turned each red (T-6226, T-6227) and fix at the cause
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the three classes pass on foreman/build — verify with `python3 plugin/tests/run.py test_exam::LeanKindGateHookDelay test_readme_figures::Rendered test_state_write_inventory::StateWriteInventory`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] git log -L / bisect over the merges since 8829f80d4's parent for each class; fix the culprit, not the pin
## Resume here
<!-- auto -->
- 2026-11-25T08:17:25Z steps 1/1 done
- git: worktree-agent-adf28b3726153dced; 0 uncommitted
- touched since last checkpoint: plugin/tests/test_lanepilot_fix.py
## Docs impact
none: no doc names this helper
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_exam::LeanKindGateHookDelay test_readme_figures::Rendered test_state_write_inventory::StateWriteInventory` → ✗ exit 1 · Ran 9 tests in 88.2s (9 jobs, 16 at a time; slowest: Rendered 72s, LeanKindGateHookDelay 42s, StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 8s; cpu 138.9 s) / FAILED (1 classes: test_state_write_inventory.StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed) [ran] [tree 6f8be0cfaae0] [world c30dcdb9a4] (2026-11-25T08:06:26Z)
- (step 1) `python3 plugin/tests/run.py test_exam::LeanKindGateHookDelay test_readme_figures::Rendered test_state_write_inventory::StateWriteInventory` → exit 0 · Ran 9 tests in 122.6s (9 jobs, 16 at a time; slowest: Rendered 92s, LeanKindGateHookDelay 53s, StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 10s; cpu 155.0 s; waited 11 s of 123 s wall for a slot (9%), 59 s summed over jobs; left free slots to others: a priority run 2 s of 123 s wall) / OK [ran] [tree 5e8042ad99b4] [world c30dcdb9a4] (2026-11-25T08:09:25Z)
- (step 1) `python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 109 tests in 35.4s (29 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 10s, DocsProof 4s, DocsImpactResolve 4s; cpu 41.2 s; waited 7 s of 35 s wall for a slot (20%), 65 s summed over jobs); 38 more green in the cache / OK [ran] [tree 5e8042ad99b4] [world c30dcdb9a4] (2026-11-25T08:10:40Z)
- (step 1) `python3 plugin/tests/run.py test_run -k EnvClassified` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: EnvClassified 0s; cpu 1.2 s) / OK [ran] [tree 5e8042ad99b4] [world c30dcdb9a4] (2026-11-25T08:10:43Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot test_lanepilot_fix` → exit 0 · Ran 395 tests in 258.5s (318 jobs, 16 at a time; slowest: FixInClaudeFolder 7s, LastLineReaders.test_every_last_line_reader_is_named_with_its_proof 6s, LoopExits 6s; cpu 324.1 s; waited 237 s of 259 s wall for a slot (92%), 3423 s summed over jobs; left free slots to others: a priority run 95 s, fair share 1 s of 259 s wall); joined 1 (1 tests green in a run beside this one) / OK [ran] [tree 5e8042ad99b4] [world c30dcdb9a4] (2026-11-25T08:15:04Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot test_lanepilot_fix` → exit 0 · Ran 0 tests in 15.2s (0 jobs, 16 at a time; slowest: ; cpu 12.4 s); 396 more green in the cache / OK [ran] [tree 5e8042ad99b4] [world c30dcdb9a4] (2026-11-25T08:15:27Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot_fix -k FixInClaudeFolder` → exit 0 · Ran 11 tests in 5.3s (11 jobs, 16 at a time; slowest: FixInClaudeFolder.test_a_fix_round_starts_its_session_with_claude_bench_off 3s, FixInClaudeFolder.test_the_deny_list_keeps_the_sensitive_paths_and_no_rule_covers_the_lane 1s, FixInClaudeFolder.test_the_claude_folder_is_denied_except_the_way_to_the_lane 1s; cpu 7.1 s) / OK [ran] [tree 378cd28d6496] [world c30dcdb9a4] (2026-11-25T08:16:07Z)
- `python3 plugin/tests/run.py test_state_write_inventory::StateWriteInventory` → ✗ exit 1 · Ran 7 tests in 38.6s (7 jobs, 16 at a time; slowest: StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 10s, StateWriteInventory.test_the_walk_finds_a_nested_function_and_a_class_method_by_name 0s, StateWriteInventory.test_a_derivation_routed_through_the_sandbox_env_is_not_reported 0s; cpu 25.1 s) / FAILED (1 classes: test_state_write_inventory.StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed) (start tree + this task's tests) [ran] [tree 378cd28d6496] [world c30dcdb9a4] (2026-11-25T08:17:24Z)
- `python3 plugin/tests/run.py test_state_write_inventory::StateWriteInventory` → exit 0 · Ran 0 tests in 12.7s (0 jobs, 16 at a time; slowest: ; cpu 10.7 s); 7 more green in the cache / OK [ran] [tree 378cd28d6496] [world c30dcdb9a4] (2026-11-25T08:17:24Z)
- (step 1) `python3 plugin/tests/run.py test_exam::LeanKindGateHookDelay test_readme_figures::Rendered test_state_write_inventory::StateWriteInventory` → exit 0 · Ran 2 tests in 115.6s (2 jobs, 16 at a time; slowest: Rendered 97s, LeanKindGateHookDelay 60s; cpu 146.9 s; waited 5 s of 116 s wall for a slot (5%), 5 s summed over jobs); 7 more green in the cache / OK [ran] [tree 378cd28d6496] [world c30dcdb9a4] (2026-11-25T08:19:52Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 378cd28d6496] (2026-11-25T08:22:17Z)
- (ac 1) `python3 plugin/tests/run.py test_exam::LeanKindGateHookDelay test_readme_figures::Rendered test_state_write_inventory::StateWriteInventory` → exit 0 · Ran 9 tests in 121.6s (9 jobs, 16 at a time; slowest: LeanKindGateHookDelay 100s, Rendered 90s, StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 11s; cpu 196.5 s) / OK [ran] [tree 94bce24f0b1a] [world c30dcdb9a4] (2026-11-25T09:01:30Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d06627592)` → as recorded before the merge, after lane tip d06627592 [tree 94bce24f0b1a] (2026-11-25T09:01:30Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d06627592)` → as recorded before the merge, after lane tip d06627592 [tree 94bce24f0b1a] (2026-11-25T09:01:30Z)
## Log
- 2026-11-23T07:43:38Z created
- 2026-11-25T08:04:40Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6241.builder.md
- 2026-11-25T08:04:51Z focused
- 2026-11-25T08:04:51Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-25T08:20:36Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-25T08:23:22Z lane pilot: changes needed: intent after 1 fix round (the fix session made no commit (it changed nothing): No edits made in this fix round, so nothing is committed on this round and the three classes are not fixed.- Branch: not checked (no shell). The lane is the worktree at `~/.claude/foreman/.claude
- 2026-11-25T08:30:54Z merged worktree-agent-adf28b3726153dced in merge train
- 2026-11-25T09:01:39Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-25T09:01:44Z done
- 2026-11-25T09:01:44Z land: close commit pending
- 2026-11-25T09:01:54Z committed 78f2f5e64 (1 file)
- 2026-11-25T09:01:55Z land: close committed
- 2026-11-25T09:01:56Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-adf28b3726153dced
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5553 [FIX M, done, 4 steps] Trunk red in four more places: test_core.LazyPatterns (hooks.py:7514 _REVIEW_BRIEF compiled at import, from T-5516), test_map_room (MASTER.…
- T-5506 [FIX M, done, 3 steps] Trunk is red in five places, which makes every lane's run noisy and starts bisects:… — lesson: A red trunk class that every builder notices…
- T-6129 [FIX M, done, 2 steps] Baseline red: `python3 plugin/tests/run.py -j 6` fails… — lesson: A test that depends on a row's position or on a default switch breaks whe…
- decision 2026-11-22: Brief urgent tasks with T-5774's lane code while trunk's sampo lane brief crashes on _defs
- similar past tasks were M: consider --tier M
- similar finished tasks took 2–4 steps
## Close fields
CHANGELOG: Trunk's state-write inventory is green again: the lane pilot's Claude-folder wall reads the config folder through claude.config_dir() instead of re-deriving the real home (T-6241).
TITLE: Lane pilot's Claude-folder wall reads the config dir through claude.config_dir() (T-6241)
LESSON: A function that copies a reviewed reader's home lookup beside it turns the real-home inventory red; call the one reviewed reader instead of re-deriving its expression.
NUMBERS: none: a re-route of one lookup; StateWriteInventory went from red to green, no timing measured
DOCS: none: no doc names this helper
WHY-NOT-CAUGHT: none in the lane: the state-write inventory runs only in the full gate after the merge (T-0806), so the lane's affected check never reached the re-derived home lookup.
LENSES: cost: one ~2 min test run x 1 call x ~100 agents; error: `config_dir()` always returns a path, so no new error path; races: none; test: StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed (fails at the start tree, exit 1); input: the `CLAUDE_CONFIG_DIR` env value and the lane path, both already read before this change.
## Measurements
none: a re-route of one lookup; StateWriteInventory went from red to green, no timing measured
## Why not caught
none in the lane: the state-write inventory runs only in the full gate after the merge (T-0806), so the lane's affected check never reached the re-derived home lookup.
## Lessons
- A function that copies a reviewed reader's home lookup beside it turns the real-home inventory red; call the one reviewed reader instead of re-deriving its expression.
## Files touched
- plugin/lib/sampo/lanepilot.py
- plugin/tests/test_lanepilot_fix.py
