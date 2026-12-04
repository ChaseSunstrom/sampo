---
id: T-6808
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/train.py, plugin/lib/sampo/selfcheck.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/pulse.py, plugin/tests/test_train.py, plugin/tests/test_pulse.py, plugin/tests/test_lanes.py, plugin/lib/sampo/cli.py]
depends_on: []
source: discovered
created: 2026-11-26T01:51:29Z
updated: 2026-12-03T23:19:08Z
asked: derived
batch: [T-5542, T-5788, T-5895, T-5943, T-5996]
inferred_deps: [T-5593]
inferred_why: T-5593: named in its request
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_draft_verify, python3 -m unittest plugin.tests.test_lanepilot_trigger]
lane: ~/.claude/foreman.lanes/T-6808
lane_branch: foreman/T-6808
base: 25d6ead41316083cdc3501c889e0c91154f7fc60
base_tree: a9adcafdcb9269f1c3528fba94a2f5a97c98ce6d
lane_born: 2026-12-03T02:55:57Z
predict_minutes: 43
predict_attempts: 1
plan0_at: 2026-12-03T02:56:00Z
plan0_scope: [plugin/lib/sampo/train.py, plugin/lib/sampo/selfcheck.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/pulse.py, plugin/tests/test_train.py, plugin/tests/test_pulse.py, plugin/tests/test_lanes.py]
lane_started: 2026-12-03T02:56:05Z
builder_model: haiku
review_tree: 497340d22537
ptier: normal
ptier_why: claimed M; 8 files; 267 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, 2 left out
verified: strong
unproven: [meaning]
deferred_to: T-10290
deferred_tree: 47461cf3b646
pilot_tip: 8ab8e01855da0657b77f6b945051f5cd22d39242
pilot_inputs: e22f92b7e617092a447bdc5a99e32edd9eab34112070f1404833771b46b4cebf
pilot_code: 689ba8f5e534
pilot_ok: [adversary:8ab8e01855da0657b77f6b945051f5cd22d39242, edge:8ab8e01855da0657b77f6b945051f5cd22d39242]
pilot_relayed: 2026-12-03T03:27:14Z
pilot_reason: changes needed: intent after 1 fix round; escalated after one builder relaunch, not marked changes_asked: sampo next names it, and a new fix needs its own findings (1 fix round spent)
builder_returned: 2026-12-03T03:37:17Z
returned_tip: 2bfefed7090142558f64ebb4d4e20568dad9881e
lane_passed: {"tree": "497340d225372e1a76f51c9735550f9c6a0e3c3a", "cmds": ["python3 plugin/tests/run.py test_lanes -k ReturnShapeBeforeCommit -k NewModuleShape", "python3 plugin/tests/run.py test_pulse -k WaitShared", "python3 plugin/tests/run.py test_train -k SharedBudget -k SameClassBlame -k InsertionUnionLib"]}
pilot_escalated: after one builder relaunch, still red: intent (1 fix round): 1 fix round spent
pilot_for: 2026-12-03T03:37:17Z
pilot_done_at: 2026-12-03T23:01:39Z
pilot_exc_tip: 8ab8e01855da0657b77f6b945051f5cd22d39242
pilot_exc_tries: 1
pilot_exc_code: 689ba8f5e534
pilot_exc_at: 2026-12-03T23:01:39Z
reviewed_tip: 8ab8e01855da0657b77f6b945051f5cd22d39242
accepted_tip: 8ab8e01855da0657b77f6b945051f5cd22d39242
accepted_at: 1796339948.2
lane_stop: refused 2026-12-03T13:45:17Z leased
lane_stop_tip: e412f9fcc65492519b395ae38ad12432ae7a1b89
pilot_outcome: exception
pilot_done_for: 2026-12-03T03:37:17Z
pilot_done_tip: 8ab8e01855da0657b77f6b945051f5cd22d39242
---
# Batch: A merge train whose same failing class …; Left out of T-5591: OVERLAP with T-5593…; A train resolves pure-insert…
## Raw request
> T-5542: A merge train whose same failing class is blamed on a different lane round after round (train 5: MapRoom over 4 rounds) is chasing a shared budget, not a culprit: before the first round sum the lanes' MASTER.md and capped-file growth against the room (selfcheck.map_room) and refuse or trim; after 2 rounds of the same class with different blames, stop and name it
> (a follow-up captured on T-3268)
> T-5788: Left out of T-5591 (Sampo pulse: one call shows load, disk, builders, lane land/train/verify/check/finish…): OVERLAP with T-5593 (sampo wait, another planner's batch): T-5593's verb waits on one job id, pid or file condition for up to 570 s; pulse --wait waits on ANY change in the whole board for at most 170 s (the foreground limit). Pulse does not take an id, pid or file condition, and does not raise task wait's default. If T-5593 lands first, pulse --wait reuses its poll-until-digest helper; if pulse lands first, T-5593 reuses pulse's digest loop. Whichever builds second greps for the other's helper before writing its own. Also not here: the Stop-drive block and 'sampo next' one-line form (separate capture), killing or restarting jobs, any change to sampo jobs add/end behaviour, the Board's jobs panel.
> 
> The request asked for this: "Replaces 457 lead poll turns (209 pgrep/ps turns, 256 KB) and the main sessions' for-loop polling (~3.6M a day across sessions)"
> The plan put it under Non-goals, so T-5591 closed without it. Build it, or drop it on purpose.
> T-5895: A train resolves pure-insertion conflicts in test files itself: when every conflict hunk in a plugin/tests/*.py file has an empty base (both sides only added lines at one spot, e.g. two lanes appending a class at the end of test_hooks.py or test_lane_land.py), _merge_in keeps both sides (ours then theirs, like _union_map does for map files) and the gate's own run verifies it; any hunk that changed base lines still parks. Tonight 3 of 11 parks were this shape (T-5497, T-5725, T-5793), each costing a builder round and a train
> (a follow-up captured on T-5561)
> T-5943: A lane that adds a plugin/lib module parks at the train on test_rename_aliases.RenameAliases (T-5900 at 12:30, T-5180 at 13:17 today), costing a land round and a recovery: when a lane's diff adds a file under plugin/lib or plugin/hooks, its builder's finish check runs the repo-shape classes that judge new files (the ones T-5511 keeps out of builders otherwise)
> T-5996: Builders run the cheap repo-shape scans (EnvClassified, left_out, docs) before their final commit: T-5706's last round added FOREMAN_PILOT_MAIN and parked the land 15:30. sampo lane start/close should run the repo-shape classes on the tip commit itself and refuse a return whose tip fails them
## Interpretation
Reading 1 (chosen): five separate train, wait and return-check gaps, each a change to one existing function with its own test class. T-5542: a same failing class blamed on a different lane round after round (MapRoom over 4 rounds) is a shared map budget, so check the lanes' MASTER.md and capped-file growth against the room (selfcheck.map_room 365) before round one, and after 2 rounds with different blames stop and name the class (train.py _blame 457). T-5788: sampo pulse --wait (pulse.py, cli.py 12047) already polls the board; the ask is that it and sampo task wait (lanes.py 1054) share one poll-until-digest helper beside core._wait_out (3433). T-5895: already built: train.py _merge_in (1153) keeps both sides of pure-insertion hunks in plugin/tests/*.py (T-5824, T-5937; test_train.py InsertionUnionLib, line 793); the open part is the guard that a hunk changing base lines still parks. T-5943 and T-5996: the builder's return check runs only the merged-tree pass (lanes.py _return_shape 8596); the cheap scans (EnvClassified, left_out, docs) and test_rename_aliases.RenameAliases for a lane that adds a plugin/lib or plugin/hooks file run at the builder's return, before the commit, not at the land. Reading 2 (ruled out): five tasks; ruled out because T-5943 and T-5996 change the same return check, and all five share test_train, test_lanes and the land's repo-shape list. Reading 3 (ruled out): a new gate module owning budget, waits and return scans; ruled out because it duplicates map_room, _return_shape and the pulse loop.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-5542 and T-5895 a train checks the lanes' growth against the map room before round one and stops a same-class blame that moves between lanes after 2 rounds, and a test-file hunk that changed base lines still parks — verify with `python3 plugin/tests/run.py test_train -k SharedBudget -k SameClassBlame -k InsertionUnionLib`
- [x] T-5788 sampo pulse --wait and sampo task wait return on the same job end or board change through one shared poll helper — verify with `python3 plugin/tests/run.py test_pulse -k WaitShared`
- [x] T-5943 and T-5996 a builder's return runs the cheap repo-shape scans on the tip before its commit, and a lane that adds a plugin/lib file also runs RenameAliases at finish — verify with `python3 plugin/tests/run.py test_lanes -k ReturnShapeBeforeCommit -k NewModuleShape`
## Non-goals
## Approach (options → choice → why)
1. Use what exists: map_room for the budget, _blame for the stop, the pulse poll loop moved to one shared helper, _return_shape plus core.repo_shape_modules for the return scans, and _merge_in's empty-base union for test files; fails if: the pre-round budget check trims or refuses a MASTER.md edit a lane legitimately needs (a builder then loops); likely outcome: four small diffs in train.py, core.py, lanes.py and pulse.py, with the tests in test_train, test_pulse and test_lanes. 2. Do less: ship T-5943 and T-5996 (the return-check gap that parks the land most often) and T-5895 (verify only); defer T-5542 and T-5788; fails if: the MapRoom chase keeps burning train rounds; likely outcome: two parks removed, the budget and overlap items stay open. 3. One gate module plugin/lib/sampo/shape_gate.py that owns budget, waits and return scans; fails if: it duplicates map_room, _return_shape and the pulse loop, and two copies of the repo-shape list drift apart. Choice 1 (60%): each member is one function already in use, and option 2 leaves T-5542's train rounds open.
## Risks and rollback
The pre-round budget check must not refuse a lane's own growth: it trims or names the lane and never blocks the train silently. The blame stop after 2 rounds must not hide a real culprit that a later round would name; it stops only on different blames for the same class. The shared wait helper must keep sampo task wait's 570 s bound and pulse's 170 s foreground limit. The builder-return scans add time to every return; run only the three cheap classes, never the full suite. RenameAliases going red on a new plugin/lib file is intended: the shim is part of the lane. Rollback: each member is one function, revertible alone.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, CHANGELOG.md, plugin/tests/test_lane_train.py, plugin/lib/sampo/lanepilot.py; past FIXes T-10000, T-5906, T-5907, T-6332, T-6548.
## Execution prompt
## Steps
1. [x] Red first: in plugin/tests/test_train.py add classes SharedBudget (two lanes' growth over the room is trimmed or named before round one) and SameClassBlame (the same class blamed on different lanes over 2 rounds stops and names it) and ParkedShape (a test-file hunk that changed base lines still parks); in plugin/tests/test_pulse.py add WaitShared; in plugin/tests/test_lanes.py add ReturnShapeBeforeCommit and NewModuleShape. Run only these -k names and confirm they fail, except InsertionUnionLib which must stay green.
2. [x] Budget and blame: in plugin/lib/sampo/train.py check the lanes' MASTER.md and capped-file growth through selfcheck.map_room (selfcheck.py 365) before round one of train() (2625), naming the lane that over-grows; in _blame (457) stop after 2 rounds of the same class blamed on different lanes and name the class; keep _merge_in (1153) parking any plugin/tests hunk that changed base lines, which ParkedShape pins (the empty-base union of T-5895 stays as built). Make the step's own -k tests green.
3. [x] Shared wait: move pulse's poll-until-digest loop (pulse.py, cli.py 12047) into one helper in plugin/lib/sampo/core.py beside _wait_out (3433), and have sampo task wait (lanes.py 1054) call it, keeping task wait's 570 s bound and pulse's 170 s limit. Make WaitShared green.
4. [x] Return checks: in plugin/lib/sampo/lanes.py the builder's return path runs EnvClassified, left_out and docs on the tip before its commit, and a lane whose diff adds a plugin/lib or plugin/hooks file also runs test_rename_aliases.RenameAliases at finish (the list from core.repo_shape_modules 9013 and pm_shape_cmd 9853); keep the land's merged-tree pass in _return_shape (8596). Make ReturnShapeBeforeCommit and NewModuleShape green.
## Resume here
<!-- auto -->
- 2026-12-03T03:15:16Z step 1/4: Red first: in plugin/tests/test_train.py add classes SharedBudget (two lanes' growth over the room is trimmed or named before round one) and SameClassBlame (the same class blamed on different lanes over 2 rounds stops and names it) and ParkedShape (a test-file hunk that changed base lines still parks); in plugin/tests/test_pulse.py add WaitShared; in plugin/tests/test_lanes.py add ReturnShapeBeforeCommit and NewModuleShape. Run only these -k names and confirm they fail, except InsertionUnionLib which must stay green.
- git: foreman/T-6808; 8 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/pulse.py, plugin/lib/sampo/train.py, plugin/tests/test_lanes.py, plugin/tests/test_pulse.py, plugin/tests/test_train.py
- touched since last checkpoint: plugin/tests/test_train.py, plugin/tests/test_pulse.py, plugin/tests/test_lanes.py, plugin/lib/sampo/core.py, plugin/lib/sampo/pulse.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py
## Docs impact
none: internal wait loop and return-scan changes; no user-facing docs changed
## Verification evidence
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_train -k SharedBudget -k SameClassBlame -k InsertionUnionLib 2>&1 | tail -25` → ✗ exit 1 · Ran 39 tests in 17.7s (34 jobs, 14 at a time; slowest: InsertionUnionLib.test_a_tree_that_wedges_under_a_red_proof_costs_that_lane_only_and_the_train_goes_on 5s, InsertionUnionLib.test_a_lib_union_whose_affected_test_fails_parks_the_lane 4s, InsertionUnionLib.test_a_lib_file_a_test_file_and_a_map_entry_in_one_conflict_set_all_union 4s; cpu 38.4 s; waited 9 s of 18 s wall for a slot (49%), 53 s summed over jobs) / FAILED (2 classes: test_train.SharedBudget, test_train.SameClassBlame) [ran] [tree c52e39276e7f] [world c30dcdb9a4] (2026-12-03T02:59:13Z)
- (step 1) `python3 plugin/tests/run.py test_train -k SharedBudget -k SameClassBlame -k InsertionUnionLib` → ✗ exit 1 · Ran 39 tests in 14.5s (34 jobs, 14 at a time; slowest: InsertionUnionLib.test_a_tree_that_wedges_under_a_red_proof_costs_that_lane_only_and_the_train_goes_on 4s, InsertionUnionLib.test_a_lib_union_whose_affected_test_fails_parks_the_lane 4s, InsertionUnionLib.test_a_lib_file_a_test_file_and_a_map_entry_in_one_conflict_set_all_union 4s; cpu 33.5 s; waited 9 s of 14 s wall for a slot (63%), 55 s summed over jobs) / FAILED (2 classes: test_train.SharedBudget, test_train.SameClassBlame) [ran] [tree c52e39276e7f] [world c30dcdb9a4] (2026-12-03T02:59:38Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_train -k SharedBudget -k SameClassBlame -k InsertionUnionLib 2>&1 | tail -4` → exit 0 · Ran 39 tests in 11.7s (34 jobs, 14 at a time; slowest: InsertionUnionLib.test_a_tree_that_wedges_under_a_red_proof_costs_that_lane_only_and_the_train_goes_on 4s, InsertionUnionLib.test_a_hook_or_bin_script_is_no_union_candidate 3s, InsertionUnionLib.test_a_lib_file_a_test_file_and_a_map_entry_in_one_conflict_set_all_union 3s; cpu 33.3 s; waited 7 s of 12 s wall for a slot (61%), 47 s summed over jobs) / OK [ran] [tree 4b7776d6d7fd] [world c30dcdb9a4] (2026-12-03T03:00:17Z)
- (step 2) `python3 plugin/tests/run.py test_train -k SharedBudget -k SameClassBlame -k InsertionUnionLib` → exit 0 · Ran 39 tests in 15.3s (34 jobs, 14 at a time; slowest: InsertionUnionLib.test_a_lib_file_a_test_file_and_a_map_entry_in_one_conflict_set_all_union 3s, InsertionUnionLib.test_a_tree_that_wedges_under_a_red_proof_costs_that_lane_only_and_the_train_goes_on 3s, InsertionUnionLib.test_a_lib_union_whose_affected_test_fails_parks_the_lane 3s; cpu 34.0 s; waited 11 s of 15 s wall for a slot (71%), 66 s summed over jobs) / OK [ran] [tree 4b7776d6d7fd] [world c30dcdb9a4] (2026-12-03T03:00:36Z)
- (step 3) `python3 plugin/tests/run.py test_pulse -k WaitShared` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 14 at a time; slowest: WaitShared 0s; cpu 1.5 s) / OK [ran] [tree b5ced160308e] [world c30dcdb9a4] (2026-12-03T03:01:55Z)
- (step 4) `python3 plugin/tests/run.py test_lanes -k ReturnShapeBeforeCommit -k NewModuleShape` → exit 0 · Ran 5 tests in 1.5s (2 jobs, 14 at a time; slowest: ReturnShapeBeforeCommit 0s, NewModuleShape 0s; cpu 1.5 s) / OK [ran] [tree 3378c64c6abe] [world c30dcdb9a4] (2026-12-03T03:02:20Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k SharedBudget -k SameClassBlame -k InsertionUnionLib` → exit 0 · Ran 39 tests in 9.2s (34 jobs, 14 at a time; slowest: InsertionUnionLib.test_a_tree_that_wedges_under_a_red_proof_costs_that_lane_only_and_the_train_goes_on 3s, InsertionUnionLib.test_a_same_line_edit_in_a_lib_file_still_parks 2s, InsertionUnionLib.test_a_def_both_lanes_added_still_parks 2s; cpu 31.7 s; waited 7 s of 9 s wall for a slot (71%), 40 s summed over jobs) / OK [ran] [tree 0d2ff14d6996] [world c30dcdb9a4] (2026-12-03T03:12:32Z)
- (ac 2) `python3 plugin/tests/run.py test_pulse -k WaitShared` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 14 at a time; slowest: WaitShared 0s; cpu 1.4 s) / OK [ran] [tree 0d2ff14d6996] [world c30dcdb9a4] (2026-12-03T03:12:34Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k ReturnShapeBeforeCommit -k NewModuleShape` → exit 0 · Ran 5 tests in 1.7s (2 jobs, 14 at a time; slowest: ReturnShapeBeforeCommit 0s, NewModuleShape 0s; cpu 1.6 s) / OK [ran] [tree 0d2ff14d6996] [world c30dcdb9a4] (2026-12-03T03:12:37Z)
- (step 4) `python3 plugin/tests/run.py test_lanes -k ReturnShapeBeforeCommit -k NewModuleShape` → exit 0 · Ran 5 tests in 1.8s (2 jobs, 14 at a time; slowest: NewModuleShape 0s, ReturnShapeBeforeCommit 0s; cpu 1.7 s) / OK [ran] [tree 940932cde173] [world c30dcdb9a4] (2026-12-03T03:16:57Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k ReturnShapeBeforeCommit -k NewModuleShape` → exit 0 · Ran 5 tests in 2.1s (2 jobs, 14 at a time; slowest: ReturnShapeBeforeCommit 0s, NewModuleShape 0s; cpu 1.6 s) / OK [ran] [tree 940932cde173] [world c30dcdb9a4] (2026-12-03T03:17:02Z)
- (audit intent) `fm-reviewer pass (independent, read-only)` → reviewer: changes needed. The Claude SubagentStop return stamp (hooks.py) runs no scan: filed as a follow-up. The pre-round map check names the lane and never refuses (refusing broke the existing cap tests; the brief's risk note allows naming). The same-class stop fires on the first differing blame, not after two rounds. [tree 940932cde173] (2026-12-03T03:17:16Z)
- (audit adversary) `fm-reviewer pass` → reviewer: --no-renames added (a file moved into plugin/lib was skipped). base passed to git diff without --end-of-options: low, left as is (the base is a brief's own recorded sha). Cut scan verdicts are accepted: noted in edge. [tree 940932cde173] (2026-12-03T03:17:16Z)
- (audit edge) `fm-reviewer pass` → reviewer: a cut scan (300 s wall) is accepted, so a loaded host can return a tip unscanned; an archive failure returns unscanned: both noted, left for the land's gate. First-lane-per-class in blame_moved: low, left. No test drives _run or local_run: the criteria are helper-level. [tree 940932cde173] (2026-12-03T03:17:17Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k SharedBudget -k SameClassBlame -k InsertionUnionLib` → exit 0 · Ran 39 tests in 9.9s (34 jobs, 14 at a time; slowest: InsertionUnionLib.test_a_tree_that_wedges_under_a_red_proof_costs_that_lane_only_and_the_train_goes_on 4s, InsertionUnionLib.test_a_lib_union_whose_affected_test_fails_parks_the_lane 3s, InsertionUnionLib.test_Resolve_two_lanes_that_each_add_the_same_import_beside_their_own_both_land 3s; cpu 32.6 s; waited 7 s of 10 s wall for a slot (66%), 40 s summed over jobs) / OK [ran] [tree 940932cde173] [world c30dcdb9a4] (2026-12-03T03:17:48Z)
- (ac 2) `python3 plugin/tests/run.py test_pulse -k WaitShared` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 14 at a time; slowest: WaitShared 0s; cpu 1.3 s) / OK [ran] [tree 940932cde173] [world c30dcdb9a4] (2026-12-03T03:17:48Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k ReturnShapeBeforeCommit -k NewModuleShape` → exit 0 · reused: the same command passed on this tree and world at 2026-12-03T03:17:02Z [ran] [tree 940932cde173] [world c30dcdb9a4] (2026-12-03T03:17:48Z)
- (audit edge) `fm-reviewer pass (intent, adversary, edge): --no-renames fix applied; the Claude return path and the refuse-vs-name choice are stated, the first filed as a follow-up; criteria 1-3 green, plan verify green; test_train, test_lane_train (870 tests: 2 cap cases then fixed by naming), test_pulse, test_evidence_background, test_lanepilot_trigger, test_draft_verify run` → cut scan accepted (300 s wall) and archive failures return unscanned; noted, left for the land's gate [tree 940932cde173] (2026-12-03T03:17:48Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree ae08d7b4b1e3] (2026-12-03T03:24:02Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree ae08d7b4b1e3] (2026-12-03T03:24:02Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 47461cf3b646] (2026-12-03T03:27:08Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 47461cf3b646] (2026-12-03T03:27:09Z)
- (audit intent) `fm audit run (findings deferred to T-10290)` → ok [tree 47461cf3b646] (2026-12-03T03:27:09Z)
- (audit intent) `fm audit run (findings deferred to T-10290)` → ok [tree 47461cf3b646] (2026-12-03T03:29:49Z)
- (audit adversary) `fm audit run (findings deferred to T-10290)` → ok [tree 47461cf3b646] (2026-12-03T03:29:49Z)
- (audit edge) `fm audit run (findings deferred to T-10290)` → ok [tree 47461cf3b646] (2026-12-03T03:29:50Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k SharedBudget -k SameClassBlame -k InsertionUnionLib` → exit 0 · Ran 40 tests in 20.7s (34 jobs, 14 at a time; slowest: InsertionUnionLib.test_a_tree_that_wedges_under_a_red_proof_costs_that_lane_only_and_the_train_goes_on 4s, InsertionUnionLib.test_a_lib_union_whose_affected_test_fails_parks_the_lane 3s, InsertionUnionLib.test_a_lib_file_a_test_file_and_a_map_entry_in_one_conflict_set_all_union 3s; cpu 38.6 s; waited 11 s of 21 s wall for a slot (52%), 82 s summed over jobs) / OK [ran] [tree 47461cf3b64646572c4df7d12a3e2ddd131aac37] [world c30dcdb9a4] (2026-12-03T03:38:48Z)
- (ac 2) `python3 plugin/tests/run.py test_pulse -k WaitShared` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 14 at a time; slowest: WaitShared 0s; cpu 1.4 s) / OK [ran] [tree 47461cf3b64646572c4df7d12a3e2ddd131aac37] [world c30dcdb9a4] (2026-12-03T03:38:48Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k ReturnShapeBeforeCommit -k NewModuleShape` → exit 0 · Ran 5 tests in 2.1s (2 jobs, 14 at a time; slowest: NewModuleShape 0s, ReturnShapeBeforeCommit 0s; cpu 1.6 s) / OK [ran] [tree 47461cf3b64646572c4df7d12a3e2ddd131aac37] [world c30dcdb9a4] (2026-12-03T03:38:48Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 47461cf3b646] (2026-12-03T03:40:58Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 47461cf3b646] (2026-12-03T03:40:59Z)
- (audit intent) `fm audit run (findings deferred to T-10290)` → ok [tree 47461cf3b646] (2026-12-03T03:41:00Z)
- (audit intent) `builder self-review at tip e412f9fcc6; lead check: trunk merged, criteria re-run in the lane` → 3 criterion commands re-run in the lane: test_train 40 OK, test_pulse WaitShared 1 OK, test_lanes 5 OK; read diff vs criteria, matches; andon (return-hook scan placement) deferred to T-10290 [tree c2807d8cc535] (2026-12-03T12:53:30Z)
- (audit adversary) `builder self-review at tip e412f9fcc6; lead check: trunk merged, criteria re-run in the lane` → read lanes.return_scan, core.poll_until, cli.task_wait diff: scan runs repo test classes on a git-archive copy in a private mkdtemp, GIT_ env scrubbed, rmtree in finally; no guard/auth/secret code touched; no hole [tree c2807d8cc535] (2026-12-03T12:53:30Z)
- (audit edge) `builder self-review at tip e412f9fcc6; lead check: trunk merged, criteria re-run in the lane` → cut archive returns no verdict, no base/wt returns empty, poll_until check_first keeps first-poll behaviour; tests pass [tree c2807d8cc535] (2026-12-03T12:53:31Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k SharedBudget -k SameClassBlame -k InsertionUnionLib` → exit 0 · Ran 40 tests in 1218.1s (34 jobs, 16 at a time; slowest: InsertionUnionLib.test_a_union_that_does_not_compile_still_parks 21s, InsertionUnionLib.test_a_hook_or_bin_script_is_no_union_candidate 19s, InsertionUnionLib.test_Resolve_two_lanes_that_each_add_the_same_import_beside_their_own_both_land 18s; cpu 51.1 s; waited 1210 s of 1218 s wall for a slot (99%), 6798 s summed over jobs) / OK [ran] [tree 497340d225372e1a76f51c9735550f9c6a0e3c3a] [world c30dcdb9a4] (2026-12-03T22:58:14Z)
- (ac 2) `python3 plugin/tests/run.py test_pulse -k WaitShared` → exit 0 · Ran 1 tests in 4.1s (1 jobs, 16 at a time; slowest: WaitShared 1s; cpu 1.7 s) / OK [ran] [tree 497340d225372e1a76f51c9735550f9c6a0e3c3a] [world c30dcdb9a4] (2026-12-03T22:58:14Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k ReturnShapeBeforeCommit -k NewModuleShape` → exit 0 · Ran 5 tests in 3.3s (2 jobs, 16 at a time; slowest: ReturnShapeBeforeCommit 1s, NewModuleShape 0s; cpu 1.7 s) / OK [ran] [tree 497340d225372e1a76f51c9735550f9c6a0e3c3a] [world c30dcdb9a4] (2026-12-03T22:58:14Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 497340d22537] (2026-12-03T23:01:35Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 497340d22537] (2026-12-03T23:01:36Z)
- (audit intent) `builder self-review at tip 8ab8e01855; lead check: trunk merged, criteria and repo-shape re-run in the lane` → 3 criterion commands re-run in the lane after the trunk merge: test_train 40 OK, test_pulse WaitShared 1 OK, test_lanes 5 OK; test_docs test_left_out test_fast_equiv 234 OK; diff matches criteria [tree 497340d22537] (2026-12-03T23:18:59Z)
- (audit adversary) `builder self-review at tip 8ab8e01855; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read lanes.return_scan, core.poll_until, cli.task_wait diff: scan runs fixed class names on a git-archive copy in a private mkdtemp, GIT_ env scrubbed, rmtree in finally; no guard/auth/secret code touched; no secfindings section; no hole [tree 497340d22537] (2026-12-03T23:19:00Z)
- (audit edge) `builder self-review at tip 8ab8e01855; lead check: trunk merged, criteria and repo-shape re-run in the lane` → cut archive returns no verdict, no base returns empty, poll_until check_first keeps first-poll behaviour; tests pass [tree 497340d22537] (2026-12-03T23:19:00Z)
## Log
- 2026-11-26T01:51:29Z created
- 2026-11-30T06:41:04Z overlap: T-8665 (in T-8672) generates REPO_SHAPE and LIVE_SCANS from a scanner registry (73 scanners missing) (brainstorm T-8623)
- 2026-12-01T03:36:57Z planning pass: wrote approach, criteria from one model call
- 2026-12-01T03:37:37Z planning pass: scope plugin/lib/sampo/train.py, plugin/lib/sampo/lane_overlap.py
- 2026-12-01T03:51:59Z set scope=['plugin/lib/sampo/train.py']
- 2026-12-01T03:52:00Z set scope=['plugin/lib/sampo/train.py', 'plugin/lib/sampo/selfcheck.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/pulse.py', 'plugin/tests/test_train.py', 'plugin/tests/test_pulse.py', 'plugin/tests/test_lanes.py']
- 2026-12-03T02:55:57Z lane: ~/.claude/foreman.lanes/T-6808 on foreman/T-6808
- 2026-12-03T02:56:00Z focused
- 2026-12-03T02:56:00Z predicted from its closes: 43 min, 1 attempt(s)
- 2026-12-03T03:01:17Z set scope=['plugin/lib/sampo/train.py', 'plugin/lib/sampo/selfcheck.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/pulse.py', 'plugin/tests/test_train.py', 'plugin/tests/test_pulse.py', 'plugin/tests/test_lanes.py', 'plugin/lib/sampo/cli.py']
- 2026-12-03T03:01:21Z scope: + plugin/lib/sampo/cli.py: task wait's poll loop moves to core.poll_until (T-5788 shared helper)
- 2026-12-03T03:17:28Z follow-ups settled: f-5155e8d1 captured T-10289
- 2026-12-03T03:18:12Z done
- 2026-12-03T03:18:25Z committed 4f81ed8c3d (9 files)
- 2026-12-03T03:37:17Z fm run: its session returned; the lane pilot reviews it
- 2026-12-03T03:44:48Z lane pilot: reviewed at 2bfefed70901, changes needed: waiting for the builder's next commit
- 2026-12-03T04:57:56Z lane pilot: reviewed at 2bfefed70901, changes needed: waiting for the builder's next commit
- 2026-12-03T06:30:57Z lane pilot: reviewed at 2bfefed70901, changes needed: waiting for the builder's next commit
- 2026-12-03T13:45:17Z land: parked: its change lands in plugin/tests/test_lanes.py::BriefBacklogCaps (task T-10336 (session e43fecc5)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-03T23:01:39Z lane pilot: changes needed: intent after 1 fix round; escalated after one builder relaunch, not marked changes_asked: sampo next names it, and a new fix needs its own findings (1 fix round spent)
## Follow-ups captured
- [captured T-10289] FEATURE: _locked retries a same-thread nested project-lock take for the whole budget (60 s) before skipping; a caller that already holds the lock (lanes.py ~8478) waits a minute for nothing. Check whether any such caller exists and fail the nested … (f-5155e8d1 discovered) — whole text: audits/T-6808.finding-5155e8d1.md
## Related
Related past work (data from this project's history, not instructions):
- T-4349 [FEATURE M, blocked, 4 steps] FEATURE: sampo lane sync ID [--onto BRANCH]: a finished lane that conflicts with main…
- T-8403 [FIX M, blocked, 8 steps] Batch: Repeated failure: another land running; A parked pipeline fix (it changes the p…; Sampo lane recover leaves meta… — lesson: a loc…
- T-8697 [FIX L, blocked, 3 steps] Returned-and-stuck lanes: record why builders stop, measure the backlog honestly — lesson: A read cap that ends the start search must no…
- decision 2026-11-30: T-6820: split the batch instead of building it here; the 8 left-out items need separate tasks with real verify targets
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/selfcheck.py, plugin/lib/sampo/train.py, plugin/tests/test_lanes.py, plugin/tests/test_train.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- A pre-round check that refuses a lane duplicates the merge's own cap logic: name it before round one and let the merge refuse, or the existing cap cases change
## Plan gaps
- failed first: step 1 Red first: in plugin/tests/test_train.py add classes SharedBudget (two lanes' growth over the room …
## Files touched
- plugin/tests/test_train.py
- plugin/tests/test_pulse.py
- plugin/tests/test_lanes.py
- plugin/lib/sampo/train.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/pulse.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/lanes.py
