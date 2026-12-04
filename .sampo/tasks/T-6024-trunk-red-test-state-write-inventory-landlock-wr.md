---
id: T-6024
type: FIX
tier: S
status: done
priority: urgent
scope: [plugin/tests/test_state_write_inventory.py, plugin/tests/state_write_pins.json]
depends_on: []
source: user
created: 2026-11-22T23:16:11Z
updated: 2026-11-22T23:27:45Z
asked: derived
builder_model: haiku
base: 3df79bb25dbd8cb44811ef8d31dd342d76152355
base_tree: ddf4767843a18fed00fb081a0e969187bd5ef4f7
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-22T23:16:38Z
plan0_scope: [plugin/tests/test_state_write_inventory.py, plugin/tests/state_write_pins.json]
builder_returned: 2026-11-22T23:18:58Z
pilot_for: 2026-11-22T23:18:58Z
review_tree: da7c661de5a6
reviewed_tip: 38cba8f644fbd83fd54b58df34f98476278d850f
accepted_tip: 38cba8f644fbd83fd54b58df34f98476278d850f
ptier: trivial
ptier_why: tests only
accepted_at: 1795389546.5
pilot_done_for: 2026-11-22T23:18:58Z
lane_stop: merged 2026-11-22T23:25:32Z
verified: strong
---
# Trunk red: test_state_write_inventory — landlock.writable_for no longer reaches the real home after T-5974; drop it from REVIEWED and its state_write_pins.json entry
## Raw request
> Trunk red: test_state_write_inventory — landlock.writable_for no longer reaches the real home after T-5974; drop it from REVIEWED and its state_write_pins.json entry
## Interpretation
test_state_write_inventory.test_every_real_home_derivation_in_the_library_is_reviewed is red on trunk: 'sampo/landlock.py writable_for: reviewed, but no longer reaches the real home: drop it from REVIEWED'. T-5974 (merged 16:44) made landlock grants derive from the worktree's own layout, so writable_for no longer derives the real home. Reading 1 (chosen): the inventory is stale; drop the entry from REVIEWED and its pin. Reading 2: writable_for should still reach home; ruled out, T-5974's intent was to stop deriving grants from HEAD/home.
## Assumptions (confidence)
## Acceptance criteria
- [x] test_state_write_inventory passes on trunk; landlock.py::writable_for is gone from REVIEWED and state_write_pins.json — verify with `python3 plugin/tests/run.py test_state_write_inventory`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: the test's own message names the fix: remove 'sampo/landlock.py::writable_for' from REVIEWED (test_state_write_inventory.py:63) and from state_write_pins.json (line ~478). fails if: another landlock function now reaches home and needs reviewing (the same test would name it). 2) Re-pin instead of removing. fails if: the test refuses a pin for a function that no longer reaches home. 3) Do less: mark known red. fails if: it blocks the ship gate anyway. Choice 1 (95%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] drop sampo/landlock.py::writable_for from REVIEWED (test_state_write_inventory.py:63) and from plugin/tests/state_write_pins.json; run the class
## Resume here
## Docs impact
none: no docs describe the inventory list
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_state_write_inventory` → ✗ exit 1 · Ran 7 tests in 17.1s (7 jobs, 16 at a time; slowest: StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 10s, StateWriteInventory.test_a_mention_of_the_env_name_that_does_not_read_it_is_not_routing 0s, StateWriteInventory.test_a_synthetic_home_write_is_caught 0s; cpu 15.7 s) / FAILED (1 classes: test_state_write_inventory.StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed) [ran] [tree 1720cc58a551] [world c30dcdb9a4] (2026-11-22T23:17:06Z)
- (step 1) `python3 plugin/tests/run.py test_state_write_inventory` → exit 0 · Ran 7 tests in 17.1s (7 jobs, 16 at a time; slowest: StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 10s, StateWriteInventory.test_a_mention_of_the_env_name_that_does_not_read_it_is_not_routing 0s, StateWriteInventory.test_a_reviewed_function_cannot_gain_a_home_use 0s; cpu 15.8 s) / OK [ran] [tree da7c661de5a6] [world c30dcdb9a4] (2026-11-22T23:17:30Z)
- `python3 plugin/tests/run.py test_state_write_inventory` → exit 0 · Ran 7 tests in 21.6s (7 jobs, 16 at a time; slowest: StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 9s, StateWriteInventory.test_the_walk_finds_a_nested_function_and_a_class_method_by_name 0s, StateWriteInventory.test_a_derivation_routed_through_the_sandbox_env_is_not_reported 0s; cpu 20.0 s) / OK (start tree + this task's tests) [ran] [tree da7c661de5a6] [world c30dcdb9a4] (2026-11-22T23:17:57Z)
- `python3 plugin/tests/run.py test_state_write_inventory` → exit 0 · Ran 0 tests in 2.5s (0 jobs, 16 at a time; slowest: ; cpu 2.1 s); 7 more green in the cache / OK [ran] [tree da7c661de5a6] [world c30dcdb9a4] (2026-11-22T23:17:57Z)
- (step 1) `python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 72 tests in 35.0s (21 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 10s, DocsProof 3s, Site 2s; cpu 34.0 s; waited 12 s of 35 s wall for a slot (35%), 102 s summed over jobs); 59 more green in the cache / OK [ran] [tree da7c661de5a6] [world c30dcdb9a4] (2026-11-22T23:18:40Z)
- (step 1) `python3 plugin/tests/run.py test_run -k EnvClassified` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: EnvClassified 0s; cpu 1.2 s) / OK [ran] [tree da7c661de5a6] [world c30dcdb9a4] (2026-11-22T23:18:43Z)
- (audit intent) `self review (test-data removal named by the failing test)` → inventory test green (7 OK); only the stale writable_for entry removed from REVIEWED and pins [tree da7c661de5a6] (2026-11-22T23:19:05Z)
- (audit adversary) `self review` → removes a reviewed entry for a function that no longer reaches home; the test fails closed if it ever does again [tree da7c661de5a6] (2026-11-22T23:19:05Z)
- (ac 1) `python3 plugin/tests/run.py test_state_write_inventory` → exit 0 · Ran 0 tests in 2.8s (0 jobs, 16 at a time; slowest: ; cpu 2.2 s); 7 more green in the cache / OK [ran] [tree d7a9adf7d19d] [world c30dcdb9a4] (2026-11-22T23:27:23Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 38cba8f64)` → as recorded before the merge, after lane tip 38cba8f64 [tree d7a9adf7d19d] (2026-11-22T23:27:23Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 38cba8f64)` → as recorded before the merge, after lane tip 38cba8f64 [tree d7a9adf7d19d] (2026-11-22T23:27:23Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 38cba8f64)` → as recorded before the merge, after lane tip 38cba8f64 [tree d7a9adf7d19d] (2026-11-22T23:27:23Z)
## Log
- 2026-11-22T23:16:11Z created
- 2026-11-22T23:16:25Z set priority=urgent, scope=['plugin/tests/test_state_write_inventory.py', 'plugin/tests/state_write_pins.json']
- 2026-11-22T23:16:26Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6024.builder.md
- 2026-11-22T23:16:38Z focused
- 2026-11-22T23:16:38Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-22T23:18:58Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-22T23:19:33Z lane pilot: fm audit run: no verdict for self (no '## <lens>: ok | changes needed' section in its reply (ended: ...e one confirmed finding is a comment-placement issue, not a behavioural one. ## self: changes needed))
- 2026-11-22T23:25:32Z merged worktree-agent-a96028b8495112876 in merge train
- 2026-11-22T23:27:27Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T23:27:32Z done
- 2026-11-22T23:27:32Z land: close commit pending
- 2026-11-22T23:27:44Z committed d730c46f2 (1 file)
- 2026-11-22T23:27:45Z land: close committed
- 2026-11-22T23:27:45Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a96028b8495112876
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5974 [SECURITY M, done, 1 steps] Landlock grants derive from the worktree's own lane id, never from HEAD or any other path the worker can write — lesson: Take every lo…
- T-5978 [FIX S, done, 1 steps] Trunk red: test_state_write_inventory names five unreviewed real-home reads (pilotsig _claude_folder, smith _aider_claude and _cli_config_c…
- T-5036 [FEATURE M, done, 2 steps] Inventory test: every state write outside the test sandbox is found (slice of T-4333) — lesson: A sandbox covers only the env names it …
- decision 2026-11-19: T-5365: a train's confirm after a lane is left out reruns only the red names (and flaky ones) and the other gates whole, no longer every test the le…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
## Close fields
CHANGELOG: The state-write inventory test is green again: landlock.writable_for is dropped from its reviewed list and pins, since T-5974 stopped it reaching the real home (T-6024).
TITLE: Trunk green: drop landlock.writable_for from the state-write inventory (T-6024)
LESSON: A reviewed entry must be dropped in the same change that stops the function reaching the real home, or the inventory goes red on trunk.
NUMBERS: none: a test-data removal, no runtime metric changed
DOCS: none: no docs describe the inventory list
LENSES: cost: none at runtime, one test class ~10 s; error: fails closed, the same test names a function that regains a home read; races: none; test: `test_every_real_home_derivation_in_the_library_is_reviewed` fails on the start tree with the stale entry; input: no untrusted text, repo-relative keys only.
## Regression test
none as prove red→green: the change is test data (the stale REVIEWED entry); red on trunk and green in the lane are recorded as step-1 evidence; the guard is the inventory test itself, which names any function that regains or loses a home read.
## Measurements
none: a test-data removal, no runtime metric changed
## Lessons
- A reviewed entry must be dropped in the same change that stops the function reaching the real home, or the inventory goes red on trunk.
## Plan gaps
- failed first: step 1 drop sampo/landlock.py::writable_for from REVIEWED (test_state_write_inventory.py:63) and from plug…
## Files touched
- plugin/tests/test_state_write_inventory.py
- plugin/tests/state_write_pins.json
