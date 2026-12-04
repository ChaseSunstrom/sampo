---
id: T-9956
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/tests/test_lanepilot.py]
depends_on: []
source: discovered
created: 2026-12-02T08:31:45Z
updated: 2026-12-02T13:37:16Z
asked: derived
builder_model: local
builder_local: jarvis
base: 68afbf197d0ce51104027daf35bc0223a152ee3b
base_tree: 1c11b8a14e0f25ff70229cbe8d4cc219a9515de3
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-12-02T08:47:34Z
plan0_scope: [plugin/tests/test_lanepilot.py]
builder_returned: 2026-12-02T10:55:33Z
returned_tip: e004bb19b5406892c7bf6df0edd436560d5776d5
verify_gaps: []
pilot_for: 2026-12-02T10:55:33Z
review_tree: b299a8b86177
reviewed_tip: e004bb19b5406892c7bf6df0edd436560d5776d5
ptier: trivial
ptier_why: tests only
accepted_tip: e004bb19b5406892c7bf6df0edd436560d5776d5
accepted_at: 1796211334.6
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: 2026-12-02T10:55:33Z
pilot_done_tip: e004bb19b5406892c7bf6df0edd436560d5776d5
pilot_done_at: 2026-12-02T11:35:36Z
pilot_started: 1796208875
resolves: [merge_conflict@2026-12-02T10:54:36Z]
lane_stop: merged 2026-12-02T12:57:41Z
verified: strong
unproven: [meaning]
---
# Trunk red: test_lanepilot.LaneBusyHooks setUp makedirs fails on the .git/hooks that git init made
## Raw request
> test_lanepilot.LaneBusyHooks is red on foreman/build since the T-6845 merge (fe0e0cbcdf): setUp calls os.makedirs(githooks) at plugin/tests/test_lanepilot.py:3046, and git init already made .git/hooks, so FileExistsError. Blocks T-7740 and every lane whose gate runs test_lanepilot.
## Interpretation
Reading 1 (chosen): the test's own setup is wrong; git init creates .git/hooks (with sample hooks), so makedirs must tolerate it. Reading 2 (ruled out): the code under test should create the hooks dir; ruled out because the failure is in setUp before any code under test runs.
## Assumptions (confidence)
## Acceptance criteria
- [x] LaneBusyHooks green — verify with `python3 plugin/tests/run.py test_lanepilot -k LaneBusyHooks`
- [x] the rest of test_lanepilot unchanged in result — verify with `python3 plugin/tests/run.py test_lanepilot`
## Non-goals
## Approach (options → choice → why)
Option 1: os.makedirs(githooks, exist_ok=True); likely outcome: green, one-line change. Option 2 (use what exists): reuse a helpers.py hook-install helper if one exists; fails if: none exists, adding scope. Option 3 (do less): skip the class; fails if: it hides the busy-hooks behaviour it covers. Choice 1 (95%): the smallest fix of the real cause, keeps every assertion.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Run python3 plugin/tests/run.py test_lanepilot -k LaneBusyHooks and see the FileExistsError (red)
2. [x] Change plugin/tests/test_lanepilot.py:3046 to os.makedirs(githooks, exist_ok=True); rerun the class green, then the module
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k LaneBusyHooks` → ✗ exit 1 · Ran 6 tests in 61.4s (1 jobs, 14 at a time; slowest: LaneBusyHooks 7s; cpu 7.7 s) / FAILED (1 classes: test_lanepilot.LaneBusyHooks) [ran] [world c30dcdb9a4] (2026-12-02T08:43:48Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot` → ✗ exit 1 · not run class: test_lanepilot.LastLineReaders.test_the_browser_crawl_prints_compact_json / not run class: test_lanepilot.FlushBusyLedger [ran] [world c30dcdb9a4] (2026-12-02T08:43:48Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k LaneBusyHooks` → ✗ exit 1 · Ran 6 tests in 29.8s (6 jobs, 14 at a time; slowest: LaneBusyHooks.test_a_builder_beside_a_hook_still_stops_the_round 2s, LaneBusyHooks.test_a_script_under_a_tests_hooks_folder_is_not_a_plugin_hook 2s, LaneBusyHooks.test_a_live_builder_process_stops_the_round_after_the_wait 2s; cpu 3.2 s; waited 21 s of 30 s wall for a slot (72%), 94 s summed over jobs) / FAILED (1 classes: test_lanepilot.LaneBusyHooks.test_a_git_hook_running_in_the_lane_is_not_a_plugin_hook) [ran] [tree 3487c7d70595] [world c30dcdb9a4] (2026-12-02T08:48:42Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k LaneBusyHooks` → exit 0 · Ran 6 tests in 14.9s (6 jobs, 14 at a time; slowest: LaneBusyHooks.test_a_builder_beside_a_hook_still_stops_the_round 2s, LaneBusyHooks.test_a_script_under_a_tests_hooks_folder_is_not_a_plugin_hook 2s, LaneBusyHooks.test_a_process_that_exits_within_the_wait_lets_the_clear_go_on 1s; cpu 2.9 s; waited 10 s of 15 s wall for a slot (66%), 26 s summed over jobs) / OK [ran] [tree facf2aacc094] [world c30dcdb9a4] (2026-12-02T08:49:07Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot -k LaneBusyHooks` → exit 0 · Ran 6 tests in 14.9s (6 jobs, 14 at a time; slowest: LaneBusyHooks.test_a_builder_beside_a_hook_still_stops_the_round 2s, LaneBusyHooks.test_a_script_under_a_tests_hooks_folder_is_not_a_plugin_hook 2s, LaneBusyHooks.test_a_process_that_exits_within_the_wait_lets_the_clear_go_on 1s; cpu 2.9 s; waited 10 s of 15 s wall for a slot (66%), 26 s summed over jobs) / OK [ran] [tree facf2aacc094] [world c30dcdb9a4] (2026-12-02T08:49:07Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree facf2aacc094] (2026-12-02T10:51:21Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree facf2aacc094] (2026-12-02T10:51:22Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k LaneBusyHooks` → exit 0 · Ran 6 tests in 33.9s (1 jobs, 14 at a time; slowest: LaneBusyHooks 6s; cpu 2.6 s; waited 19 s of 34 s wall for a slot (56%), 19 s summed over jobs) / OK [ran] [tree b299a8b86177b56df94fbdaf2d8f63b9741d3188] [world c30dcdb9a4] (2026-12-02T11:33:58Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot` → exit 0 · Ran 620 tests in 2265.6s (493 jobs, 14 at a time; slowest: SensitiveFix.test_a_fix_that_makes_the_diff_sensitive_raises_the_lens_set_at_the_new_tip 38s, Exhausted.test_the_next_sweep_waits_for_a_new_commit_and_spends_nothing 33s, Hardened.test_the_pilot_commit_event_names_the_commit_the_fix_round_made 33s; cpu 630.5 s; waited 2215 s of 2266 s wall for a slot (98%), 28436 s summed over jobs; left free slots to others: a priority run 165 s of 2266 s wall) / OK [ran] [tree b299a8b86177b56df94fbdaf2d8f63b9741d3188] [world c30dcdb9a4] (2026-12-02T11:33:58Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree b299a8b86177] (2026-12-02T11:34:38Z)
- (audit intent) `fm audit run (lane pilot judge of declined findings)` → ok [tree b299a8b86177] (2026-12-02T11:35:21Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k LaneBusyHooks` → exit 0 · Ran 6 tests in 5.6s (6 jobs, 14 at a time; slowest: LaneBusyHooks.test_a_git_hook_running_in_the_lane_is_not_a_plugin_hook 1s, LaneBusyHooks.test_a_live_builder_process_stops_the_round_after_the_wait 1s, LaneBusyHooks.test_a_builder_beside_a_hook_still_stops_the_round 1s; cpu 2.6 s) / OK [ran] [tree 59cf0f9ea800] [world c30dcdb9a4] (2026-12-02T13:35:15Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot` → exit 0 · Ran 456 tests in 285.6s (404 jobs, 14 at a time; slowest: LoopExits.test_a_tip_that_moved_during_the_re_review_after_a_fix_is_not_stamped 7s, FixInClaudeFolder.test_a_fix_round_starts_its_session_with_claude_bench_off 7s, Parked.test_a_stamped_tip_with_only_medium_findings_settles_with_no_review 6s; cpu 540.2 s; waited 257 s of 286 s wall for a slot (90%), 2381 s summed over jobs; left free slots to others: fair share 33 s of 286 s wall); 179 more green in the cache / OK [ran] [tree 59cf0f9ea800] [world c30dcdb9a4] (2026-12-02T13:35:15Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot.LaneBusyHooks` → exit 0 · Ran 0 tests in 17.6s (0 jobs, 14 at a time; slowest: ; cpu 12.8 s); 6 more green in the cache / OK [ran] [tree 59cf0f9ea800] [world c30dcdb9a4] (2026-12-02T13:35:15Z)
- (audit edge) `self: read the merged diff ebeafefc4e^1..ebeafefc4e on plugin/tests/test_lanepilot.py; the setUp makedirs already passes exist_ok=True on trunk, the merge only notes that git init made .git/hooks; LaneBusyHooks green (27 s)` → git init's sample hooks present → makedirs exist_ok, class green [tree 59cf0f9ea800] (2026-12-02T13:35:15Z)
- (audit self) `self: read the merged diff ebeafefc4e^1..ebeafefc4e on plugin/tests/test_lanepilot.py; the setUp makedirs already passes exist_ok=True on trunk, the merge only notes that git init made .git/hooks; LaneBusyHooks green (27 s)` → no findings [tree 59cf0f9ea800] (2026-12-02T13:35:15Z)
## Log
- 2026-12-02T08:31:45Z created
- 2026-12-02T08:44:16Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9956.builder.md
- 2026-12-02T08:47:34Z focused
- 2026-12-02T08:47:34Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-12-02T08:47:57Z focused
- 2026-12-02T10:54:33Z land: parked: conflicts with foreman/build: plugin/tests/test_lanepilot.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-12-02T10:55:33Z lane pilot: a headless agent resolved the merge conflict; it returns to the review
- 2026-12-02T12:57:41Z merged worktree-agent-a1ef010f303546f40 in merge train
- 2026-12-02T12:57:51Z land: close refused: T-9956 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-9956, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lane … @ 2f038287d8c8 e004bb19b5 cbbc27c48692
- 2026-12-02T13:29:02Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a1ef010f303546f40
- 2026-12-02T13:29:04Z focused
- 2026-12-02T13:37:16Z done
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8892 [FIX M, done, 6 steps] Trunk red, guard and serve: 5 classes red alone at 649455a6fe block every ship — lesson: a red conflict record holds every lane merge, its …
- T-9312 [FIX S, done, 4 steps] test_pm_reopen.AncestorExitCodes red on trunk: its scanner (explicit(),…
- T-8300 [FIX M, done, 2 steps] Batch: Small correctness notes from builders: …; test_verifying.Independent red on trunk… — lesson: Test a verify path by calling it direct…
- decision 2026-11-29: [costly] Parked T-7834 at a one-way, ambiguous step: T-7829: the shadow build child runs with HOME (and XDG dirs) pointed at a fresh temp dir, never…
- similar finished tasks took 2–6 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
## Preflight
Changed in scope since this was planned (2026-12-02): plugin/tests/test_lanepilot.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Files touched
- plugin/tests/test_lanepilot.py
