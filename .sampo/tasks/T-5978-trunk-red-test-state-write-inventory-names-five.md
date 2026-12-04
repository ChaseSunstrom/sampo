---
id: T-5978
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T20:48:03Z
updated: 2026-11-22T22:31:20Z
asked: derived
builder_model: haiku
base: 58b7404c42941215cfbd654860e6d1e539d4c5a8
base_tree: 7955bfdb578fd12ec06392fbabfbf888d69ad664
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-22T20:48:20Z
plan0_scope: []
builder_returned: 2026-11-22T20:51:05Z
pilot_for: 2026-11-22T20:51:05Z
reviewed_tip: 684ccb4add1d3f8ea207751396da87bf1806c7b2
ptier: trivial
ptier_why: tests only
accepted_at: 1795380700.6
lane_stop: merged 2026-11-22T20:55:31Z
verified: strong
---
# Trunk red: test_state_write_inventory names five unreviewed real-home reads (pilotsig _claude_folder, smith _aider_claude and _cli_config_claude, tidy _machine_units and _run_cache_rows)
## Raw request
> Trunk red: test_state_write_inventory names five unreviewed real-home reads (pilotsig _claude_folder, smith _aider_claude and _cli_config_claude, tidy _machine_units and _run_cache_rows)
## Interpretation
Found while checking T-5974: on trunk, python3 plugin/tests/run.py test_state_write_inventory fails (run.py calls it 'known red again'), so every full suite, verify and ship carries a red. Five functions added since the inventory was last reviewed call expanduser on the real home. Reading 1 (chosen): read each function, route each one that must follow a sandboxed home through FOREMAN_HOME/XDG_STATE_HOME, and add each that is a deliberate read of the user's real config (Claude's folder, aider's, the CLI config, systemd user units, the run cache) to REVIEWED with its reason and pins. Reading 2: mark the test known-red; ruled out, a known red hides the next real derivation.
## Assumptions (confidence)
## Acceptance criteria
- [x] test_state_write_inventory passes on the lane with each of the five functions either routed or in REVIEWED with a one-line reason — verify with `python3 plugin/tests/run.py test_state_write_inventory`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: REVIEWED entries plus state_write_pins.json for deliberate reads, sandbox-env routing for the rest. fails if: a read that a sandboxed test should not see stays on the real home (the routing case). 2) Route all five through FOREMAN_HOME. fails if: a feature that must read the user's real Claude config breaks. 3) Do less: REVIEWED all five unread. fails if: a real leak gets a pass. Choice 1 (90%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] read the five functions, route or review each, pin it
## Resume here
## Docs impact
none: the inventory's own docstring already describes REVIEWED and PINS
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_state_write_inventory` → ✗ exit 1 · Ran 7 tests in 14.9s (7 jobs, 16 at a time; slowest: StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 9s, StateWriteInventory.test_a_synthetic_home_write_is_caught 0s, StateWriteInventory.test_a_reviewed_function_cannot_gain_a_home_use 0s; cpu 14.1 s) / FAILED (1 classes: test_state_write_inventory.StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed) [ran] [tree 7955bfdb578f] [world c30dcdb9a4] (2026-11-22T20:48:42Z)
- (ac 1) `python3 plugin/tests/run.py test_state_write_inventory` → exit 0 · Ran 7 tests in 14.8s (7 jobs, 16 at a time; slowest: StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 10s, StateWriteInventory.test_a_reviewed_function_cannot_gain_a_home_use 0s, StateWriteInventory.test_the_walk_finds_a_nested_function_and_a_class_method_by_name 0s; cpu 13.9 s) / OK [ran] [tree 00d3102ceb91] [world c30dcdb9a4] (2026-11-22T20:49:52Z)
- (step 1) `python3 plugin/tests/run.py test_state_write_inventory` → exit 0 · Ran 7 tests in 14.8s (7 jobs, 16 at a time; slowest: StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 10s, StateWriteInventory.test_a_reviewed_function_cannot_gain_a_home_use 0s, StateWriteInventory.test_the_walk_finds_a_nested_function_and_a_class_method_by_name 0s; cpu 13.9 s) / OK [ran] [tree 00d3102ceb91] [world c30dcdb9a4] (2026-11-22T20:49:52Z)
- (step 1) `python3 plugin/tests/run.py test_state_write_inventory` → exit 0 · Ran 0 tests in 1.3s (0 jobs, 16 at a time; slowest: ; cpu 1.1 s); 7 more green in the cache / OK [ran] [tree 00d3102ceb91] [world c30dcdb9a4] (2026-11-22T20:49:58Z)
- `python3 plugin/tests/run.py test_state_write_inventory` → ✗ exit 1 · Ran 7 tests in 15.7s (7 jobs, 16 at a time; slowest: StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 9s, StateWriteInventory.test_a_mention_of_the_env_name_that_does_not_read_it_is_not_routing 0s, StateWriteInventory.test_a_derivation_routed_through_the_sandbox_env_is_not_reported 0s; cpu 14.1 s; waited 8 s of 16 s wall for a slot (48%), 43 s summed over jobs) / FAILED (1 classes: test_state_write_inventory.StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed) (start tree + this task's tests) [ran] [tree 00d3102ceb91] [world c30dcdb9a4] (2026-11-22T20:50:18Z)
- `python3 plugin/tests/run.py test_state_write_inventory` → exit 0 · Ran 0 tests in 2.0s (0 jobs, 16 at a time; slowest: ; cpu 1.7 s); 7 more green in the cache / OK [ran] [tree 00d3102ceb91] [world c30dcdb9a4] (2026-11-22T20:50:18Z)
- (audit intent) `read the diff (13 lines of REVIEWED reasons plus pins) against the five failing derivations` → clean: all five reviewed as reads with reasons naming env names and task ids only; test green, prove red→green [tree 00d3102ceb91] (2026-11-22T20:51:39Z)
- (audit edge) `checked the builder's weakest link: tidy._machine_units rows feed footprint() only` → held: footprint() is read-only by contract (T-5951); no removal path takes these rows [tree 00d3102ceb91] (2026-11-22T20:51:39Z)
- (audit adversary) `checked that no reviewed function writes or deletes: pilotsig._claude_folder, smith._aider_claude/_cli_config_claude, tidy._machine_units/_run_cache_rows` → held: reads and sizing only; no real path, user or host written into the test [tree 00d3102ceb91] (2026-11-22T20:51:39Z)
- (ac 1) `python3 plugin/tests/run.py test_state_write_inventory` → ✗ exit 1 · Ran 7 tests in 7.6s (7 jobs, 16 at a time; slowest: StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 6s, StateWriteInventory.test_a_mention_of_the_env_name_that_does_not_read_it_is_not_routing 0s, StateWriteInventory.test_a_reviewed_entry_is_kept_honest 0s; cpu 7.4 s) / FAILED (1 classes: test_state_write_inventory.StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed) [ran] [tree a25281a829c6] [world c30dcdb9a4] (2026-11-22T20:56:44Z)
- (ac 1) `python3 plugin/tests/run.py test_state_write_inventory` → exit 0 · Ran 0 tests in 2.8s (0 jobs, 16 at a time; slowest: ; cpu 2.1 s); 7 more green in the cache / OK [ran] [tree 0018d016ea45] [world c30dcdb9a4] (2026-11-22T22:06:20Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 684ccb4ad)` → as recorded before the merge, after lane tip 684ccb4ad [tree 0018d016ea45] (2026-11-22T22:06:20Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 684ccb4ad)` → as recorded before the merge, after lane tip 684ccb4ad [tree 0018d016ea45] (2026-11-22T22:06:20Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 684ccb4ad)` → as recorded before the merge, after lane tip 684ccb4ad [tree 0018d016ea45] (2026-11-22T22:06:20Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 684ccb4ad)` → as recorded before the merge, after lane tip 684ccb4ad [tree 0018d016ea45] (2026-11-22T22:06:20Z)
## Log
- 2026-11-22T20:48:03Z created
- 2026-11-22T20:48:09Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5978.builder.md
- 2026-11-22T20:48:20Z focused
- 2026-11-22T20:48:20Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-22T20:51:06Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-22T20:55:31Z merged worktree-agent-ac4a12d05645df7fd in merge train
- 2026-11-22T20:56:44Z land: close refused: T-5978 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_state_write_inventory → ✗ exit 1 · Ran 7 tests in 7.6s (7 jobs, 16 at a time; slowest: StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 6s, StateWriteInventory.test_a_mention_of_the_env_name_that_does_not_read_it_is_not_routing 0s, StateWriteInventory.test_a_reviewed_entry_is_kept_honest… @ 3516fc306cd4 684ccb4ad 97dd67cf1279
- 2026-11-22T22:06:24Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T22:06:30Z done
- 2026-11-22T22:06:30Z land: close commit pending
- 2026-11-22T22:31:18Z committed 257fa901c (1 file)
- 2026-11-22T22:31:20Z land: close committed
- 2026-11-22T22:31:20Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ac4a12d05645df7fd
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2742 [FEATURE L, done, 9 steps] Rename Foreman to Sampo (SAMPO.md): sampo CLI, Smith, Rune, Moons, Louhi, Underworld and Ward, with every old name kept as an alias; a …
- T-5036 [FEATURE M, done, 2 steps] Inventory test: every state write outside the test sandbox is found (slice of T-4333) — lesson: A sandbox covers only the env names it …
- T-5553 [FIX M, active, 4 steps] Trunk red in four more places: test_core.LazyPatterns (hooks.py:7514 _REVIEW_BRIEF compiled at import, from T-5516), test_map_room (MASTE…
- decision 2026-11-19: T-5365: a train's confirm after a lane is left out reruns only the red names (and flaky ones) and the other gates whole, no longer every test the le…
## Close fields
CHANGELOG: The state-write inventory reviews the five real-home reads added since its last review, so the trunk red clears (T-5978).
TITLE: Review five real-home reads into the state-write inventory (T-5978)
LESSON: A new expanduser in the library needs its own REVIEWED reason and PINS count in the same change, or the inventory goes red on trunk.
NUMBERS: none: a test list change, no runtime metric moves
DOCS: none: the inventory's own docstring already describes REVIEWED and PINS
LENSES: cost: one 15 s test run per call × 1 call × ~100 agents; error: a missing or stale pin fails the test closed; races: none, the test reads the tree at run time; test: test_every_real_home_derivation_in_the_library_is_reviewed fails without the change; input: no untrusted text; the walk reads the repo's own source.
## Measurements
none: a test list change, no runtime metric moves
## Lessons
- A new expanduser in the library needs its own REVIEWED reason and PINS count in the same change, or the inventory goes red on trunk.
## Files touched
- plugin/tests/test_state_write_inventory.py
- plugin/tests/state_write_pins.json
