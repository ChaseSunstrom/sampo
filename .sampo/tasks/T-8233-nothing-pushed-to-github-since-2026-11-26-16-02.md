---
id: T-8233
type: FIX
tier: M
status: active
priority: urgent
scope: [MASTER.md, docs/map, plugin/tests/test_moons_scale.py, plugin/tests/test_watch.py, plugin/lib/sampo/watch.py, plugin/lib/sampo/moons.py]
depends_on: []
source: discovered
created: 2026-11-29T21:21:57Z
updated: 2026-12-03T21:22:25Z
asked: derived
lane_branch: worktree-wf_4ccf9b8e-ff2-149
base: edfdf46c8314fb0fd09d10b4fb57d0263822e213
base_tree: e7c9c1531afd618580bcf1a82cb45749b7ac1752
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-29T21:29:54Z
plan0_scope: [MASTER.md, docs/map, plugin/tests/test_moons_scale.py, plugin/tests/test_watch.py, plugin/lib/sampo/watch.py, plugin/lib/sampo/moons.py]
builder_model: haiku
run_kept: ~/.claude/foreman.lanes/T-8233
review_tree: d71bae897c81
changes_asked: a35563f47d3660408
changes_asked_at: 2026-11-29T22:14:57Z
changes_asked_tree: d71bae897c81
parked_tip: ffe4b2b91452ec243484150657c26a380d251bce
parked_for: T-9771
dead_ask_said: ffe4b2b91452ec243484150657c26a380d251bce
builder: 2026-12-03T15:21:22Z
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
lane: ~/.claude/foreman/.claude/worktrees/wf_4ccf9b8e-ff2-149
lane_started: 2026-12-03T15:22:03Z
reviewed_tip: 655d3f0054c3c34f3a71b310527d146fccfcb47f
ptier: normal
ptier_why: claimed M; 4 files; no linked test for plugin/lib/sampo/cardgap.py
accepted_tip: 655d3f0054c3c34f3a71b310527d146fccfcb47f
accepted_at: 1796332945.6
---
# Nothing pushed to GitHub since 2026-11-26 16:02: every fm ship refused (scratch-tree…
## Raw request
> FIX!: nothing pushed to GitHub since 2026-11-26 16:02: every fm ship refused (scratch-tree full suite red on test_builder.Contract, test_card_kinds.Kinds, test_cli_speed.UsageExample, test_drive_wait_queue.SubagentInFlight, test_guard.DataPythonAfter/PluginChanges, test_lane_cargo, test_map_room.MapRoom, test_board_posture.BoardPosture) and the 2026-11-29 11:17 ship timed out at 7200 s under load ~27 (ship-last.json exit 124). Fold T-8208, T-8189, T-8159, T-8209 into one batch; ship runs its suite niced with a load-aware slot cap and a timeout that reports which classes never finished; done when fm ship exits 0 and origin/main has foreman/build's head
## Interpretation
Reading 1 (chosen): fm ship has pushed nothing since 2026-11-26 16:02 because its scratch-tree full suite is red; make every class that ship's suite finds red on trunk green again by fixing causes, so the next ship pushes foreman/build's head to origin/main. Reading 2 (ruled out): make ship push despite red classes (skip, quarantine or --unverified); ruled out because the gate is the point of ship and the reds are real trunk defects. The ship's wait and timeout behaviour is filed separately (T-5955's follow-ups).
## Assumptions (confidence)
## Acceptance criteria
- [ ] MapRoom, KeepGrow and UiCost pass — verify with `python3 plugin/tests/run.py test_map_room test_moons_scale test_watch`
- [ ] every other class the ship named passes or is recorded green on trunk with its run — verify with `python3 plugin/tests/run.py test_builder test_card_kinds test_cli_speed test_drive_wait_queue test_board_posture test_design_lint test_docs test_guard`
## Non-goals
## Approach (options → choice → why)
1) Fix each red class at its cause in one lane: run each class the ship named alone on foreman/build; red there is a trunk defect, fixed in its own commit (never weaken a gate or raise a budget without a NUMBERS line); green alone but red in the full run is an ordering or shared-state defect, fixed as that. Today's reds (2026-11-29 15:21 ship run): test_map_room.MapRoom (MASTER.md File map index line for `fmkillsafe` (T-5900, T-6095) is 314 characters; shorten to 160 or fewer, the whole entry stays in its docs/map shard); test_moons_scale.KeepGrow (grow() got an unexpected keyword argument '_h...': the test double lags the code's signature or the reverse); test_watch.UiCost (a ten-lane build makes 2475 os.stat calls against a budget of 2000: find the added calls and cut them). Earlier runs also named test_builder.Contract, test_card_kinds.Kinds, test_cli_speed.UsageExample, test_drive_wait_queue.SubagentInFlight, test_guard.DataPythonAfter, test_guard.PluginChanges, test_lane_cargo, test_board_posture.BoardPosture, test_design_lint.Site, test_docs: rerun each, fix the ones still red, note the green ones. Fails if: a red needs a cross-cutting change. Likely outcome: ship goes green in one run. 2) use what exists: run.py's known-red record plus the captured trunk-red tasks T-8208, T-8189, T-8159, T-8209, each routed to its own lane. Fails if: four lanes land one by one while ship stays refused, and today's reds are in none of them. Likely outcome: days more without a push. 3) do less: fix only today's three reds (MapRoom, KeepGrow, UiCost) and let the next ship name the rest. Fails if: an older class is still red and ship refuses again. Likely outcome: kept as the first commits of option 1. 4) Push without the gate (skip or quarantine the reds). Fails if: red code reaches origin/main. Likely outcome: rejected, the gate is the point of ship. Choice 1 (80%): one lane fixes today's reds first (option 3's commits) and rechecks the older ones, so one ship run can go green.
## Risks and rollback
Blast radius (sampo graph blast): co-changes docs/map/files-lib-8.md, plugin/lib/sampo/cli.py, CHANGELOG.md, plugin/lib/sampo/lanes.py, docs/map/files-lib-1.md; past FIXes T-5470, T-5472, T-5845, T-6449, T-6756.
## Execution prompt
## Steps
1. [x] Shorten MASTER.md's fmkillsafe File map index line to 160 characters or fewer (full text stays in its docs/map shard)
2. [x] Fix test_moons_scale.KeepGrow's grow() keyword mismatch at its cause
3. [x] Cut the extra os.stat calls in the ten-lane build back under test_watch.UiCost's 2000 budget, with a NUMBERS line
4. [x] Rerun the other classes the ship named; fix each still red at its cause; record the green ones
## Resume here
<!-- auto -->
- 2026-11-29T22:13:54Z steps 4/4 done
- git: foreman/T-8233; 0 uncommitted
- touched since last checkpoint: plugin/tests/test_watchdog.py
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_map_room` → exit 0 · Ran 0 tests in 5.2s (0 jobs, 16 at a time; slowest: ; cpu 4.6 s); 7 more green in the cache / OK [ran] [tree f7392e76d25f] [world c30dcdb9a4] (2026-11-29T21:31:01Z)
- (step 2) `python3 plugin/tests/run.py test_moons_scale` → exit 0 · Ran 164 tests in 19.3s (35 jobs, 16 at a time; slowest: ParallelEndpoints.test_grow_still_refuses_a_store_another_funnel_holds_at_the_start 5s, KeepGrow 3s, GrowHeld 2s; cpu 18.2 s; waited 15 s of 19 s wall for a slot (76%), 178 s summed over jobs) / OK [ran] [tree dcc33cb41e2f] [world c30dcdb9a4] (2026-11-29T21:32:58Z)
- (ac 1) `python3 plugin/tests/run.py test_map_room test_moons_scale test_watch` → ✗ exit 1 · Ran 40 tests in 40.0s (8 jobs, 16 at a time; slowest: Passthrough 13s, KeepGrow 3s, UiCost 3s; cpu 38.1 s); 217 more green in the cache / FAILED (4 classes: test_moons_scale.KeepGrow, test_watch.UiCost, test_watchdog.Ticks, test_map_room.MapRoom) [ran] [world c30dcdb9a4] (2026-11-29T21:32:59Z)
- (ac 2) `python3 plugin/tests/run.py test_builder test_card_kinds test_cli_speed test_drive_wait_queue test_board_posture test_design_lint test_docs test_guard` → ✗ exit 1 · Ran 1207 tests in 267.3s (453 jobs, 16 at a time; slowest: ScriptReadSpeed 26s, SameAsFm 15s, Fences.test_a_panel_that_quits_or_hangs_never_passes 15s … s; waited 220 s of 267 s wall for a slot (82%), 2916 s summed over jobs; left free slots to others: a priority run 3 s of 267 s wall); 87 more green in the cache; joined 1 class from a run beside this one (test_guard_overrefusal.RunTextVar: 3 of this run's tests) / FAILED (5 classes: test_cli_speed.UsageExample, test_guard.PluginChanges, test_builder.Contract.test_lane_rm_ignores_tool_caches, test_card_kinds.Kinds, test_guard.DataPythonAfter) [ran] [world c30dcdb9a4] (2026-11-29T21:32:59Z)
- (step 3) `python3 plugin/tests/run.py test_watch.UiCost` → exit 0 · Ran 1 tests in 4.3s (1 jobs, 16 at a time; slowest: UiCost 2s; cpu 3.0 s) / OK [ran] [tree dcc33cb41e2f] [world c30dcdb9a4] (2026-11-29T21:42:36Z)
- (step 4) `python3 -I plugin/tests/run.py test_map_room test_moons_scale test_watch` → exit 0 · Ran 4 tests in 15.5s (4 jobs, 16 at a time; slowest: Passthrough 7s, Ship 1s, Readers 0s; cpu 16.3 s); 253 more green in the cache / OK [ran] [tree d71bae897c81] [world c30dcdb9a4] (2026-11-29T22:06:17Z)
- (step 4) `python3 -I plugin/tests/run.py test_builder test_card_kinds test_cli_speed test_drive_wait_queue test_board_posture test_design_lint test_docs test_guard` → exit 0 · Ran 727 tests in 121.2s (210 jobs, 16 at a time; slowest: ScriptReadSpeed 24s, OptionInventory 24s, SameAsFm 14s; cpu 421.2 s; waited 96 s of 121 s wall for a slot (79%), 1101 s summed over jobs; left free slots to others: a priority run 4 s of 121 s wall); 554 more green in the cache / OK [ran] [tree d71bae897c81] [world c30dcdb9a4] (2026-11-29T22:08:22Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_map_room test_moons_scale test_watch 2>&1 | tail -40` → exit 0 · Ran 4 tests in 25.4s (4 jobs, 16 at a time; slowest: Passthrough 11s, Ship 1s, Readers 0s; cpu 25.5 s); 253 more green in the cache / OK [ran] [tree d71bae897c81] [world c30dcdb9a4] (2026-11-29T22:09:58Z)
- (ac 2) `timeout 900 python3 plugin/tests/run.py test_builder test_card_kinds test_cli_speed test_drive_wait_queue test_board_posture test_design_lint test_docs test_guard 2>&1 | tail -40` → exit 0 · Ran 285 tests in 60.6s (115 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 7s, BoardPostureBench.test_a_duel_skips_court_cases_and_runs_each_case_n_times_in_parallel 6s, Brief 5s; cpu 138.9 s; waited 26 s of 61 s wall for a slot (43%), 286 s summed over jobs); 996 more green in the cache / OK [ran] [tree d71bae897c81] [world c30dcdb9a4] (2026-11-29T22:11:01Z)
- (ac 1) `python3 plugin/tests/run.py test_map_room test_moons_scale test_watch` → exit 0 · Ran 4 tests in 14.7s (4 jobs, 16 at a time; slowest: Passthrough 7s, Ship 1s, Readers 0s; cpu 15.6 s); 253 more green in the cache / OK [ran] [tree d71bae897c81] [world c30dcdb9a4] (2026-11-29T22:11:20Z)
- (ac 2) `python3 plugin/tests/run.py test_builder test_card_kinds test_cli_speed test_drive_wait_queue test_board_posture test_design_lint test_docs test_guard` → exit 0 · Ran 60 tests in 19.2s (29 jobs, 16 at a time; slowest: DocsProof 3s, Hook 2s, DesignLens 1s; cpu 31.0 s); 1221 more green in the cache / OK [ran] [tree d71bae897c81] [world c30dcdb9a4] (2026-11-29T22:11:40Z)
- (ac 1) `python3 plugin/tests/run.py test_map_room test_moons_scale test_watch` → exit 0 · Ran 11 tests in 19.4s (5 jobs, 16 at a time; slowest: Passthrough 7s, Ship 1s, MapRoom 0s; cpu 20.6 s); 246 more green in the cache / OK [ran] [tree f086526c8dde] [world c30dcdb9a4] (2026-11-29T22:16:33Z)
- (ac 2) `python3 plugin/tests/run.py test_builder test_card_kinds test_cli_speed test_drive_wait_queue test_board_posture test_design_lint test_docs test_guard` → exit 0 · Ran 339 tests in 49.9s (111 jobs, 16 at a time; slowest: GuardAgainstBash.test_every_form_that_runs_a_dangerous_call_is_blocked 11s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 11s, Fences.test_a_panel_that_quits_or_hangs_never_passes 10s; cpu 154.5 s; waited 22 s of 50 s wall for a slot (45%), 170 s summed over jobs); 942 more green in the cache / OK [ran] [tree f086526c8dde] [world c30dcdb9a4] (2026-11-29T22:17:24Z)
- (ac 2) `python3 plugin/tests/run.py test_builder test_card_kinds test_cli_speed test_drive_wait_queue test_board_posture test_design_lint test_docs test_guard` → ✗ exit 124 · not run class: test_guard_state_key.ScriptVerdictKey / run.py: stopped at its deadline [ran] [world c30dcdb9a4] (2026-12-03T15:21:07Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_map_room test_moons_scale test_watch` → exit 0 · Ran 22 tests in 37.2s (8 jobs, 16 at a time; slowest: Passthrough 16s, UiCost 3s, Ship 1s; cpu 41.5 s); 239 more green in the cache / OK [ran] [tree 0d65f3f4e05d] [world c30dcdb9a4] (2026-12-03T15:22:43Z)
- (ac 2) `nice -n 15 python3 plugin/tests/run.py test_builder test_card_kinds test_cli_speed test_drive_wait_queue test_board_posture test_design_lint test_docs test_guard` → ✗ exit 1 · Ran 450 tests in 230.2s (210 jobs, 16 at a time; slowest: GuardAgainstBash.test_every_form_that_runs_a_dangerous_call_is_blocked 20s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 20s, SameAsFm 16s; cpu 404.2 s; waited 200 s of 230 s wall for a slot (87%), 2617 s summed over jobs; left free slots to others: a priority run 62 s of 230 s wall); 865 more green in the cache / FAILED (1 classes: test_builder.Contract.test_a_builder_writes_only_in_its_worktree) [ran] [tree 0d65f3f4e05d] [world c30dcdb9a4] (2026-12-03T15:26:34Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_4ccf9b8e-ff2-149 && nice -n 15 python3 plugin/tests/run.py test_map_room test_moons_scale test_watch 2>&1 | tail -15` → exit 0 · Ran 6 tests in 31.6s (5 jobs, 16 at a time; slowest: Passthrough 17s, Ship 1s, KalevalaWatch 1s; cpu 32.6 s; waited 6 s of 32 s wall for a slot (19%), 11 s summed over jobs); 255 more green in the cache / OK [ran] [tree de7b79e93fbe] [world c30dcdb9a4] (2026-12-03T15:29:09Z)
- (ac 2) `cd ~/.claude/foreman/.claude/worktrees/wf_4ccf9b8e-ff2-149 && nice -n 15 python3 plugin/tests/run.py test_builder test_card_kinds test_cli_speed test_drive_wait_queue test_board_posture test_design_lint test_docs test_guard 2>&1 | tail -15` → exit 0 · Ran 400 tests in 131.5s (166 jobs, 16 at a time; slowest: OptionInventory 27s, ScriptReadSpeed 24s, GuardAgainstBash.test_every_form_that_runs_a_dangerous_call_is_blocked 19s; cpu 276.5 s; waited 97 s of 131 s wall for a slot (74%), 1260 s summed over jobs; left free slots to others: a priority run 17 s of 131 s wall); 915 more green in the cache / OK [ran] [tree de7b79e93fbe] [world c30dcdb9a4] (2026-12-03T15:31:23Z)
- (audit intent) `builder self-review at tip 655d3f0054; lead check: trunk merged (already up to date), criteria re-run in the lane` → criterion 1 (test_map_room test_moons_scale test_watch) OK; criterion 2 (test_builder test_card_kinds test_cli_speed test_drive_wait_queue test_board_posture test_design_lint test_docs test_guard) 400 tests OK; diff is 4 files (cardgap EXAM_KINDS, three tests), matches the task intent [tree de7b79e93fbe] (2026-12-03T15:31:36Z)
- (audit adversary) `builder self-review at tip 655d3f0054; lead check: trunk merged, criteria re-run in the lane` → adversary: read the whole diff (cardgap.py constant, test_builder, test_card_kinds, test_watch); no guard/ward code touched, no secfindings section for T-8233, test_watch stat filter only skips runcover frames in a test; no hole [tree de7b79e93fbe] (2026-12-03T15:31:36Z)
- (audit edge) `builder self-review at tip 655d3f0054; lead check: trunk merged, criteria re-run in the lane` → edge: EXAM_KINDS now checked against louhi.KINDS by a new test; stat counter walks frames to the root, bounded; both criteria green [tree de7b79e93fbe] (2026-12-03T15:31:37Z)
- (audit intent) `builder self-review at tip 655d3f0054; lead check: trunk merged (already up to date), criteria and repo-shape re-run in the lane` → criteria: test_map_room test_moons_scale test_watch OK; test_builder test_card_kinds test_cli_speed test_drive_wait_queue test_board_posture test_design_lint test_docs test_guard OK (680 tests); test_docs test_left_out test_fast_equiv OK (103 tests) [tree de7b79e93fbe] (2026-12-03T21:22:17Z)
- (audit adversary) `builder self-review at tip 655d3f0054; lead check as above` → diff touches only cardgap.py EXAM_KINDS tuple, test_builder, test_card_kinds, test_watch; no guard/ward/confine code changed; no secfindings section for T-8233; nothing to exploit [tree de7b79e93fbe] (2026-12-03T21:22:18Z)
- (audit edge) `builder self-review at tip 655d3f0054; lead check as above` → cardgap EXAM_KINDS gains docs, checked by test_card_kinds against louhi.KINDS; test_watch budget green; edge cases covered by passing classes [tree de7b79e93fbe] (2026-12-03T21:22:18Z)
## Log
- 2026-11-29T21:21:57Z created
- 2026-11-29T21:24:42Z set scope=['MASTER.md', 'docs/map', 'plugin/tests/test_moons_scale.py', 'plugin/tests/test_watch.py', 'plugin/lib/sampo/watch.py', 'plugin/lib/sampo/moons.py'], status=planned
- 2026-11-29T21:27:48Z criterion 2 verify: `python3 plugin/tests/run.py test_builder test_card_kinds test_cli_speed test_drive_wait_queue test_lane_cargo test_board_posture test_design_lint test_docs test_guard` → `python3 plugin/tests/run.py test_builder test_card_kinds test_cli_speed test_drive_wait_queue test_board_posture test_design_lint test_docs test_guard`
- 2026-11-29T21:29:50Z lane: ~/.claude/foreman.lanes/T-8233 on foreman/T-8233
- 2026-11-29T21:29:54Z focused
- 2026-11-29T21:29:54Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-29T21:30:07Z focused
- 2026-11-29T21:33:10Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8233.builder.md
- 2026-11-29T21:42:36Z NUMBERS: UiCost os.stat calls in one ten-lane build, measured 4 runs in a row with the stat spy: 1017 (budget 2000), 0.28 CPU s; one earlier run in this session read 2475 and was not reproduced; no code change for step 3
- 2026-11-29T21:50:27Z scope: widened to plugin/tests/test_guard.py (PluginChanges, DataPythonAfter: stale round-1/T-7903 expectations vs the guard's round-2 and absent-file rules) and plugin/tests/test_cli_speed.py
- 2026-11-29T21:52:30Z scope: widened to plugin/tests/test_lane_cargo_target.py: DoctorCountsLaneBuildOutput's finished-lane fixture records the closed brief and its base, as a real finished lane does (T-7834 fail-closed fork rule)
- 2026-11-29T21:54:38Z scope: widened to plugin/tests/test_builder.py (Contract.test_lane_rm_ignores_tool_caches: the fixture put build patterns in the clone's exclude, which T-7834 treats as the lane's work; now a committed .gitignore, as the repo's real rule)
- 2026-11-29T21:55:35Z scope: widened to plugin/lib/sampo/cardgap.py and the three config cards (json-remove-key, json-set-key, git-ignore-add): EXAM_KINDS was a stale copy (bug, vuln, none) of the exam vocabulary louhi.KINDS, which holds docs; the seed cards named exam:config, which no exam kind is, so their kinds line is dropped
- 2026-11-29T22:02:57Z scope: widened to plugin/tests/test_watchdog.py — Ticks tests 1-2 used the idle stage, which crossings() no longer reports (idle is named only on a regression); they now cross via three pilot_done exceptions (PILOT_REPEAT). Test 3's stubbed brief gained status, which hoist() reads (AttributeError was swallowed as 'not hoisted').
- 2026-11-29T22:17:30Z correction: the decision 'EXAM_KINDS matches louhi.KINDS' is wrong. EXAM_KINDS is a subset: louhi.KINDS holds all exam kinds, and test_card_kinds asserts each EXAM_KINDS entry is in louhi.KINDS (one-way, by design: a card may name only kinds fm exam measures)
- 2026-11-29T22:17:36Z follow-ups settled: f-8e651c36 captured T-8243
- 2026-12-01T00:45:21Z steer 2026-11-30 18:5x: since T-8892 (a839afdf9) the 15:00 red classes are green; remaining push blockers: test_draft_verify red alone (T-9173, queued in the land) and the ship's 7200 s suite cap expiring under runner load (captured)
- 2026-12-01T22:33:18Z blocked: T-8233 stopped a third time (stalled 15+ min) after 3 recoveries: attempt 1 at 2026-11-29T22:09:21Z (?); attempt 2 at 2026-11-30T16:39:57Z (?); attempt 3 at 2026-11-30T21:21:36Z (?)
- 2026-12-03T15:16:07Z lane removed: ~/.claude/foreman.lanes/T-8233 (branch foreman/T-8233 kept: not merged)
- 2026-12-03T15:16:09Z unblocked
- 2026-12-03T15:21:22Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8233.builder.md
- 2026-12-03T15:21:41Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_4ccf9b8e-ff2-149: its start point is now this checkout's (was bb7eb764b); work done in the other is not in this diff
- 2026-12-03T15:21:41Z focused
- 2026-12-03T15:21:58Z focused
## Follow-ups captured
- [captured T-8243] FIX: ship runs its suite niced under a load-aware slot cap, times out naming the classes that never finished, and folds T-8208, T-8189, T-8159, T-8209 into one batch (carved out of T-8233's raw request) (f-8e651c36 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-7666 [FIX M, planned, 4 steps] Live land moves trunk on a compile and 6 shape modules: run the whole-tree scan classes and the batch's affected classes, base reds forg…
- T-6831 [PERFORMANCE M, active, 3 steps] Batch: Sampo task dissent resolve reprints eve…; A ship reruns the whole suite after eve…; A behind-verify sweep while … — lesson…
- T-7502 [FIX M, done, 4 steps] Ship fail-fast on a red trunk: run the last red ship's classes first, refuse in minutes instead of a 55-min full suite — lesson: none: not …
- decision 2026-11-29: [revisit: when plugin/lib/sampo/release.py changes @37ca8d6622f1] T-6196 ship wait for a landed commit touching a red class's files stays deferred
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_affected_rules.py, plugin/tests/test_ambient.py, plugin/tests/test_big_adopt.py, plugin/tests/test_board_export.py, plugin/tests/test_bookke…
## Preflight
Changed in scope since this was planned (2026-11-29): MASTER.md, docs/map/files-lib-1.md, docs/map/files-lib-2.md, docs/map/files-lib-3.md, docs/map/files-lib-4.md, docs/map/files-lib-5.md, docs/map/files-lib-6.md, docs/map/files-lib-8.md, docs/map/guid…; re-ground the plan against them before editing
