---
id: T-10254
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/blocked.py, plugin/tests/test_blocked_review.py, plugin/tests/test_blocked_soon.py, plugin/tests/test_trunk_red_capture.py, plugin/tests/test_ship.py, plugin/lib/sampo/eco.py, plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/core.py, plugin/lib/sampo/release.py, plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
depends_on: []
source: discovered
created: 2026-12-02T23:18:53Z
updated: 2026-12-03T17:47:52Z
asked: derived
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_map_room, python3 -m unittest discover -s plugin/tests -p test_bench_swe.py, sampo research show brainstorm-20261130-intelligence]
base: 6cb83238f2204ea6dea7cc00345ed47f287f7c07
base_tree: 9381bab070d3d04095d05110147c9a544f58992e
lane_born: 2026-12-02T23:35:21Z
predict_minutes: 52
predict_attempts: 1
plan0_at: 2026-12-02T23:35:25Z
plan0_scope: [plugin/lib/sampo/blocked.py, plugin/tests/test_blocked_review.py, plugin/tests/test_blocked_soon.py]
builder_model: haiku
review_tree: a0735ad14d4e
changes_asked: a6567a97e37edd271
changes_asked_at: 2026-12-03T04:26:29Z
changes_asked_tree: 85116afc358a
ptier: normal
ptier_why: claimed M; 6 files; 202 changed lines; no linked test for plugin/lib/sampo/core.py, plugin/lib/sampo/eco.py, plugin/lib/sampo/lanes.py, 1 left out
verified: strong
deferred_to: T-10297
deferred_tree: f6477064f4e8
reviewed_tip: ea01bbaf6d11c3e30c6c392954fea964163014c8
accepted_tip: ea01bbaf6d11c3e30c6c392954fea964163014c8
accepted_at: 1796274504.6
pilot_outcome: accepted
pilot_reason: 
recoveries: [run_unfinished@2026-12-03T03:34:50Z]
builder_returned: 2026-12-03T05:01:20Z
returned_tip: ea01bbaf6d11c3e30c6c392954fea964163014c8
pilot_started: 1796273911
resolves: [merge_conflict@2026-12-03T04:58:32Z, merge_conflict@2026-12-03T05:00:10Z]
pilot_for: 2026-12-03T05:01:20Z
pilot_done_for: 2026-12-03T05:01:20Z
pilot_done_tip: ea01bbaf6d11c3e30c6c392954fea964163014c8
pilot_done_at: 2026-12-03T05:08:27Z
lane_stop: merged 2026-12-03T06:30:07Z
lane_stop_tip: ea01bbaf6d11c3e30c6c392954fea964163014c8
---
# Trunk-red captures sit unplanned with no scope, so the runner never takes them; ship to origin main was blocked 6 days (T-10204, T-10217, T-10249)
## Raw request
> Trunk-red captures sit unplanned with no scope, so the runner never takes them; ship to origin main was blocked 6 days (T-10204, T-10217, T-10249)
## Interpretation
Reading 1: A trunk-red capture is filed already planned, with scope taken from the red classes' test files and their linked modules, and one verify command per class, so the runner can pick it up at capture time. Reading 2: The runner is changed to infer scope and verify commands for unplanned captures after they are filed. Reading 1 holds. The brief names capture-time filing as the fix, and the runner only takes captures that already have scope, so changing the runner would leave the capture format unchanged and still block the runner.
## Assumptions (confidence)
## Acceptance criteria
- [x] a trunk-red capture is filed planned, with scope from the red classes' test files and their linked modules and a verify per class, so the runner can take it — verify with `python3 plugin/tests/run.py test_trunk_red_capture -k planned_with_scope`
- [x] a ship refused by known trunk reds names the open capture in sampo next as the one thing blocking the push, with its age — verify with `python3 plugin/tests/run.py test_ship -k names_blocking_capture`
## Non-goals
## Approach (options → choice → why)
1. use what exists: reuse the current trunk-red capture filing path. At filing, collect the failing test classes, map each class's test file and its linked modules, and write a verify command per class using the runners the repository already has (python3 plugin/tests/run.py test_map_room, python3 -m unittest discover -s plugin/tests -p test_bench_swe.py). fails if: the capture path does not expose which test file belongs to each red class, so the mapping has to be added there first. Choice 1 (65%): it keeps the change in one place and matches the brief's scope-at-capture requirement, but it depends on the capture path exposing class-to-file data, which I have not yet confirmed. 2. do less: file the capture as planned with scope from the test files only, and leave linked modules out. likely outcome: the first criterion passes, but the runner may not reach modules that the failing tests import, so the capture can still stall after the first pass. 3. new mapper: add a separate module that builds the class-to-module map at capture time and is called from the filing path. likely outcome: works, but duplicates linking logic that may already exist, and adds a second place to maintain. 4. runner-side inference: have the runner derive scope and verify for unplanned captures when it picks them up. fails if: the runner cannot tell which verify runner a class needs, so it would invent commands. Rejected, since it moves the fix away from the filing point the brief names.
## Risks and rollback
Blast radius (sampo graph blast): co-changes CHANGELOG.md, plugin/tests/test_retired_models.py, plugin/templates/standing-intent.md, plugin/tests/helpers.py, plugin/tests/test_genesis.py; past FIXes T-6711.
## Execution prompt
## Steps
1. [x] Red tests
2. [x] Fill scope and per-class verify at capture time
3. [x] sampo next names the ship blocker
## Resume here
<!-- auto -->
- 2026-12-03T04:25:22Z steps 3/3 done
- git: foreman/T-10254; 1 uncommitted: plugin/lib/sampo/serve.py
- touched since last checkpoint: plugin/lib/sampo/core.py, plugin/lib/sampo/eco.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/tests/test_ship.py, plugin/lib/sampo/serve.py
- failures met: terminated timeout 0 python0 run.py test_pm_settle test_postmerge test_land_trunk_red_ret…
## Docs impact
none: internal pool and capture fix
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_trunk_red_capture test_ship -k names_blocking_capture -k planned_with_scope -k verify -k plan_gap -k refused_by_known` → exit 0 · Ran 9 tests in 8.9s (7 jobs, 14 at a time; slowest: Bounds 2s, Ship.test_the_ships_full_suite_settles_the_pending_verify_behind_it 1s, Ship.test_a_ship_refused_by_known_trunk_reds_names_the_open_capture_in_next 1s; cpu 4.0 s; waited 6 s of 9 s wall for a slot (71%), 25 s summed over jobs) / OK [ran] [tree 661ee5b7497d] [world c30dcdb9a4] (2026-12-03T00:02:53Z)
- (step 2) `python3 plugin/tests/run.py test_trunk_red_capture` → ✗ exit 1 · Ran 4 tests in 6.2s (1 jobs, 14 at a time; slowest: TrunkRedCapture 0s; cpu 2.6 s) / FAILED (1 classes: test_trunk_red_capture.TrunkRedCapture) [ran] [tree 661ee5b7497d] [world c30dcdb9a4] (2026-12-03T00:03:04Z)
- (step 3) `python3 plugin/tests/run.py test_ship -k names_blocking_capture` → ✗ exit 1 · run.py: no test matches test_ship with -k names_blocking_capture [ran] [tree 661ee5b7497d] [world c30dcdb9a4] (2026-12-03T00:03:07Z)
- (step 2) `python3 plugin/tests/run.py test_trunk_red_capture -k planned_with_scope` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 14 at a time; slowest: TrunkRedCapture 0s; cpu 1.4 s) / OK [ran] [tree b64466adbec1] [world c30dcdb9a4] (2026-12-03T00:03:50Z)
- (step 3) `python3 plugin/tests/run.py test_ship -k names_blocking_capture` → exit 0 · Ran 1 tests in 2.9s (1 jobs, 14 at a time; slowest: Ship 1s; cpu 1.7 s) / OK [ran] [tree b64466adbec1] [world c30dcdb9a4] (2026-12-03T00:03:54Z)
- (ac 1) `python3 plugin/tests/run.py test_trunk_red_capture -k planned_with_scope` → ✗ exit 1 · Ran 1 tests in 9.2s (1 jobs, 14 at a time; slowest: TrunkRedCapture 0s; cpu 6.7 s) / FAILED (1 classes: test_trunk_red_capture.TrunkRedCapture) (start tree + this task's tests) [ran] [tree b64466adbec1] [world c30dcdb9a4] (2026-12-03T00:04:30Z)
- (ac 1) `python3 plugin/tests/run.py test_trunk_red_capture -k planned_with_scope` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 14 at a time; slowest: TrunkRedCapture 0s; cpu 1.3 s) / OK [ran] [tree b64466adbec1] [world c30dcdb9a4] (2026-12-03T00:04:30Z)
- (ac 2) `python3 plugin/tests/run.py test_ship -k names_blocking_capture` → ✗ exit 1 · Ran 1 tests in 9.0s (1 jobs, 14 at a time; slowest: Ship 1s; cpu 6.9 s) / FAILED (1 classes: test_ship.Ship) (start tree + this task's tests) [ran] [tree b64466adbec1] [world c30dcdb9a4] (2026-12-03T00:04:46Z)
- (ac 2) `python3 plugin/tests/run.py test_ship -k names_blocking_capture` → exit 0 · Ran 1 tests in 2.8s (1 jobs, 14 at a time; slowest: Ship 1s; cpu 1.7 s) / OK [ran] [tree b64466adbec1] [world c30dcdb9a4] (2026-12-03T00:04:46Z)
- (step 1) `python3 plugin/tests/run.py test_trunk_red_capture test_ship -k names_blocking_capture -k planned_with_scope -k verify -k plan_gap -k refused_by_known -k malformed` → exit 0 · Ran 11 tests in 4.1s (8 jobs, 14 at a time; slowest: Bounds 2s, Ship.test_the_ships_full_suite_settles_the_pending_verify_behind_it 1s, Ship.test_names_blocking_capture_is_the_one_for_the_refused_class 1s; cpu 4.5 s) / OK [ran] [tree 666339b76a3a] [world c30dcdb9a4] (2026-12-03T00:22:41Z)
- (step 2) `python3 plugin/tests/run.py test_trunk_red_capture -k planned_with_scope` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 14 at a time; slowest: TrunkRedCapture 0s; cpu 1.4 s) / OK [ran] [tree 666339b76a3a] [world c30dcdb9a4] (2026-12-03T00:22:46Z)
- (step 3) `python3 plugin/tests/run.py test_ship -k names_blocking_capture` → exit 0 · Ran 2 tests in 2.3s (2 jobs, 14 at a time; slowest: Ship.test_a_ship_refused_by_known_trunk_reds_names_blocking_capture_in_next 1s, Ship.test_names_blocking_capture_is_the_one_for_the_refused_class 1s; cpu 2.3 s) / OK [ran] [tree 666339b76a3a] [world c30dcdb9a4] (2026-12-03T00:22:49Z)
- (audit intent) `reviewer read the diff against both criteria` → Fixed: the blocker named the oldest open capture, not the one on the refused class; captures now record trunk_red_classes and the blocker matches them (test_names_blocking_capture_is_the_one_for_the_refused_class). Both criteria verified. [tree 666339b76a3a] (2026-12-03T00:23:08Z)
- (audit adversary) `reviewer traced each write and each sink the diff reaches` → Scope is written straight onto the brief (documented at eco.trunk_red_plan, T-9305 note; not through the plan path). No new sink: the new code reaches no rmtree, reset or remove. Malformed map.json entries are read as empty, not fatal (test_a_malformed_map_entry_still_plans_the_capture). [tree 666339b76a3a] (2026-12-03T00:23:11Z)
- (audit edge) `reviewer read the failure paths` → Fixed: a malformed map.json link list no longer aborts the plan (test_a_malformed_map_entry_still_plans_the_capture). Unchanged: a missing created time shows age ? (created is always set by the filing). [tree 666339b76a3a] (2026-12-03T00:23:12Z)
- (audit operator) `reviewer read the hot path cost` → Fixed: the blocker no longer runs git on each next call (ship_waiting dropped: a red newest ship is the record); map.json is read once per plan. NUMBERS: none: the blocker reads the ledger tail only while a trunk-red FIX is open. Not fixed: criteria count per capture is unbounded (classes come from one red set). [tree 666339b76a3a] (2026-12-03T00:23:13Z)
- (ac 1) `python3 plugin/tests/run.py test_trunk_red_capture -k planned_with_scope` → ✗ exit 1 · Ran 1 tests in 7.4s (1 jobs, 14 at a time; slowest: TrunkRedCapture 0s; cpu 6.4 s) / FAILED (1 classes: test_trunk_red_capture.TrunkRedCapture) (start tree + this task's tests) [ran] [tree 666339b76a3a] [world c30dcdb9a4] (2026-12-03T00:23:28Z)
- (ac 1) `python3 plugin/tests/run.py test_trunk_red_capture -k planned_with_scope` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 14 at a time; slowest: TrunkRedCapture 0s; cpu 1.4 s) / OK [ran] [tree 666339b76a3a] [world c30dcdb9a4] (2026-12-03T00:23:28Z)
- (ac 2) `python3 plugin/tests/run.py test_ship -k names_blocking_capture` → ✗ exit 1 · Ran 2 tests in 12.1s (2 jobs, 14 at a time; slowest: Ship.test_names_blocking_capture_is_the_one_for_the_refused_class 1s, Ship.test_a_ship_refused_by_known_trunk_reds_names_blocking_capture_in_next 1s; cpu 7.5 s) / FAILED (2 classes: test_ship.Ship.test_a_ship_refused_by_known_trunk_reds_names_blocking_capture_in_next, test_ship.Ship.test_names_blocking_capture_is_the_one_for_the_refused_class) (start tree + this task's tests) [ran] [tree 666339b76a3a] [world c30dcdb9a4] (2026-12-03T00:23:53Z)
- (ac 2) `python3 plugin/tests/run.py test_ship -k names_blocking_capture` → exit 0 · Ran 2 tests in 5.4s (2 jobs, 14 at a time; slowest: Ship.test_a_ship_refused_by_known_trunk_reds_names_blocking_capture_in_next 2s, Ship.test_names_blocking_capture_is_the_one_for_the_refused_class 2s; cpu 2.5 s) / OK [ran] [tree 666339b76a3a] [world c30dcdb9a4] (2026-12-03T00:23:53Z)
- (ac 1) `python3 plugin/tests/run.py test_trunk_red_capture -k planned_with_scope` → exit 0 · reused: the same command passed on this tree and world at 2026-12-03T00:23:28Z [ran] [tree 666339b76a3a] [world c30dcdb9a4] (2026-12-03T00:24:37Z)
- (ac 2) `python3 plugin/tests/run.py test_ship -k names_blocking_capture` → exit 0 · reused: the same command passed on this tree and world at 2026-12-03T00:23:53Z [ran] [tree 666339b76a3a] [world c30dcdb9a4] (2026-12-03T00:24:37Z)
- (audit intent) `intent, adversary, edge, operator audits by one reviewer pass; findings fixed and re-proved red→green for both criteria` → blocker now names the capture on the refused class [tree 666339b76a3a] (2026-12-03T00:24:37Z)
- (audit edge) `intent, adversary, edge, operator audits by one reviewer pass; findings fixed and re-proved red→green for both criteria` → malformed map.json entries no longer abort the plan [tree 666339b76a3a] (2026-12-03T00:24:37Z)
- (audit operator) `intent, adversary, edge, operator audits by one reviewer pass; findings fixed and re-proved red→green for both criteria` → no git read per next call; map read once per plan [tree 666339b76a3a] (2026-12-03T00:24:37Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree c3699ebbdd78] (2026-12-03T00:36:43Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 44856403345a] (2026-12-03T00:38:11Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 44856403345a] (2026-12-03T00:38:11Z)
- (audit edge) `fm audit run (findings deferred to T-10271)` → ok [tree 44856403345a] (2026-12-03T00:38:12Z)
- (ac 1) `python3 plugin/tests/run.py test_trunk_red_capture -k planned_with_scope` → exit 0 · Ran 1 tests in 9.1s (1 jobs, 14 at a time; slowest: TrunkRedCapture 0s; cpu 6.9 s) / OK [ran] [tree 44856403345a59f9f92c43bd86125af4d6694cc0] [world c30dcdb9a4] (2026-12-03T00:40:23Z)
- (ac 2) `python3 plugin/tests/run.py test_ship -k names_blocking_capture` → exit 0 · Ran 2 tests in 3.5s (1 jobs, 14 at a time; slowest: Ship 2s; cpu 2.1 s) / OK [ran] [tree 44856403345a59f9f92c43bd86125af4d6694cc0] [world c30dcdb9a4] (2026-12-03T00:40:23Z)
- (step 1) `python3 plugin/tests/run.py test_trunk_red_capture` → exit 0 · Ran 0 tests in 6.4s (0 jobs, 14 at a time; slowest: ; cpu 5.1 s); 6 more green in the cache / OK [ran] [tree 85116afc358a] [world c30dcdb9a4] (2026-12-03T04:22:47Z)
- (step 2) `python3 plugin/tests/run.py test_trunk_red_capture -k planned_with_scope` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 14 at a time; slowest: TrunkRedCapture 0s; cpu 1.3 s) / OK [ran] [tree 85116afc358a] [world c30dcdb9a4] (2026-12-03T04:22:50Z)
- (step 3) `python3 plugin/tests/run.py test_ship -k names_blocking_capture` → exit 0 · Ran 2 tests in 2.6s (2 jobs, 14 at a time; slowest: Ship.test_a_ship_refused_by_known_trunk_reds_names_blocking_capture_in_next 1s, Ship.test_names_blocking_capture_is_the_one_for_the_refused_class 1s; cpu 2.2 s) / OK [ran] [tree 85116afc358a] [world c30dcdb9a4] (2026-12-03T04:22:54Z)
- `python3 plugin/tests/run.py test_serve -k HeldStartWaits` → ✗ exit 124 · not run class: test_serve.HeldStartWaits / run.py: stopped at its deadline (start tree + this task's tests) [ran] [tree 85116afc358a] [world c30dcdb9a4] (2026-12-03T04:24:39Z)
- `python3 plugin/tests/run.py test_serve -k HeldStartWaits` → exit 0 · Ran 1 tests in 36.0s (1 jobs, 14 at a time; slowest: HeldStartWaits 34s; cpu 2.7 s) / OK [ran] [tree 85116afc358a] [world c30dcdb9a4] (2026-12-03T04:24:39Z)
- (audit intent) `sampo:fm-reviewer pass on the diff` → Fixed: legacy captures T-10204/T-10217/T-10249 lacked trunk_red_classes, so the blocker never named them (blocker now matches the title; test_a_legacy_capture_filed_before_the_classes_were_kept_is_named_by_its_title). lanes.py:10662 unplanned writer switched to trunk_red_file. Captured: planning already-open legacy captures = T-10296. [tree f6477064f4e8] (2026-12-03T04:28:59Z)
- (audit adversary) `sampo:fm-reviewer pass on the diff` → Fixed: map.json links with .. or absolute paths are dropped (eco._trunk_red_links). Captured: a refused start removes only a lane the brief did not own before the call (T-10295). Destructive sinks in release.py cleared by the reviewer. [tree f6477064f4e8] (2026-12-03T04:29:00Z)
- (audit edge) `sampo:fm-reviewer pass on the diff` → Fixed: a created time ahead of the clock reads 0 h (eco.trunk_red_blocker). HeldStartWaits now asserts the refused task keeps no lane. [tree f6477064f4e8] (2026-12-03T04:29:01Z)
- (ac 1) `python3 plugin/tests/run.py test_trunk_red_capture -k planned_with_scope` → exit 0 · Ran 1 tests in 2.7s (1 jobs, 14 at a time; slowest: TrunkRedCapture 0s; cpu 1.4 s) / OK [ran] [tree f6477064f4e8562af71cfd80c62b0e20930d1ca9] [world c30dcdb9a4] (2026-12-03T04:31:00Z)
- (ac 2) `python3 plugin/tests/run.py test_ship -k names_blocking_capture` → exit 0 · Ran 2 tests in 5.3s (2 jobs, 14 at a time; slowest: Ship.test_names_blocking_capture_is_the_one_for_the_refused_class 1s, Ship.test_a_ship_refused_by_known_trunk_reds_names_blocking_capture_in_next 1s; cpu 2.5 s) / OK [ran] [tree f6477064f4e8562af71cfd80c62b0e20930d1ca9] [world c30dcdb9a4] (2026-12-03T04:31:00Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree f6477064f4e8] (2026-12-03T04:34:32Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree f6477064f4e8] (2026-12-03T04:34:33Z)
- (audit adversary) `fm audit run (findings deferred to T-10297)` → ok [tree f6477064f4e8] (2026-12-03T04:34:34Z)
- (audit intent) `fm audit run (cached verdict)` → ok [tree f6477064f4e8] (2026-12-03T04:35:40Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree f6477064f4e8] (2026-12-03T04:35:41Z)
- (audit adversary) `fm audit run (findings deferred to T-10297)` → ok [tree f6477064f4e8] (2026-12-03T04:35:42Z)
- (ac 1) `python3 plugin/tests/run.py test_trunk_red_capture -k planned_with_scope` → exit 0 · Ran 1 tests in 11.7s (1 jobs, 14 at a time; slowest: TrunkRedCapture 1s; cpu 2.7 s) / OK [ran] [tree a0735ad14d4eca3e41ee149c6a1c07b681ba3ea4] [world c30dcdb9a4] (2026-12-03T05:01:45Z)
- (ac 2) `python3 plugin/tests/run.py test_ship -k names_blocking_capture` → exit 0 · Ran 2 tests in 8.3s (2 jobs, 14 at a time; slowest: Ship.test_names_blocking_capture_is_the_one_for_the_refused_class 3s, Ship.test_a_ship_refused_by_known_trunk_reds_names_blocking_capture_in_next 3s; cpu 4.4 s) / OK [ran] [tree a0735ad14d4eca3e41ee149c6a1c07b681ba3ea4] [world c30dcdb9a4] (2026-12-03T05:01:45Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a0735ad14d4e] (2026-12-03T05:08:06Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree a0735ad14d4e] (2026-12-03T05:08:06Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree a0735ad14d4e] (2026-12-03T05:08:07Z)
- (audit intent) `fm audit run (cached verdict)` → ok [tree a0735ad14d4e] (2026-12-03T05:08:07Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree a0735ad14d4e] (2026-12-03T05:08:09Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree a0735ad14d4e] (2026-12-03T05:08:10Z)
## Log
- 2026-12-02T23:18:53Z created
- 2026-12-02T23:19:17Z planning pass: wrote interpretation, approach from one model call
- 2026-12-02T23:19:24Z planning pass: scope plugin/lib/sampo/blocked.py, plugin/tests/test_blocked_review.py, plugin/tests/test_blocked_soon.py
- 2026-12-02T23:35:21Z lane: ~/.claude/foreman.lanes/T-10254 on foreman/T-10254
- 2026-12-02T23:35:25Z focused
- 2026-12-02T23:35:25Z predicted from its closes: 52 min, 1 attempt(s)
- 2026-12-02T23:36:00Z focused
- 2026-12-02T23:38:35Z set scope=['plugin/lib/sampo/blocked.py', 'plugin/tests/test_blocked_review.py', 'plugin/tests/test_blocked_soon.py', 'plugin/tests/test_trunk_red_capture.py', 'plugin/tests/test_ship.py', 'plugin/lib/sampo/eco.py', 'plugin/lib/sampo/train.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/release.py']
- 2026-12-02T23:38:38Z scope widened: the planning pass's scope (blocked.py, blocked review tests) is the block review, not the trunk-red capture path; the capture is eco.capture_once via train._trunk_red_capture and lanes._pm_trunk_red, the ship blocker is core.next_for and release._prior_red
- 2026-12-03T00:26:19Z done
- 2026-12-03T00:27:41Z committed 73b5b33078 (7 files)
- 2026-12-03T00:40:07Z fm run: its session returned; the lane pilot reviews it
- 2026-12-03T02:25:21Z left out of a merge train: its merge turns the repo-shape classes red (test_serve.HeldStartWaits)
- 2026-12-03T02:25:24Z land: parked: its merge turns the repo-shape classes red (test_serve.HeldStartWaits)
- 2026-12-03T04:04:43Z set scope=['plugin/lib/sampo/blocked.py', 'plugin/tests/test_blocked_review.py', 'plugin/tests/test_blocked_soon.py', 'plugin/tests/test_trunk_red_capture.py', 'plugin/tests/test_ship.py', 'plugin/lib/sampo/eco.py', 'plugin/lib/sampo/train.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/release.py', 'plugin/lib/sampo/serve.py', 'plugin/tests/test_serve.py']
- 2026-12-03T04:04:44Z scope widened: serve.py holds the pool start that test_serve.HeldStartWaits drives (the red after merge); the held start's lane is removed, not orphaned
- 2026-12-03T04:30:08Z done
- 2026-12-03T04:30:46Z fm run: its session returned; the lane pilot reviews it
- 2026-12-03T04:58:28Z land: parked: conflicts with foreman/build: plugin/lib/sampo/serve.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-12-03T05:01:20Z lane pilot: a headless agent resolved the merge conflict; it returns to the review
- 2026-12-03T05:12:35Z land: parked: its change lands in CHANGELOG.md::* (task T-8420 (session e43fecc5)), plugin/lib/sampo/serve.py::_run_pool (task T-10308 (session 3438188b)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-03T05:20:39Z land: parked: its change lands in plugin/lib/sampo/serve.py::_run_pool (task T-10308 (session 3438188b)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-03T06:30:07Z merged foreman/T-10254 in merge train
- 2026-12-03T06:30:25Z lane removed: ~/.claude/foreman.lanes/T-10254
- 2026-12-03T17:47:52Z includes T-10296: Open trunk-red captures filed before this change (T-10204, T-10217, T-10249 class) stay…
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-9049 [FIX M, blocked, 9 steps] Bottlenecks round 2: union-file leases, merged-not-done closes, L briefs, andon brief check, trunk-red auto-fixer, ando… — lesson: A rat…
- T-8403 [FIX M, blocked, 8 steps] Batch: Repeated failure: another land running; A parked pipeline fix (it changes the p…; Sampo lane recover leaves meta… — lesson: a loc…
- T-6764 [FIX M, blocked, 8 steps] Batch: A land that parks a lane records only l…; Lane checks end 'cut off twice' under s…; Sampo check --affected ends … — lesson: A par…
- decision 2026-11-30: Non-module class names (no plugin/tests/<module>.py) hold all merges; red records still block all merges
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
test_serve.HeldStartWaits asserted only the start count, so the orphaned lane passed unnoticed until its wait ran past the deadline; now it also asserts the task keeps no lane
## Lessons
- A gate that files a FIX must file it planned: the runner takes only planned tasks, so an unplanned capture sat unscoped for days and blocked the push it was for
- A lane name on a brief hides the task from the pool (core.held_elsewhere): a refused start must not leave one behind
## Plan gaps
- failed first: step 2 Fill scope and per-class verify at capture time
- failed first: step 3 sampo next names the ship blocker
## Files touched
- plugin/tests/test_trunk_red_capture.py
- plugin/tests/test_ship.py
- plugin/lib/sampo/eco.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/train.py
- plugin/lib/sampo/lanes.py
- CHANGELOG.md
- plugin/tests/test_serve.py
- plugin/lib/sampo/serve.py
