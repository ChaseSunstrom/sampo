---
id: T-7903
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/outside.py, plugin/tests/test_outside.py, plugin/tests/test_defect_classes.py, plugin/tests/test_guard.py, plugin/lib/sampo/wardhead.py, plugin/tests/test_private_sink_inventory.py, plugin/lib/sampo/readme.py, plugin/lib/sampo/lanes.py, plugin/tests/test_ward_head.py]
depends_on: []
source: discovered
created: 2026-11-29T07:33:46Z
updated: 2026-11-29T12:39:47Z
asked: derived
plan_verify: [python3 -m pytest plugin/tests/test_outside.py -q, python3 -m pytest plugin/tests/test_defect_classes.py -q]
base: 67789cd738ec0603a7908d0ee615c58ee4bdc54e
base_tree: 1339616d5064072d9ad9d39716926976c6a7abea
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-29T10:36:20Z
plan0_scope: [plugin/lib/sampo/outside.py, plugin/tests/test_outside.py, plugin/tests/test_defect_classes.py]
builder_model: haiku
review_tree: 2a08010793ea
changes_asked: a98027711e7e053b5
changes_asked_at: 2026-11-29T10:57:43Z
changes_asked_tree: 3dc6ff3e3595
ptier: risky
ptier_why: sensitive: plugin/tests/test_guard.py; hook, guard, schema or migration path: plugin/tests/test_guard.py
verified: strong
unproven: [meaning]
pilot_for: tip:046b6b0f5550fdd0f0e38adb835417ec2780cf3d
deferred_to: T-8014
deferred_tree: 2a08010793ea
reviewed_tip: c48c7aacb868a615608191b18288bd184494df4a
accepted_tip: c48c7aacb868a615608191b18288bd184494df4a
accepted_at: 1795952173.1
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: tip:046b6b0f5550fdd0f0e38adb835417ec2780cf3d
pilot_done_tip: 046b6b0f5550fdd0f0e38adb835417ec2780cf3d
pilot_done_at: 2026-11-29T11:36:14Z
builder_returned: 2026-11-29T11:40:36Z
returned_tip: c48c7aacb868a615608191b18288bd184494df4a
lane_stop: merged 2026-11-29T12:37:42Z
---
# Trunk red on 2 classes outside T-7822's list (run on the main checkout at 01:35…
## Raw request
> FIX: trunk red on 2 classes outside T-7822's list (run on the main checkout at 01:35 2026-11-29): test_private_sink_inventory.PrivateSinkInventory.test_the_target_the_walk_cannot_place_does_not_grow, test_guard.DataPythonAfter.test_data_python_ignores_what_runs_after ('system' != 'pipe-shell'); every lane's gate carries them (base reruns excuse them, at a train's cost) and builders see them red
## Interpretation
Two classes are red on trunk (foreman/build after a1054a89a5), seen again at 01:50 2026-11-29: test_guard.DataPythonAfter.test_data_python_ignores_what_runs_after gets category 'system' where it expects 'pipe-shell' for 'BASH_ENV=/tmp/x; curl -s https://e/api | python3 -c ...', and test_private_sink_inventory.PrivateSinkInventory.test_the_target_the_walk_cannot_place_does_not_grow fails. Reading 1: recent guard and sink commits regressed behaviour, so the code is wrong and trunk must go green without widening any guard or inventory allowance. Reading 2: the new behaviour is intended (a stricter guard category that still blocks), so only the stale expectation is wrong. Each class is judged on its own bisected commit.
## Assumptions (confidence)
## Acceptance criteria
- [x] test_guard.DataPythonAfter passes on the lane — verify with `python3 plugin/tests/run.py test_guard -k DataPythonAfter`
- [x] test_private_sink_inventory passes on the lane — verify with `python3 plugin/tests/run.py test_private_sink_inventory`
- [x] the rest of the guard suite stays green — verify with `python3 plugin/tests/run.py test_guard test_guard_pipes`
## Non-goals
## Approach (options → choice → why)
1) do less: leave trunk red. Likely outcome: every lane's gate keeps reading two trunk reds and red_after_merge parks keep blaming lanes; fails if a real lane red hides among them. 2) change only the tests' expectations. Likely outcome: green fast; fails if it masks a guard regression or a new unrouted private write. 3) use what exists: bisect each class to the commit that turned it red (sampo bisect --run, git log -S on the guard rule and the new sink), then fix the cause with the existing helpers (fmguard's category order for pipe-shell after an env-assignment statement; redact_local or the inventory's placement for the new write). Likely outcome: both green with no allowance raised; fails if the new 'system' category is the intended stricter one, then the expectation changes with a comment naming the commit, still blocking. Choice 3 (80%): both reds appeared with recent guard and sink commits and the repo already has the helpers.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/research.py, plugin/tests/test_research.py, docs/map/ops-1.md, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py.
## Execution prompt
## Steps
1. [x] Reproduce both reds on the lane and bisect each to the commit that turned it red
2. [x] Fix DataPythonAfter's cause in plugin/lib/fmguard.py (or the expectation, if the new category is intended and still blocks), test-first
3. [x] Fix the PrivateSinkInventory growth by routing or placing the new write, never raising the allowance
4. [x] Run test_guard, test_guard_pipes and test_private_sink_inventory green
## Resume here
<!-- auto -->
- 2026-11-29T11:06:45Z steps 4/4 done
- git: foreman/T-7903; 5 uncommitted: plugin/lib/sampo/readme.py, plugin/lib/sampo/wardhead.py, plugin/tests/test_guard.py, plugin/tests/test_private_sink_inventory.py, plugin/tests/test_ward_head.py
- touched since last checkpoint: plugin/lib/sampo/wardhead.py, plugin/lib/sampo/readme.py
## Docs impact
none: no docs describe the export redaction or the shot recipe
## Verification evidence
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_guard -k DataPythonAfter 2>&1 | tail -3` → exit 0 · Ran 1 tests in 2.7s (1 jobs, 16 at a time; slowest: DataPythonAfter 0s; cpu 2.4 s) / OK [ran] [tree 0cf8fc853371] [world c30dcdb9a4] (2026-11-29T10:41:34Z)
- (step 1) `timeout 300 python3 plugin/tests/run.py test_guard -k DataPythonAfter 2>&1 | tail -3` → exit 0 · Ran 1 tests in 2.7s (1 jobs, 16 at a time; slowest: DataPythonAfter 0s; cpu 2.4 s) / OK [ran] [tree 0cf8fc853371] [world c30dcdb9a4] (2026-11-29T10:41:34Z)
- (ac 2) `timeout 115 python3 plugin/tests/run.py test_private_sink_inventory 2>&1 | tail -4` → exit 0 · Ran 12 tests in 41.7s (8 jobs, 16 at a time; slowest: PrivateSinkInventory.test_every_write_bound_for_the_repo_is_routed_through_redact_local_or_reviewed 22s, PrivateSinkInventory.test_the_target_the_walk_cannot_place_does_not_grow 22s, UnroutedSinksTheWalkFound 2s; cpu 62.5 s) / OK [ran] [tree 3dc6ff3e3595] [world c30dcdb9a4] (2026-11-29T10:51:25Z)
- (step 2) `timeout 115 python3 plugin/tests/run.py test_private_sink_inventory 2>&1 | tail -4` → exit 0 · Ran 12 tests in 41.7s (8 jobs, 16 at a time; slowest: PrivateSinkInventory.test_every_write_bound_for_the_repo_is_routed_through_redact_local_or_reviewed 22s, PrivateSinkInventory.test_the_target_the_walk_cannot_place_does_not_grow 22s, UnroutedSinksTheWalkFound 2s; cpu 62.5 s) / OK [ran] [tree 3dc6ff3e3595] [world c30dcdb9a4] (2026-11-29T10:51:25Z)
- (step 2) `python3 plugin/tests/run.py test_guard -k DataPythonAfter` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: DataPythonAfter 0s; cpu 1.3 s) / OK [ran] [tree 3dc6ff3e3595] [world c30dcdb9a4] (2026-11-29T10:51:37Z)
- (step 3) `python3 plugin/tests/run.py test_private_sink_inventory` → exit 0 · Ran 0 tests in 12.7s (0 jobs, 16 at a time; slowest: ; cpu 12.0 s); 12 more green in the cache / OK [ran] [tree 3dc6ff3e3595] [world c30dcdb9a4] (2026-11-29T10:51:53Z)
- (step 4) `python3 plugin/tests/run.py test_guard test_guard_pipes` → exit 0 · Ran 18 tests in 36.3s (8 jobs, 16 at a time; slowest: Hook 4s, Collect 1s, RuleIds 1s; cpu 30.8 s; waited 6 s of 36 s wall for a slot (17%), 30 s summed over jobs); 901 more green in the cache / OK [ran] [tree 3dc6ff3e3595] [world c30dcdb9a4] (2026-11-29T10:54:37Z)
- (step 4) `python3 plugin/tests/run.py test_guard -k DataPythonAfter` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: DataPythonAfter 0s; cpu 1.3 s) / OK [ran] [tree 66c3a3f93254] [world c30dcdb9a4] (2026-11-29T11:12:50Z)
- (step 4) `python3 plugin/tests/run.py test_private_sink_inventory` → exit 0 · Ran 0 tests in 12.7s (0 jobs, 16 at a time; slowest: ; cpu 12.3 s); 12 more green in the cache / OK [ran] [tree 66c3a3f93254] [world c30dcdb9a4] (2026-11-29T11:13:03Z)
- (step 4) `python3 plugin/tests/run.py test_guard test_guard_pipes` → exit 0 · Ran 672 tests in 63.4s (205 jobs, 16 at a time; slowest: ScriptReadSpeed 23s, StateEnvAsk.test_round9_each_process_substitution_slice_is_length_bounded 9s, StateEnvAsk.test_a_huge_word_is_searched_for_the_program_not_returned_whole 9s; cpu 159.3 s; waited 22 s of 63 s wall for a slot (34%), 211 s summed over jobs); 247 more green in the cache / OK [ran] [tree 66c3a3f93254] [world c30dcdb9a4] (2026-11-29T11:14:08Z)
- (audit intent) `read the diff against the three criteria and the task title` → ok: criteria met on current code; readme readme value-redaction test gap captured as T-8002 (not a criterion) [tree 66c3a3f93254] (2026-11-29T11:14:25Z)
- (audit edge) `read terms handling, empty and non-dict records, manifest encoding` → ok: terms read once and passed through redact_local; non-dict records pass through; manifest uses ensure_ascii=False [tree 66c3a3f93254] (2026-11-29T11:14:25Z)
- (audit maintainer) `read helper names, cap comment, scope of edits` → ok: helpers single-purpose and documented; cap comment states the 242 history; probes outside the repo [tree 66c3a3f93254] (2026-11-29T11:14:25Z)
- `python3 plugin/tests/run.py test_guard -k DataPythonAfter` → exit 0 · Ran 1 tests in 14.0s (1 jobs, 16 at a time; slowest: DataPythonAfter 0s; cpu 6.3 s; waited 7 s of 14 s wall for a slot (53%), 7 s summed over jobs) / OK (start tree + this task's tests) [ran] [tree 66c3a3f93254] [world c30dcdb9a4] (2026-11-29T11:15:02Z)
- `python3 plugin/tests/run.py test_guard -k DataPythonAfter` → exit 0 · Ran 1 tests in 2.9s (1 jobs, 16 at a time; slowest: DataPythonAfter 0s; cpu 1.3 s) / OK [ran] [tree 66c3a3f93254] [world c30dcdb9a4] (2026-11-29T11:15:02Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k DataPythonAfter` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T11:15:02Z [ran] [tree 66c3a3f93254] [world c30dcdb9a4] (2026-11-29T11:15:14Z)
- (ac 2) `python3 plugin/tests/run.py test_private_sink_inventory` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T11:13:03Z [ran] [tree 66c3a3f93254] [world c30dcdb9a4] (2026-11-29T11:15:14Z)
- (ac 3) `python3 plugin/tests/run.py test_guard test_guard_pipes` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T11:14:08Z [ran] [tree 66c3a3f93254] [world c30dcdb9a4] (2026-11-29T11:15:14Z)
- (audit edge) `intent, edge and maintainer lenses on the current diff; the three criteria re-run on the final code` → terms read once; non-dict records pass through; manifest keeps ensure_ascii=False [tree 66c3a3f93254] (2026-11-29T11:15:14Z)
- (audit adversary) `intent, edge and maintainer lenses on the current diff; the three criteria re-run on the final code` → the guard test changed only its fixture path (a missing BASH_ENV file); the guard code is untouched and the case still refuses as pipe-shell; the stray-file read is what the test no longer depends on [tree 66c3a3f93254] (2026-11-29T11:15:14Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 8cd2d1312f15] (2026-11-29T11:30:56Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 8cd2d1312f15] (2026-11-29T11:30:57Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 2a08010793ea] (2026-11-29T11:36:08Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 2a08010793ea] (2026-11-29T11:36:09Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 2a08010793ea] (2026-11-29T11:36:09Z)
- (audit intent) `fm audit run (findings deferred to T-8014)` → ok [tree 2a08010793ea] (2026-11-29T11:36:09Z)
- (audit maintainer) `fm audit run (findings deferred to T-8014)` → ok [tree 2a08010793ea] (2026-11-29T11:36:10Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k DataPythonAfter` → exit 0 · Ran 1 tests in 6.8s (1 jobs, 16 at a time; slowest: DataPythonAfter 0s; cpu 6.4 s) / OK [ran] [tree 2a08010793ea8d73bf3f0b32c3b0731da67c2f8b] [world c30dcdb9a4] (2026-11-29T11:42:53Z)
- (ac 2) `python3 plugin/tests/run.py test_private_sink_inventory` → exit 0 · Ran 12 tests in 36.1s (8 jobs, 16 at a time; slowest: PrivateSinkInventory.test_every_write_bound_for_the_repo_is_routed_through_redact_local_or_reviewed 19s, PrivateSinkInventory.test_the_target_the_walk_cannot_place_does_not_grow 19s, UnroutedSinksTheWalkFound 2s; cpu 56.7 s) / OK [ran] [tree 2a08010793ea8d73bf3f0b32c3b0731da67c2f8b] [world c30dcdb9a4] (2026-11-29T11:42:53Z)
- (ac 3) `python3 plugin/tests/run.py test_guard test_guard_pipes` → exit 0 · Ran 238 tests in 91.3s (88 jobs, 16 at a time; slowest: OptionInventory 24s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 16s, Latency 14s; cpu 283.2 s; waited 48 s of 91 s wall for a slot (52%), 474 s summed over jobs); 681 more green in the cache / OK [ran] [tree 2a08010793ea8d73bf3f0b32c3b0731da67c2f8b] [world c30dcdb9a4] (2026-11-29T11:42:53Z)
## Log
- 2026-11-29T07:33:46Z created
- 2026-11-29T07:43:10Z plan autofill: Approach: wrote the choice's percent as 'Choice N (80%)', as you worded it
- 2026-11-29T07:45:33Z set priority=urgent
- 2026-11-29T10:36:12Z planning pass: scope plugin/lib/sampo/outside.py, plugin/tests/test_outside.py, plugin/tests/test_defect_classes.py
- 2026-11-29T10:36:14Z lane: ~/.claude/foreman.lanes/T-7903 on foreman/T-7903
- 2026-11-29T10:36:20Z focused
- 2026-11-29T10:36:20Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-29T10:36:33Z focused
- 2026-11-29T10:41:42Z set scope=['plugin/lib/sampo/outside.py', 'plugin/tests/test_outside.py', 'plugin/tests/test_defect_classes.py', 'plugin/tests/test_guard.py']
- 2026-11-29T10:41:44Z scope widened to plugin/tests/test_guard.py: DataPythonAfter's BASH_ENV case read the stray /tmp/x (97 KB, over the read budget) as system; the case now uses a path inside its temp dir that is never created
- 2026-11-29T10:44:30Z set scope=['plugin/lib/sampo/outside.py', 'plugin/tests/test_outside.py', 'plugin/tests/test_defect_classes.py', 'plugin/tests/test_guard.py', 'plugin/lib/sampo/wardhead.py', 'plugin/tests/test_private_sink_inventory.py']
- 2026-11-29T10:44:30Z scope widened to wardhead.py and test_private_sink_inventory.py: the inventory's strict set is 244 against a cap of 242; 5 writers are new (lanes._pm_revert, lanes._restore_andon, levelcache.put, readme._write_records, wardhead.write_export), 3 fleet writers are now placed; wardhead's export text now goes through redact_local, the other four are reviewed with a reason; the cap is lowered to the measured count, never raised
- 2026-11-29T10:50:18Z set scope=['plugin/lib/sampo/outside.py', 'plugin/tests/test_outside.py', 'plugin/tests/test_defect_classes.py', 'plugin/tests/test_guard.py', 'plugin/lib/sampo/wardhead.py', 'plugin/tests/test_private_sink_inventory.py', 'plugin/lib/sampo/readme.py', 'plugin/lib/sampo/lanes.py']
- 2026-11-29T10:50:19Z scope widened to readme.py and lanes.py: the two writers the inventory counts as unplaceable are routed through c.redact_local (readme shots.json, the lanes sampo-revert mark, a hex sha so unchanged); the other writers stay counted in UNCLASSIFIED_MAX
- 2026-11-29T10:59:31Z set scope=['plugin/lib/sampo/outside.py', 'plugin/tests/test_outside.py', 'plugin/tests/test_defect_classes.py', 'plugin/tests/test_guard.py', 'plugin/lib/sampo/wardhead.py', 'plugin/tests/test_private_sink_inventory.py', 'plugin/lib/sampo/readme.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_ward_head.py']
- 2026-11-29T10:59:32Z scope: test_ward_head.py gets the home-path-as-tilde test the review asked for (the export's command text is redacted by value now)
- 2026-11-29T11:07:34Z hypothesis: passing terms=c.private_terms() once keeps redaction identical and the callers match; verify by test_ward_head + test_readme + test_private_sink_inventory
- 2026-11-29T11:15:30Z done
- 2026-11-29T11:15:44Z committed 046b6b0f55 (6 files)
- 2026-11-29T11:40:36Z fm run: its session returned; the lane pilot reviews it
- 2026-11-29T12:37:42Z merged foreman/T-7903 in merge train
- 2026-11-29T12:39:47Z lane removed: ~/.claude/foreman.lanes/T-7903
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7666 [FIX M, planned, 4 steps] Live land moves trunk on a compile and 6 shape modules: run the whole-tree scan classes and the batch's affected classes, base reds forg…
- T-6231 [FIX M, blocked, 3 steps] Baseline red after T-6184: 11 classes still fail on trunk 542a38fa7 (ship refused 00:23)
- T-6707 [FIX M, blocked, 8 steps] Batch: FIX: a builder's empty worktree is remo…; The Stop hook nags about missing verifi…; FIX: a land run never retrie…
- decision 2026-11-27: ExcuseSitesKnownRed allow-lists _land_trains and retry_left
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_outside.py
## Regression test
none: the change is test hygiene: DataPythonAfter's BASH_ENV case now uses a path that never exists. The start tree plus the new test file still passes on this machine, so no red→green proof exists; the red came from a stray /tmp/x on other machines, which prove cannot reproduce. No product behaviour changed.
## Why not caught
the trunk gate ran the test, but nothing fails when a test reads a stray file outside the repo; T-8001 captures the sibling case
## Lessons
- A test that reads a path outside the repo goes red on another machine; use a path that never exists (T-7903; T-8001 is the sibling)
## Files touched
- plugin/tests/test_guard.py
- plugin/tests/test_private_sink_inventory.py
- plugin/lib/sampo/wardhead.py
- plugin/lib/sampo/readme.py
- plugin/lib/sampo/lanes.py
- plugin/tests/test_ward_head.py
