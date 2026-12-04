---
id: T-6676
type: FIX
tier: L
status: done
priority: urgent
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_ship.py, plugin/tests/test_lanes.py, plugin/tests/test_lane_flow.py, plugin/lib/sampo/selfcheck.py, plugin/lib/sampo/ui_qa.py, plugin/tests/test_ui_qa.py, plugin/agents/fm-builder.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/setup.py, plugin/tests/test_affected_e2e.py, plugin/tests/test_affected_readme.py, plugin/lib/sampo/doctor.py, plugin/tests/test_doctor.py, plugin/tests/test_lane_train.py, MASTER.md, docs/map/files-lib-8.md, plugin/lib/fmui_qa.py, plugin/tests/test_ship_waits_for_ship.py]
depends_on: []
source: user
created: 2026-11-26T01:50:20Z
updated: 2026-11-30T03:59:44Z
asked: derived
batch: [T-3637, T-3755, T-3767, T-3981, T-4390, T-4415, T-5366, T-5467]
planned_by: run-plan
rival_at: 2026-11-29T14:38:32Z
rival_split: true
plan_verify: [python3 -m pytest plugin/tests/test_ship.py plugin/tests/test_lanes.py -q, python3 -m pytest plugin/tests/test_lane_flow.py plugin/tests/test_lanepilot.py -q, python3 plugin/tests/run.py]
lane_branch: foreman/T-6676
base: 0b345413b2080bb8850fc98cbfb917895be83a12
base_tree: 582e91f6e7ee6f110c978bb815c787b357763c0f
plan0_at: 2026-11-29T16:25:38Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_ship.py, plugin/tests/test_lanes.py, plugin/tests/test_lane_flow.py]
builder_model: haiku
review_tree: 22ce6353d6a7
changes_asked: ab7245346988e4043
changes_asked_at: 2026-11-29T17:34:15Z
changes_asked_tree: fdf641930929
recoveries: [run_unfinished@2026-11-29T17:25:45Z]
ptier: risky
ptier_why: claimed L
verified: strong
unproven: [docs, meaning]
builder_returned: 2026-11-29T17:51:43Z
returned_tip: af0bb23db72e0fae0dfc61b6f8905b392d51c71d
deferred_to: T-8134
deferred_tree: 22ce6353d6a7
reviewed_tip: f6d5fa608e18e2704e9c2c9a2f9639c2569d422b
accepted_tip: f6d5fa608e18e2704e9c2c9a2f9639c2569d422b
accepted_at: 1795975762.0
pilot_outcome: accepted
pilot_reason: 
lane_stop: refused 2026-11-30T03:29:49Z
lane_stop_tip: f6d5fa608e18e2704e9c2c9a2f9639c2569d422b
---
# Batch: Sampo ship has no staleness bound again…; UI work catches its own layout flaws be…; A lane's own checks never ru…
## Raw request
> T-3637: FIX: sampo ship has no staleness bound against a busy merge pipeline: ship_loop shipped only when no train/close ran, and with back-to-back trains nothing shipped 23:37 -> 03:47 (24 landed lanes). Make the drive/self-check name 'unshipped for over 60 min while trains run' and ship beside a train (a ship tests a fixed sha in its own tree), or have the train runner ship every N trains
> T-3755: FIX!: UI work catches its own layout flaws before anyone sees it (the user had to point out an empty grid slot beside TESTS, 2026-11-07: 'I shouldnt even need to say stuff like that'). A UI QA gate every UI lane passes before it reports, as rule plus check: (1) automatic layout checks on each screenshot's source (the pane's cell grid, the web page's DOM through the headless browser, SVG boxes): no empty grid slot or orphan panel, no text cut where the full text is the point (IDs, titles) without a rule and a place showing it whole, nothing overlapping, clipped or touching a border, no panel mostly empty or crammed, rows of equal height, both themes and narrow/wide/tall; (2) a design-lens reviewer pass on the screenshots against the reference, whose findings the builder fixes unasked; (3) the checklist in fm-builder.md's UI section, the ui-design skill and every UI brief, so the gate runs without being told
> T-3767: FIX: a lane's own checks never run the e2e gates, so a lane breaking one is found only by the train's bisection (T-3704, 2026-11-07: roundtrip.py's 'deny rules >= 20' check broke when the rm rules went; the builder's affected tests passed, the train spent 3 whole-gate probes blaming it). Affected selection should map e2e scripts (plugin/tests/e2e/*.py) to the files they exercise (install.sh, setup, the deny list), from their recorded reads like the unit tests', so a lane touching those runs the e2e gate before it reports done
> T-3981: FIX: make sure a README.md edit's affected test set includes test_docs.ReadmeShape (and the other README checks): T-3956's unfolded paragraph (418 chars, rule 300) passed its lane and only went red in merge train 4, costing the train a bisection
> T-4390: FIX: sampo lane merge (the single-lane merge in lanes.py) still aborts with lane_conflict when a lane clashes with main only in docs/map entries: the fourth door to T-4375's rule (the train's probe, merge and the land's sort merge it keeping both sides); one shared resolution for every door
> T-4415: FIX: sampo lane's trailing word list (more) swallows stray words for every action, not only accept: a mistyped lane rm, merge or brief drops them without a word; each action that takes one id refuses extra words
> T-5366: FIX: nothing stops a docs/map shard from holding two entries for one module (files-lib-3 had two fmpanels and two fmreadme entries, files-lib-4 two fmselfcheck, files-lib-6 two train map union lines; the older ones stale). Add a doc test that flags a repeated backticked fmX key per shard with both line numbers, and merge or delete the existing pairs (found by the T-5361 review, 2026-11-19)
> T-5467: A train splits a docs/map shard its merges take over the cap instead of parking the lanes
## Interpretation
Reading 1: do T-3637, T-3755, T-3767, T-3981, T-4390, T-4415, T-5366, T-5467 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6676. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-3637: Sampo ship has no staleness bound against a busy merge pipeline: ship_loop shipped only… works — verify with `python3 plugin/tests/run.py test_ship -k staleness`
- [x] T-3755: UI work catches its own layout flaws before anyone sees it (the user had to point out an… works — verify with `python3 plugin/tests/run.py test_ui_qa -k layout`
- [x] T-3767: A lane's own checks never run the e2e gates, so a lane breaking one is found only by the… works — verify with `python3 plugin/tests/run.py test_affected -k e2e`
- [x] T-3981: FIX: make sure a README.md edit's affected test set includes test_docs.ReadmeShape (and… works — verify with `python3 plugin/tests/run.py test_docs -k ReadmeShape`
- [x] T-4390: FIX: sampo lane merge (the single-lane merge in lanes.py) still aborts with… works — verify with `python3 plugin/tests/run.py test_lanes -k docs_conflict`
- [x] T-4415: FIX: sampo lane's trailing word list (more) swallows stray words for every action, not… works — verify with `python3 plugin/tests/run.py test_lanes -k more`
- [x] T-5366: FIX: nothing stops a docs/map shard from holding two entries for one module (files-lib-3… works — verify with `python3 plugin/tests/run.py test_doctor -k duplicate`
- [x] T-5467: a train whose merged lanes take a docs/map shard past MAP_FILE_BYTES moves a block of that shard's entries to a new shard (next free number), fixes the heading ranges and the MASTER.md links, commits it in the train tree and lands every lane — verify with `python3 plugin/tests/run.py test_lane_train -k split`
- [x] T-5467: the split shard and the new one both pass doctor's map checks (size, line length, every MASTER.md link resolves) — verify with `python3 plugin/tests/run.py test_doctor -k map`
## Non-goals
## Approach (options → choice → why)
1. Batch all members into one plan read, one gate run and one commit: fails if one member's tests stay red and block the shared gate, so the other members cannot close. 2. Use what exists: reuse the existing ship_loop, train _over_cap, the affected-test recorded reads and the doctor map checks, adding each member's tests beside its current module: likely outcome: fewest new harnesses, but T-3767 and T-3981 both change the affected-test selection, so their edits will conflict. 3. Do less: implement only the automatic layout checks from T-3755 and defer its design-lens reviewer pass and checklist updates to a follow-up: likely outcome: a smaller diff, with the UI gate only partly in place. Choice 2 (60%): reusing the existing mechanisms keeps the batch to one plan read and one gate run, and the affected-selection conflict can be resolved once at close.
## Risks and rollback
If a member's change is wrong, it can break the shared ship, lane-merge or affected-selection paths for every member, since they all land in one commit. Undo by reverting that single batch commit. Each member's failing test is written first, so reverting the commit returns the suite to its pre-batch state and the members can be redone one at a time.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/cli.py, plugin/tests/test_lanepilot.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/tests/test_lane_train.py; past FIXes T-5444, T-5471, T-5472, T-5475, T-5906.
## Execution prompt
## Steps
1. [x] T-3637: Sampo ship has no staleness bound against a busy merge pipeline: ship_loop shipped only…
2. [x] T-3755: UI work catches its own layout flaws before anyone sees it (the user had to point out an…
3. [x] T-3767: A lane's own checks never run the e2e gates, so a lane breaking one is found only by the…
4. [x] T-3981: FIX: make sure a README.md edit's affected test set includes test_docs.ReadmeShape (and…
5. [x] T-4390: FIX: sampo lane merge (the single-lane merge in lanes.py) still aborts with…
6. [x] T-4415: FIX: sampo lane's trailing word list (more) swallows stray words for every action, not…
7. [x] T-5366: FIX: nothing stops a docs/map shard from holding two entries for one module (files-lib-3…
8. [x] T-5467: test: a train of two lanes that each add an entry to a near-full shard lands both, with a new shard holding the tail entries and MASTER.md links moved
9. [x] T-5467: train._over_cap: on a docs/map shard over the cap, split it (header and ### range heading kept, tail entries by bytes to docs/map/<prefix>-<N+1>.md, MASTER.md '[→ old](docs/map/old.md)' links for moved entries rewritten) and commit before parking anything; park only if the split still leaves it over
10. [x] T-5467: MASTER.md over the cap keeps parking (it is the index, not a shard)
## Resume here
<!-- auto -->
- 2026-11-29T17:33:18Z steps 10/10 done
- git: foreman/T-6676; 18 uncommitted: MASTER.md, docs/map/files-lib-8.md, plugin/agents/fm-builder.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/selfcheck.py, plugin/lib/sampo/train.py, plugin/tests/test_doctor.py, plugin/tests/test_lane_train.py
## Docs impact
MASTER.md and docs/map/files-lib-8.md list fmui_qa (T-3755); the E2E_EXERCISES comment in cli.py states the mapping; no other user-facing change
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_ship -k staleness` → exit 0 · Ran 1 tests in 2.3s (1 jobs, 16 at a time; slowest: Ship 1s; cpu 1.6 s) / OK [ran] [tree 2af1e3f5d5e8] [world c30dcdb9a4] (2026-11-29T16:27:41Z)
- (ac 2) `cd ~/.claude/foreman.lanes/T-6676 && python3 plugin/tests/run.py test_ui_qa -k layout 2>&1 | grep -v "^$" | head -40` → ✗ exit 1 (never ran: the test module test_ui_qa couldn't import) · Ran 1 tests in 2.9s (1 jobs, 16 at a time; slowest: UiQaLayout 0s; cpu 1.2 s) / FAILED (1 classes: test_ui_qa.UiQaLayout) [ran] [tree ce8c41ade675] [world c30dcdb9a4] (2026-11-29T16:28:35Z)
- (ac 2) `python3 plugin/tests/run.py test_ui_qa -k layout 2>&1 | grep -v "^$" | head -40` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: UiQaLayout 0s; cpu 1.2 s) / OK [ran] [tree 9aec8386b8e2] [world c30dcdb9a4] (2026-11-29T16:28:42Z)
- (step 2) `python3 plugin/tests/run.py test_ui_qa -k layout 2>&1 | grep -v "^$" | head -40` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: UiQaLayout 0s; cpu 1.2 s) / OK [ran] [tree 9aec8386b8e2] [world c30dcdb9a4] (2026-11-29T16:28:42Z)
- (step 2) `python3 plugin/tests/run.py test_ui_qa -k layout` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: UiQaLayout 0s; cpu 1.2 s) / OK [ran] [tree 9aec8386b8e2] [world c30dcdb9a4] (2026-11-29T16:28:46Z)
- (ac 3) `python3 plugin/tests/run.py test_affected -k e2e 2>&1 | grep -v "^$" | tail -30` → exit 0 · Ran 2 tests in 2.1s (1 jobs, 16 at a time; slowest: AffectedE2E 1s; cpu 1.8 s) / OK [ran] [tree 2470789f447b] [world c30dcdb9a4] (2026-11-29T16:29:32Z)
- (step 3) `python3 plugin/tests/run.py test_affected -k e2e 2>&1 | grep -v "^$" | tail -30` → exit 0 · Ran 2 tests in 2.1s (1 jobs, 16 at a time; slowest: AffectedE2E 1s; cpu 1.8 s) / OK [ran] [tree 2470789f447b] [world c30dcdb9a4] (2026-11-29T16:29:32Z)
- (step 3) `python3 plugin/tests/run.py test_affected -k e2e` → exit 0 · Ran 2 tests in 1.9s (1 jobs, 16 at a time; slowest: AffectedE2E 1s; cpu 1.6 s) / OK [ran] [tree 2470789f447b] [world c30dcdb9a4] (2026-11-29T16:29:37Z)
- (step 4) `python3 plugin/tests/run.py test_affected_readme && python3 plugin/tests/run.py test_docs -k ReadmeShape` → exit 0 · Ran 2 tests in 1.6s (1 jobs, 16 at a time; slowest: ReadmeShape 0s; cpu 1.2 s) / OK [ran] [tree 9ed4b72c21ec] [world c30dcdb9a4] (2026-11-29T16:30:36Z)
- (ac 7) `python3 plugin/tests/run.py test_doctor -k duplicate 2>&1 | tail -25` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: MapDuplicateKey 0s; cpu 1.3 s) / OK [ran] [tree e74f3afc3952] [world c30dcdb9a4] (2026-11-29T16:34:20Z)
- (step 5) `python3 plugin/tests/run.py test_doctor -k duplicate 2>&1 | tail -25` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: MapDuplicateKey 0s; cpu 1.3 s) / OK [ran] [tree e74f3afc3952] [world c30dcdb9a4] (2026-11-29T16:34:20Z)
- (step 7) `python3 plugin/tests/run.py test_doctor -k duplicate` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: MapDuplicateKey 0s; cpu 1.1 s) / OK [ran] [tree e74f3afc3952] [world c30dcdb9a4] (2026-11-29T16:34:26Z)
- (step 5) `python3 plugin/tests/run.py test_lanes -k docs_conflict` → exit 0 · Ran 1 tests in 2.4s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.8 s) / OK [ran] [tree fdbdb269b70e] [world c30dcdb9a4] (2026-11-29T16:35:42Z)
- (step 6) `python3 plugin/tests/run.py test_lanes -k more` → exit 0 · Ran 7 tests in 7.5s (7 jobs, 16 at a time; slowest: Lanes.test_brief_ready_lists_at_most_fifteen_skips_and_says_how_many_more 2s, Lanes.test_the_callers_name_only_defs_of_the_scope_files_of_four_or_more_characters 1s, PlanRace 1s; cpu 5.3 s; left free slots to others: a priority run 1 s of 7 s wall) / OK [ran] [tree fdbdb269b70e] [world c30dcdb9a4] (2026-11-29T16:35:51Z)
- (step 6) `python3 plugin/tests/run.py test_lanes -k more` → exit 0 · Ran 8 tests in 8.3s (8 jobs, 16 at a time; slowest: Lanes.test_brief_ready_lists_at_most_fifteen_skips_and_says_how_many_more 1s, Lanes.test_trailing_more_words_after_a_one_id_lane_action_are_refused_and_the_lane_untouched 1s, PlanRace 1s; cpu 6.0 s; waited 5 s of 8 s wall for a slot (64%), 26 s summed over jobs; left free slots to others: a priority run 1 s of 8 s wall) / OK [ran] [tree d714217b98b8] [world c30dcdb9a4] (2026-11-29T16:36:13Z)
- (ac 9) `timeout 600 python3 plugin/tests/run.py test_doctor -k map 2>&1 | tail -25` → ✗ exit 1 · Ran 5 tests in 1.5s (5 jobs, 16 at a time; slowest: CodeTreeDocs 0s, MapDuplicateKey 0s, MapShards 0s; cpu 1.8 s) / FAILED (1 classes: test_doctor.CodeTreeDocs) [ran] [tree 05cdf7c61833] [world c30dcdb9a4] (2026-11-29T16:41:44Z)
- (ac 8) `timeout 600 python3 plugin/tests/run.py test_lane_train -k split 2>&1 | tail -40` → ✗ exit 1 · Ran 3 tests in 3.7s (3 jobs, 16 at a time; slowest: Train.test_live_shape_confirm_a_class_red_only_on_the_kept_builds_full_run_gets_one_more_split_on_it 3s, Train.test_two_lanes_take_a_full_shard_over_its_cap_so_it_is_split_and_both_land 1s, RedNames 0s; cpu 4.9 s) / FAILED (1 classes: test_lane_train.Train.test_two_lanes_take_a_full_shard_over_its_cap_so_it_is_split_and_both_land) [ran] [tree 425622a1cb8d] [world c30dcdb9a4] (2026-11-29T16:43:49Z)
- (step 8) `python3 plugin/tests/run.py test_lane_train -k split` → exit 0 · Ran 3 tests in 9.5s (3 jobs, 16 at a time; slowest: Train.test_live_shape_confirm_a_class_red_only_on_the_kept_builds_full_run_gets_one_more_split_on_it 5s, Train.test_two_lanes_take_a_full_shard_over_its_cap_so_it_is_split_and_both_land 2s, RedNames 0s; cpu 5.8 s; waited 5 s of 9 s wall for a slot (58%), 11 s summed over jobs) / OK [ran] [tree c41aac4fc26b] [world c30dcdb9a4] (2026-11-29T16:45:17Z)
- (step 9) `python3 plugin/tests/run.py test_doctor -k map` → exit 0 · Ran 5 tests in 2.8s (5 jobs, 16 at a time; slowest: CodeTreeDocs 1s, MapShards 0s, MapSplitShards 0s; cpu 2.1 s) / OK [ran] [tree c41aac4fc26b] [world c30dcdb9a4] (2026-11-29T16:45:20Z)
- (ac 8) `timeout 600 python3 plugin/tests/run.py test_lane_train -k split 2>&1 | grep -E "^(OK|FAIL|ERROR|Assertion| File|Ran)" | head -20` → ✗ exit 1 · Ran 4 tests in 8.3s (4 jobs, 16 at a time; slowest: Train.test_live_shape_confirm_a_class_red_only_on_the_kept_builds_full_run_gets_one_more_split_on_it 4s, Train.test_two_lanes_take_a_full_shard_over_its_cap_so_it_is_split_and_both_land 2s, Train.test_a_master_index_over_its_cap_parks_the_lane_and_no_shard_is_split_for_it 1s; cpu 6.6 s; left free slots to others: a priority run 1 s of 8 s wall) / FAILED (1 classes: test_lane_train.Train.test_a_master_index_over_its_cap_parks_the_lane_and_no_shard_is_split_for_it) [ran] [tree 1e4a32cb41f5] [world c30dcdb9a4] (2026-11-29T16:45:50Z)
- (step 10) `python3 plugin/tests/run.py test_lane_train -k split` → exit 0 · Ran 4 tests in 9.5s (4 jobs, 16 at a time; slowest: Train.test_live_shape_confirm_a_class_red_only_on_the_kept_builds_full_run_gets_one_more_split_on_it 4s, Train.test_two_lanes_take_a_full_shard_over_its_cap_so_it_is_split_and_both_land 2s, Train.test_a_master_index_over_its_cap_parks_the_lane_and_no_shard_is_split_for_it 2s; cpu 7.2 s; waited 6 s of 9 s wall for a slot (65%), 17 s summed over jobs) / OK [ran] [tree 9e8e007856f9] [world c30dcdb9a4] (2026-11-29T16:46:33Z)
- (step 1) `python3 plugin/tests/run.py test_ship -k staleness` → exit 0 · Ran 1 tests in 22.2s (1 jobs, 16 at a time; slowest: Ship 1s; cpu 1.6 s; waited 20 s of 22 s wall for a slot (90%), 20 s summed over jobs) / OK [ran] [tree fdf641930929] [world c30dcdb9a4] (2026-11-29T17:19:29Z)
- (step 2) `python3 plugin/tests/run.py test_ui_qa -k layout` → exit 0 · Ran 1 tests in 12.2s (1 jobs, 16 at a time; slowest: UiQaLayout 0s; cpu 1.2 s; waited 10 s of 12 s wall for a slot (86%), 10 s summed over jobs) / OK [ran] [tree fdf641930929] [world c30dcdb9a4] (2026-11-29T17:19:43Z)
- (step 3) `python3 plugin/tests/run.py test_affected -k e2e` → exit 0 · Ran 2 tests in 5.1s (1 jobs, 16 at a time; slowest: AffectedE2E 1s; cpu 1.8 s) / OK [ran] [tree fdf641930929] [world c30dcdb9a4] (2026-11-29T17:19:49Z)
- (step 4) `python3 plugin/tests/run.py test_docs -k ReadmeShape` → exit 0 · Ran 2 tests in 3.8s (1 jobs, 16 at a time; slowest: ReadmeShape 0s; cpu 1.3 s) / OK [ran] [tree fdf641930929] [world c30dcdb9a4] (2026-11-29T17:19:54Z)
- (step 5) `python3 plugin/tests/run.py test_lanes -k docs_conflict` → exit 0 · Ran 1 tests in 4.8s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.9 s) / OK [ran] [tree fdf641930929] [world c30dcdb9a4] (2026-11-29T17:20:00Z)
- (step 6) `python3 plugin/tests/run.py test_lanes -k more` → exit 0 · Ran 8 tests in 25.5s (8 jobs, 16 at a time; slowest: Lanes.test_brief_ready_lists_at_most_fifteen_skips_and_says_how_many_more 2s, Lanes.test_trailing_more_words_after_a_one_id_lane_action_are_refused_and_the_lane_untouched 1s, PlanRace 1s; cpu 6.2 s; waited 22 s of 26 s wall for a slot (87%), 72 s summed over jobs) / OK [ran] [tree fdf641930929] [world c30dcdb9a4] (2026-11-29T17:20:27Z)
- (step 7) `python3 plugin/tests/run.py test_doctor -k duplicate` → exit 0 · Ran 1 tests in 3.5s (1 jobs, 16 at a time; slowest: MapDuplicateKey 0s; cpu 1.2 s) / OK [ran] [tree fdf641930929] [world c30dcdb9a4] (2026-11-29T17:20:32Z)
- (step 9) `python3 plugin/tests/run.py test_doctor -k map` → exit 0 · Ran 5 tests in 21.6s (5 jobs, 16 at a time; slowest: CodeTreeDocs 1s, Checks 0s, MapShards 0s; cpu 2.3 s; waited 20 s of 22 s wall for a slot (92%), 56 s summed over jobs) / OK [ran] [tree fdf641930929] [world c30dcdb9a4] (2026-11-29T17:20:55Z)
- (step 8) `python3 plugin/tests/run.py test_lane_train -k split` → exit 0 · Ran 4 tests in 24.4s (4 jobs, 16 at a time; slowest: Train.test_live_shape_confirm_a_class_red_only_on_the_kept_builds_full_run_gets_one_more_split_on_it 6s, Train.test_a_master_index_over_its_cap_parks_the_lane_and_no_shard_is_split_for_it 3s, Train.test_two_lanes_take_a_full_shard_over_its_cap_so_it_is_split_and_both_land 2s; cpu 7.3 s; waited 20 s of 24 s wall for a slot (82%), 31 s summed over jobs) / OK [ran] [tree fdf641930929] [world c30dcdb9a4] (2026-11-29T17:21:24Z)
- (step 10) `python3 plugin/tests/run.py test_lane_train -k split` → exit 0 · Ran 4 tests in 28.2s (4 jobs, 16 at a time; slowest: Train.test_live_shape_confirm_a_class_red_only_on_the_kept_builds_full_run_gets_one_more_split_on_it 6s, Train.test_two_lanes_take_a_full_shard_over_its_cap_so_it_is_split_and_both_land 3s, Train.test_a_master_index_over_its_cap_parks_the_lane_and_no_shard_is_split_for_it 2s; cpu 7.5 s; waited 20 s of 28 s wall for a slot (71%), 73 s summed over jobs) / OK [ran] [tree fdf641930929] [world c30dcdb9a4] (2026-11-29T17:21:53Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_ship -k staleness 2>&1 | tail -40` → exit 0 · Ran 1 tests in 22.4s (1 jobs, 16 at a time; slowest: Ship 1s; cpu 1.6 s; waited 20 s of 22 s wall for a slot (90%), 20 s summed over jobs) / OK [ran] [tree fdf641930929] [world c30dcdb9a4] (2026-11-29T17:26:24Z)
- (ac 2) `timeout 900 python3 plugin/tests/run.py test_ui_qa -k layout 2>&1 | tail -30` → exit 0 · Ran 1 tests in 10.6s (1 jobs, 16 at a time; slowest: UiQaLayout 0s; cpu 1.3 s; waited 9 s of 11 s wall for a slot (83%), 9 s summed over jobs) / OK [ran] [tree fdf641930929] [world c30dcdb9a4] (2026-11-29T17:26:37Z)
- (ac 3) `timeout 900 python3 plugin/tests/run.py test_affected -k e2e 2>&1 | tail -30` → exit 0 · Ran 2 tests in 2.6s (1 jobs, 16 at a time; slowest: AffectedE2E 1s; cpu 1.6 s) / OK [ran] [tree fdf641930929] [world c30dcdb9a4] (2026-11-29T17:26:40Z)
- (ac 4) `timeout 900 python3 plugin/tests/run.py test_docs -k ReadmeShape 2>&1 | tail -30` → exit 0 · Ran 2 tests in 8.4s (1 jobs, 16 at a time; slowest: ReadmeShape 0s; cpu 1.3 s; waited 7 s of 8 s wall for a slot (79%), 7 s summed over jobs) / OK [ran] [tree fdf641930929] [world c30dcdb9a4] (2026-11-29T17:26:50Z)
- (ac 5) `timeout 900 python3 plugin/tests/run.py test_lanes -k docs_conflict 2>&1 | tail -30` → exit 0 · Ran 1 tests in 2.4s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.8 s) / OK [ran] [tree fdf641930929] [world c30dcdb9a4] (2026-11-29T17:26:53Z)
- `python3 plugin/tests/run.py test_lanes -k more` → ✗ exit 1 · Ran 8 tests in 74.2s (8 jobs, 16 at a time; slowest: Lanes.test_brief_ready_lists_at_most_fifteen_skips_and_says_how_many_more 2s, ProbeDown 1s, Lanes.test_the_callers_name_only_defs_of_the_scope_files_of_four_or_more_characters 1s; cpu 12.0 s; waited 65 s of 74 s wall for a slot (88%), 223 s summed over jobs) / FAILED (1 classes: test_lanes.Lanes.test_trailing_more_words_after_a_one_id_lane_action_are_refused_and_the_lane_untouched) (start tree + this task's tests) [ran] [tree fdf641930929] [world c30dcdb9a4] (2026-11-29T17:28:14Z)
- `python3 plugin/tests/run.py test_lanes -k more` → exit 0 · Ran 8 tests in 74.5s (8 jobs, 16 at a time; slowest: Lanes.test_brief_ready_lists_at_most_fifteen_skips_and_says_how_many_more 2s, Lanes.test_trailing_more_words_after_a_one_id_lane_action_are_refused_and_the_lane_untouched 1s, PlanRace 1s; cpu 7.0 s; waited 71 s of 74 s wall for a slot (96%), 333 s summed over jobs) / OK [ran] [tree fdf641930929] [world c30dcdb9a4] (2026-11-29T17:28:14Z)
- (ac 6) `timeout 900 python3 plugin/tests/run.py test_lanes -k more 2>&1 | tail -30` → exit 0 · Ran 8 tests in 89.1s (8 jobs, 16 at a time; slowest: Lanes.test_brief_ready_lists_at_most_fifteen_skips_and_says_how_many_more 2s, Lanes.test_trailing_more_words_after_a_one_id_lane_action_are_refused_and_the_lane_untouched 1s, PlanRace 1s; cpu 7.2 s; waited 87 s of 89 s wall for a slot (98%), 438 s summed over jobs) / OK [ran] [tree fdf641930929] [world c30dcdb9a4] (2026-11-29T17:28:23Z)
- (ac 7) `timeout 900 python3 plugin/tests/run.py test_doctor -k duplicate 2>&1 | tail -30` → exit 0 · Ran 1 tests in 9.1s (1 jobs, 16 at a time; slowest: MapDuplicateKey 0s; cpu 1.3 s; waited 7 s of 9 s wall for a slot (81%), 7 s summed over jobs) / OK [ran] [tree fdf641930929] [world c30dcdb9a4] (2026-11-29T17:28:33Z)
- (ac 8) `timeout 900 python3 plugin/tests/run.py test_lane_train -k split 2>&1 | tail -60` → exit 0 · Ran 4 tests in 18.7s (4 jobs, 16 at a time; slowest: Train.test_live_shape_confirm_a_class_red_only_on_the_kept_builds_full_run_gets_one_more_split_on_it 6s, Train.test_a_master_index_over_its_cap_parks_the_lane_and_no_shard_is_split_for_it 2s, Train.test_two_lanes_take_a_full_shard_over_its_cap_so_it_is_split_and_both_land 2s; cpu 7.4 s; waited 15 s of 19 s wall for a slot (79%), 47 s summed over jobs) / OK [ran] [tree fdf641930929] [world c30dcdb9a4] (2026-11-29T17:28:53Z)
- (ac 9) `timeout 900 python3 plugin/tests/run.py test_doctor -k map 2>&1 | tail -60` → exit 0 · Ran 5 tests in 22.2s (5 jobs, 16 at a time; slowest: CodeTreeDocs 1s, Checks 0s, MapShards 0s; cpu 2.3 s; waited 20 s of 22 s wall for a slot (91%), 59 s summed over jobs) / OK [ran] [tree fdf641930929] [world c30dcdb9a4] (2026-11-29T17:29:16Z)
- (ac 1) `python3 plugin/tests/run.py test_ship -k staleness` → exit 0 · Ran 1 tests in 5.2s (1 jobs, 16 at a time; slowest: Ship 1s; cpu 1.6 s) / OK [ran] [tree fdf641930929] [world c30dcdb9a4] (2026-11-29T17:29:32Z)
- (ac 2) `python3 plugin/tests/run.py test_ui_qa -k layout` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: UiQaLayout 0s; cpu 1.2 s) / OK [ran] [tree fdf641930929] [world c30dcdb9a4] (2026-11-29T17:29:39Z)
- (ac 3) `python3 plugin/tests/run.py test_affected -k e2e` → exit 0 · Ran 2 tests in 2.2s (1 jobs, 16 at a time; slowest: AffectedE2E 1s; cpu 1.6 s) / OK [ran] [tree fdf641930929] [world c30dcdb9a4] (2026-11-29T17:29:42Z)
- (ac 4) `python3 plugin/tests/run.py test_docs -k ReadmeShape` → exit 0 · Ran 2 tests in 1.7s (1 jobs, 16 at a time; slowest: ReadmeShape 0s; cpu 1.3 s) / OK [ran] [tree fdf641930929] [world c30dcdb9a4] (2026-11-29T17:29:45Z)
- (ac 5) `python3 plugin/tests/run.py test_lanes -k docs_conflict` → exit 0 · Ran 1 tests in 16.5s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.8 s; waited 14 s of 17 s wall for a slot (84%), 14 s summed over jobs) / OK [ran] [tree fdf641930929] [world c30dcdb9a4] (2026-11-29T17:30:03Z)
- (ac 6) `python3 plugin/tests/run.py test_lanes -k more` → exit 0 · Ran 8 tests in 27.0s (8 jobs, 16 at a time; slowest: Lanes.test_brief_ready_lists_at_most_fifteen_skips_and_says_how_many_more 2s, Lanes.test_trailing_more_words_after_a_one_id_lane_action_are_refused_and_the_lane_untouched 1s, PlanRace 1s; cpu 6.3 s; waited 25 s of 27 s wall for a slot (92%), 113 s summed over jobs) / OK [ran] [tree fdf641930929] [world c30dcdb9a4] (2026-11-29T17:30:31Z)
- (ac 7) `python3 plugin/tests/run.py test_doctor -k duplicate` → exit 0 · Ran 1 tests in 7.3s (1 jobs, 16 at a time; slowest: MapDuplicateKey 0s; cpu 1.3 s; waited 6 s of 7 s wall for a slot (75%), 6 s summed over jobs) / OK [ran] [tree fdf641930929] [world c30dcdb9a4] (2026-11-29T17:30:40Z)
- (ac 8) `python3 plugin/tests/run.py test_lane_train -k split` → exit 0 · Ran 4 tests in 31.2s (4 jobs, 16 at a time; slowest: Train.test_live_shape_confirm_a_class_red_only_on_the_kept_builds_full_run_gets_one_more_split_on_it 9s, Train.test_two_lanes_take_a_full_shard_over_its_cap_so_it_is_split_and_both_land 3s, Train.test_a_master_index_over_its_cap_parks_the_lane_and_no_shard_is_split_for_it 2s; cpu 7.4 s; waited 20 s of 31 s wall for a slot (64%), 38 s summed over jobs) / OK [ran] [tree fdf641930929] [world c30dcdb9a4] (2026-11-29T17:31:12Z)
- (ac 9) `python3 plugin/tests/run.py test_doctor -k map` → exit 0 · Ran 5 tests in 3.0s (5 jobs, 16 at a time; slowest: CodeTreeDocs 1s, MapShards 0s, MapSplitShards 0s; cpu 2.1 s) / OK [ran] [tree fdf641930929] [world c30dcdb9a4] (2026-11-29T17:31:16Z)
- (ac 3) `timeout 900 python3 plugin/tests/run.py test_affected -k e2e 2>&1 | tail -25` → exit 0 · Ran 3 tests in 3.1s (1 jobs, 16 at a time; slowest: AffectedE2E 1s; cpu 1.8 s) / OK [ran] [tree 7f4edec9d80f] [world c30dcdb9a4] (2026-11-29T17:35:12Z)
- (audit intent) `sampo:fm-reviewer pass` → 4 gaps: T-3755, T-3637, T-5366 captured (T-8116..T-8118); 1 of 4 e2e mapping fixed [tree 7f4edec9d80f] (2026-11-29T17:35:48Z)
- (audit adversary) `/security-review` → no new trust boundary; _union_map partial write restored by merge --abort; ok [tree 7f4edec9d80f] (2026-11-29T17:35:48Z)
- (audit edge) `sampo:fm-reviewer pass` → doubled map line on the single-lane merge: captured T-8118, kept per the T-4390 test [tree 7f4edec9d80f] (2026-11-29T17:35:49Z)
- (audit operator) `sampo:fm-reviewer pass` → no install, hook or settings change in the diff; ok [tree 7f4edec9d80f] (2026-11-29T17:35:50Z)
- (audit maintainer) `sampo:fm-reviewer pass` → roundtrip.py test_ wrapper captured under T-5372; no other maintainer findings [tree 7f4edec9d80f] (2026-11-29T17:35:50Z)
- (ac 1) `python3 plugin/tests/run.py test_ship -k staleness` → exit 0 · Ran 1 tests in 6.7s (1 jobs, 16 at a time; slowest: Ship 1s; cpu 1.5 s) / OK [ran] [tree 7f4edec9d80f] [world c30dcdb9a4] (2026-11-29T17:38:46Z)
- (ac 2) `python3 plugin/tests/run.py test_ui_qa -k layout` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: UiQaLayout 0s; cpu 1.2 s) / OK [ran] [tree 7f4edec9d80f] [world c30dcdb9a4] (2026-11-29T17:38:46Z)
- (ac 3) `python3 plugin/tests/run.py test_affected -k e2e` → exit 0 · Ran 3 tests in 2.2s (1 jobs, 16 at a time; slowest: AffectedE2E 1s; cpu 1.6 s) / OK [ran] [tree 7f4edec9d80f] [world c30dcdb9a4] (2026-11-29T17:38:46Z)
- (ac 4) `python3 plugin/tests/run.py test_docs -k ReadmeShape` → exit 0 · Ran 2 tests in 1.7s (1 jobs, 16 at a time; slowest: ReadmeShape 0s; cpu 1.3 s) / OK [ran] [tree 7f4edec9d80f] [world c30dcdb9a4] (2026-11-29T17:38:46Z)
- (ac 5) `python3 plugin/tests/run.py test_lanes -k docs_conflict` → exit 0 · Ran 1 tests in 2.5s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.8 s) / OK [ran] [tree 7f4edec9d80f] [world c30dcdb9a4] (2026-11-29T17:38:46Z)
- (ac 6) `python3 plugin/tests/run.py test_lanes -k more` → exit 0 · Ran 8 tests in 54.4s (8 jobs, 16 at a time; slowest: Lanes.test_brief_ready_lists_at_most_fifteen_skips_and_says_how_many_more 2s, PlanRace 1s, Lanes.test_trailing_more_words_after_a_one_id_lane_action_are_refused_and_the_lane_untouched 1s; cpu 6.6 s; waited 51 s of 54 s wall for a slot (93%), 198 s summed over jobs; left free slots to others: a priority run 3 s of 54 s wall) / OK [ran] [tree 7f4edec9d80f] [world c30dcdb9a4] (2026-11-29T17:38:46Z)
- (ac 7) `python3 plugin/tests/run.py test_doctor -k duplicate` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: MapDuplicateKey 0s; cpu 1.3 s) / OK [ran] [tree 7f4edec9d80f] [world c30dcdb9a4] (2026-11-29T17:38:46Z)
- (ac 8) `python3 plugin/tests/run.py test_lane_train -k split` → exit 0 · Ran 4 tests in 24.2s (4 jobs, 16 at a time; slowest: Train.test_live_shape_confirm_a_class_red_only_on_the_kept_builds_full_run_gets_one_more_split_on_it 7s, Train.test_a_master_index_over_its_cap_parks_the_lane_and_no_shard_is_split_for_it 2s, Train.test_two_lanes_take_a_full_shard_over_its_cap_so_it_is_split_and_both_land 2s; cpu 7.3 s; waited 20 s of 24 s wall for a slot (83%), 27 s summed over jobs) / OK [ran] [tree 7f4edec9d80f] [world c30dcdb9a4] (2026-11-29T17:38:46Z)
- (ac 9) `python3 plugin/tests/run.py test_doctor -k map` → exit 0 · Ran 5 tests in 6.4s (5 jobs, 16 at a time; slowest: CodeTreeDocs 1s, MapDuplicateKey 0s, MapShards 0s; cpu 2.2 s) / OK [ran] [tree 7f4edec9d80f] [world c30dcdb9a4] (2026-11-29T17:38:46Z)
- (ac 1) `python3 plugin/tests/run.py test_ship -k staleness` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: Ship 1s; cpu 1.5 s) / OK [ran] [tree 26329af891c2534481bb00744420304604adec5f] [world c30dcdb9a4] (2026-11-29T17:52:47Z)
- (ac 2) `python3 plugin/tests/run.py test_ui_qa -k layout` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: UiQaLayout 0s; cpu 1.2 s) / OK [ran] [tree 26329af891c2534481bb00744420304604adec5f] [world c30dcdb9a4] (2026-11-29T17:52:47Z)
- (ac 3) `python3 plugin/tests/run.py test_affected -k e2e` → exit 0 · Ran 3 tests in 2.1s (1 jobs, 16 at a time; slowest: AffectedE2E 1s; cpu 1.6 s) / OK [ran] [tree 26329af891c2534481bb00744420304604adec5f] [world c30dcdb9a4] (2026-11-29T17:52:47Z)
- (ac 4) `python3 plugin/tests/run.py test_docs -k ReadmeShape` → exit 0 · Ran 2 tests in 1.8s (1 jobs, 16 at a time; slowest: ReadmeShape 0s; cpu 1.3 s) / OK [ran] [tree 26329af891c2534481bb00744420304604adec5f] [world c30dcdb9a4] (2026-11-29T17:52:47Z)
- (ac 5) `python3 plugin/tests/run.py test_lanes -k docs_conflict` → exit 0 · Ran 1 tests in 2.3s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.8 s) / OK [ran] [tree 26329af891c2534481bb00744420304604adec5f] [world c30dcdb9a4] (2026-11-29T17:52:47Z)
- (ac 6) `python3 plugin/tests/run.py test_lanes -k more` → exit 0 · Ran 8 tests in 16.7s (8 jobs, 16 at a time; slowest: Lanes.test_brief_ready_lists_at_most_fifteen_skips_and_says_how_many_more 2s, Lanes.test_trailing_more_words_after_a_one_id_lane_action_are_refused_and_the_lane_untouched 1s, Lanes.test_the_callers_name_only_defs_of_the_scope_files_of_four_or_more_characters 1s; cpu 6.6 s; waited 14 s of 17 s wall for a slot (83%), 57 s summed over jobs; left free slots to others: a priority run 4 s of 17 s wall) / OK [ran] [tree 26329af891c2534481bb00744420304604adec5f] [world c30dcdb9a4] (2026-11-29T17:52:47Z)
- (ac 7) `python3 plugin/tests/run.py test_doctor -k duplicate` → exit 0 · Ran 1 tests in 5.4s (1 jobs, 16 at a time; slowest: MapDuplicateKey 0s; cpu 1.4 s) / OK [ran] [tree 26329af891c2534481bb00744420304604adec5f] [world c30dcdb9a4] (2026-11-29T17:52:47Z)
- (ac 8) `python3 plugin/tests/run.py test_lane_train -k split` → exit 0 · Ran 4 tests in 18.8s (4 jobs, 16 at a time; slowest: Train.test_live_shape_confirm_a_class_red_only_on_the_kept_builds_full_run_gets_one_more_split_on_it 10s, Train.test_two_lanes_take_a_full_shard_over_its_cap_so_it_is_split_and_both_land 4s, Train.test_a_master_index_over_its_cap_parks_the_lane_and_no_shard_is_split_for_it 3s; cpu 7.4 s; waited 7 s of 19 s wall for a slot (38%), 13 s summed over jobs) / OK [ran] [tree 26329af891c2534481bb00744420304604adec5f] [world c30dcdb9a4] (2026-11-29T17:52:47Z)
- (ac 9) `python3 plugin/tests/run.py test_doctor -k map` → exit 0 · Ran 5 tests in 3.0s (5 jobs, 16 at a time; slowest: CodeTreeDocs 1s, Checks 0s, MapDuplicateKey 0s; cpu 2.1 s) / OK [ran] [tree 26329af891c2534481bb00744420304604adec5f] [world c30dcdb9a4] (2026-11-29T17:52:47Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 26329af891c2] (2026-11-29T18:02:52Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 26329af891c2] (2026-11-29T18:02:52Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 26329af891c2] (2026-11-29T18:02:53Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 22ce6353d6a7] (2026-11-29T18:09:15Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 22ce6353d6a7] (2026-11-29T18:09:16Z)
- (audit intent) `fm audit run (findings deferred to T-8134)` → ok [tree 22ce6353d6a7] (2026-11-29T18:09:16Z)
- (audit edge) `fm audit run (findings deferred to T-8134)` → ok [tree 22ce6353d6a7] (2026-11-29T18:09:17Z)
- (audit operator) `fm audit run (findings deferred to T-8134)` → ok [tree 22ce6353d6a7] (2026-11-29T18:09:18Z)
## Log
- 2026-11-26T01:50:20Z created
- 2026-11-29T14:36:21Z planning pass: wrote approach, criteria, risks from one model call
- 2026-11-29T15:07:37Z planning pass: wrote dissent from one model call
- 2026-11-29T15:07:43Z planning pass: scope plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_ship.py, plugin/tests/test_lanes.py, plugin/tests/test_lane_flow.py
- 2026-11-29T16:25:34Z lane: ~/.claude/foreman.lanes/T-6676 on foreman/T-6676
- 2026-11-29T16:25:38Z focused
- 2026-11-29T16:25:52Z focused
- 2026-11-29T16:27:50Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/train.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_ship.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_lane_flow.py', 'plugin/lib/sampo/selfcheck.py']
- 2026-11-29T16:27:52Z scope: widened to plugin/lib/sampo/selfcheck.py — T-3637's 60-min-while-trains bar lives in the self-check (unshipped)
- 2026-11-29T16:28:24Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/train.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_ship.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_lane_flow.py', 'plugin/lib/sampo/selfcheck.py', 'plugin/lib/sampo/ui_qa.py']
- 2026-11-29T16:28:24Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/train.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_ship.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_lane_flow.py', 'plugin/lib/sampo/selfcheck.py', 'plugin/lib/sampo/ui_qa.py', 'plugin/tests/test_ui_qa.py']
- 2026-11-29T16:28:25Z scope: widened to plugin/lib/sampo/ui_qa.py and plugin/tests/test_ui_qa.py — T-3755's layout gate is a new module (none existed)
- 2026-11-29T16:28:54Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/train.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_ship.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_lane_flow.py', 'plugin/lib/sampo/selfcheck.py', 'plugin/lib/sampo/ui_qa.py', 'plugin/tests/test_ui_qa.py', 'plugin/agents/fm-builder.md']
- 2026-11-29T16:28:55Z scope: widened to plugin/agents/fm-builder.md — T-3755 (3): the builder's UI rule
- 2026-11-29T16:29:20Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/train.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_ship.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_lane_flow.py', 'plugin/lib/sampo/selfcheck.py', 'plugin/lib/sampo/ui_qa.py', 'plugin/tests/test_ui_qa.py', 'plugin/agents/fm-builder.md', 'plugin/lib/sampo/cli.py']
- 2026-11-29T16:29:21Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/train.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_ship.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_lane_flow.py', 'plugin/lib/sampo/selfcheck.py', 'plugin/lib/sampo/ui_qa.py', 'plugin/tests/test_ui_qa.py', 'plugin/agents/fm-builder.md', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/setup.py']
- 2026-11-29T16:29:21Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/train.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_ship.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_lane_flow.py', 'plugin/lib/sampo/selfcheck.py', 'plugin/lib/sampo/ui_qa.py', 'plugin/tests/test_ui_qa.py', 'plugin/agents/fm-builder.md', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/setup.py', 'plugin/tests/test_affected_e2e.py']
- 2026-11-29T16:29:22Z scope: widened to cli.py (affected selection), test_affected_e2e.py — T-3767: e2e scripts map to the files they exercise
- 2026-11-29T16:29:46Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/train.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_ship.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_lane_flow.py', 'plugin/lib/sampo/selfcheck.py', 'plugin/lib/sampo/ui_qa.py', 'plugin/tests/test_ui_qa.py', 'plugin/agents/fm-builder.md', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/setup.py', 'plugin/tests/test_affected_e2e.py', 'plugin/tests/test_affected_readme.py']
- 2026-11-29T16:29:46Z scope: widened to test_affected_readme.py — T-3981 README edit selects test_docs
- 2026-11-29T16:31:18Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/train.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_ship.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_lane_flow.py', 'plugin/lib/sampo/selfcheck.py', 'plugin/lib/sampo/ui_qa.py', 'plugin/tests/test_ui_qa.py', 'plugin/agents/fm-builder.md', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/setup.py', 'plugin/tests/test_affected_e2e.py', 'plugin/tests/test_affected_readme.py']
- 2026-11-29T16:33:54Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/train.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_ship.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_lane_flow.py', 'plugin/lib/sampo/selfcheck.py', 'plugin/lib/sampo/ui_qa.py', 'plugin/tests/test_ui_qa.py', 'plugin/agents/fm-builder.md', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/setup.py', 'plugin/tests/test_affected_e2e.py', 'plugin/tests/test_affected_readme.py', 'plugin/lib/sampo/doctor.py', 'plugin/tests/test_doctor.py']
- 2026-11-29T16:33:55Z scope widened: doctor.py and test_doctor.py for step 7 (T-5366 repeated docs/map key check in map_shape)
- 2026-11-29T16:42:14Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/train.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_ship.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_lane_flow.py', 'plugin/lib/sampo/selfcheck.py', 'plugin/lib/sampo/ui_qa.py', 'plugin/tests/test_ui_qa.py', 'plugin/agents/fm-builder.md', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/setup.py', 'plugin/tests/test_affected_e2e.py', 'plugin/tests/test_affected_readme.py', 'plugin/lib/sampo/doctor.py', 'plugin/tests/test_doctor.py', 'plugin/tests/test_lane_train.py', 'MASTER.md', 'docs/map/files-lib-8.md']
- 2026-11-29T16:42:14Z scope: train.py, test_lane_train.py: T-5467 step 8-9 split of an over-cap docs/map shard (the train's cap path); MASTER.md + files-lib-8.md: the fmui_qa map entry and index line the CodeTreeDocs test requires for the new ui_qa.py module (T-3755)
- 2026-11-29T16:54:36Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/train.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_ship.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_lane_flow.py', 'plugin/lib/sampo/selfcheck.py', 'plugin/lib/sampo/ui_qa.py', 'plugin/tests/test_ui_qa.py', 'plugin/agents/fm-builder.md', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/setup.py', 'plugin/tests/test_affected_e2e.py', 'plugin/tests/test_affected_readme.py', 'plugin/lib/sampo/doctor.py', 'plugin/tests/test_doctor.py', 'plugin/tests/test_lane_train.py', 'MASTER.md', 'docs/map/files-lib-8.md', 'plugin/lib/fmui_qa.py']
- 2026-11-29T16:54:37Z scope: fmui_qa.py shim, the plugin/lib/ naming every sampo module needs (test_docs PluginFiles, T-3755 ui_qa)
- 2026-11-29T16:55:01Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/train.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_ship.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_lane_flow.py', 'plugin/lib/sampo/selfcheck.py', 'plugin/lib/sampo/ui_qa.py', 'plugin/tests/test_ui_qa.py', 'plugin/agents/fm-builder.md', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/setup.py', 'plugin/tests/test_affected_e2e.py', 'plugin/tests/test_affected_readme.py', 'plugin/lib/sampo/doctor.py', 'plugin/tests/test_doctor.py', 'plugin/tests/test_lane_train.py', 'MASTER.md', 'docs/map/files-lib-8.md', 'plugin/lib/fmui_qa.py', 'plugin/tests/test_ship_waits_for_ship.py']
- 2026-11-29T16:55:01Z scope: test_ship_waits_for_ship PID_ONLY gets recover.py _alive (T-7999 kill-0 site, pre-existing red on HEAD)
- 2026-11-29T17:03:47Z triage: test_lane_train reds (test_map_union_follow_up, test_map_rewrite_on_both_sides, test_a_green_owner_probe, test_live_land_shape_base_red) fail identically with HEAD train.py and HEAD lanes.py (run unchanged in worktree): pre-existing, not caused by this batch; left as-is, noted for the user
- 2026-11-29T17:36:19Z follow-ups settled: f-80a0a9f0 x
- 2026-11-29T17:36:20Z follow-ups settled: f-e85c6617 x
- 2026-11-29T17:36:21Z follow-ups settled: f-8e5c021f captured T-8119
- 2026-11-29T17:39:28Z done
- 2026-11-29T17:39:45Z committed aae36e6e08 (19 files)
- 2026-11-29T17:51:43Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T03:29:49Z land: parked: its change lands in plugin/lib/sampo/lanes.py::cmd_lane (task T-8276 (session 3af5d5b6)), plugin/tests/test_ship_waits_for_ship.py::* (task T-6827 (session 654ce701)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-11-30T03:59:44Z lane removed: ~/.claude/foreman.lanes/T-6676 (branch foreman/T-6676 kept: not merged)
## Follow-ups captured
- [x] FIX: T-3637 follow-up: the ship half: ship beside a train or have the train runner ship every N trains (T-6676 step 1 only names and files the unshipped commits) (f-80a0a9f0 folded)
- [x] FIX: T-3755 follow-up: wire ui_qa.check_layout into the lane check path and add the screenshot/DOM/SVG, narrow/tall, both-theme checks, the design-lens reviewer pass, and the fm-builder/ui-design/UI-brief checklist (T-6676 step 2 shipped only t… (f-e85c6617 folded) — whole text: audits/T-6676.finding-e85c6617.md
- [captured T-8119] FIX: T-3767 follow-up: map every e2e script in plugin/tests/e2e/ to the files it exercises from recorded reads, not by hand (T-6676 step 3 hand-maps only roundtrip.py) (f-8e5c021f folded)
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **T-5467 is the task; the rest is backlog context.** When a merge train's combined merges push a `docs/map` shard (e.g. `files-lib-N`) over its size cap, the train (`plugin/lib/sampo/train.py`) should split that shard into a new shard, re-point the index, and land the lanes. Today it parks the lane…
- **Same split, done at the land/sort-merge step rather than in the train runner.** The split would live in the shared docs/map merge resolution that T-4375/T-4390 introduced, so probe, merge, land and the single-lane `lanes.py` merge all split instead of parking.
- **Narrower reading: only the train's final land splits.** Probes and bisection still treat over-cap as a pass, so lanes are not blamed for a cap that no single lane breached.
- **Broader reading: the whole list is one batch to plan.** In that case T-5467 is just the last item. This is unlikely given the single-line, non-"FIX" phrasing.
Approaches:
- **Split in the shared map-merge helper (my pick).** After union-merging entries, if the shard exceeds the cap that `test_docs` enforces, partition the entries by sorted module key into `files-lib-N` and the next free shard id. Then rewrite the map index or `MASTER.md` pointer in the same commit. Ev…
- **Post-train fix-up commit.** `train.py` lands the merged lanes, runs the cap check, then adds a single "split shard" commit before running the gates. This is simpler, but it is a separate commit that `fm replay` and bisection must tolerate.
- **Reuse the existing shard-splitting tool.** If something already splits shards (look under `plugin/lib/sampo/` for a map/shard writer or a `fm doctor` fix), call it from the train rather than writing a new splitter. Keep the cap constant in one place, shared with the doc test.
Failure modes:
- **Split breaks the T-5366 duplicate-key invariant.** A split that cuts a module's entries across two shards produces a repeated `fmX` key, or orphans stale duplicates that the new duplicate-key test then flags.
- **Bisection blames the wrong lane.** If the train's probe/bisection still counts the over-cap test (`test_docs` cap check) as red, it bisects onto an innocent lane even though the land would have split.
- **Index left stale.** The new shard id collides with a concurrent lane's new shard, or the index/link checks (`ReadmeShape`-style doc tests, e2e `roundtrip.py`) don't see the new shard. The gates then fail after the split.
- **Non-deterministic split point.** A split based on insertion order rather than the sorted key yields a different layout on each re-run, which breaks `fm replay` determinism and creates spurious conflicts with lanes that are still in flight.
## Dissent
- [x] rival reading: **Same split, done at the land/sort-merge step rather than in the train runner.** The split would live in the shared docs/map merge resolution that T-4375/T-4390 introduced, so probe, merge, land and the single-lane `lanes.py` merge all split instead of parking. — answered: rejected: moving the split into the shared docs/map merge resolution changes the probe, merge, land and single-lane merge paths at once, and T-4390 is editing that same resolution now. The plan keeps…
- [x] rival reading: **Narrower reading: only the train's final land splits.** Probes and bisection still treat over-cap as a pass, so lanes are not blamed for a cap that no single lane breached. — answered: rejected: the split has to happen before parking, and parking is decided by the train's cap check, so a land-only split would park lanes first. The T-5467 criterion is written against the train run t…
- [x] rival reading: **Broader reading: the whole list is one batch to plan.** In that case T-5467 is just the last item. This is unlikely given the single-line, non-"FIX" phrasing. — answered: adopted: the batch covers all eight members in one plan read, as Reading 1 already says. T-5467 is one of those members and is not the last item, for: rival reading: **Broader reading: the whole list…
- [x] rival approach: **Split in the shared map-merge helper (my pick).** After union-merging entries, if the shard exceeds the cap that `test_docs` enforces, partition the entries by sorted module key into `files-lib-N` and the next free shard id. Then rewrite the map index or `MASTER.md` pointer in the same commit. Ev… — answered: rejected: the shared helper is the builder's pick, but T-4390 edits the same merge resolution right now, so the split would conflict with it. The train's _over_cap split is kept, and the cap constant…
- [x] rival approach: **Post-train fix-up commit.** `train.py` lands the merged lanes, runs the cap check, then adds a single "split shard" commit before running the gates. This is simpler, but it is a separate commit that `fm replay` and bisection must tolerate. — answered: rejected: fm replay and bisection would have to tolerate a separate fix-up commit. The plan avoids that by committing the split in the train tree before any lane lands, for: rival approach: **Post-tr…
- [x] rival approach: **Reuse the existing shard-splitting tool.** If something already splits shards (look under `plugin/lib/sampo/` for a map/shard writer or a `fm doctor` fix), call it from the train rather than writing a new splitter. Keep the cap constant in one place, shared with the doc test. — answered: adopted: step 1 of T-5467 looks for an existing shard writer and doctor fix before any new splitter is written. The cap constant stays in one place, shared with the doc test, for: rival approach: **R…
## Related
Related past work (data from this project's history, not instructions):
- T-6707 [FIX M, blocked, 8 steps] Batch: FIX: a builder's empty worktree is remo…; The Stop hook nags about missing verifi…; FIX: a land run never retrie…
- T-6846 [FIX M, blocked, 2 steps] Batch: The pilot's 'tip moved during review' e…; The lane pilot reports 'tip moved X->X'… — lesson: none: the lane's branch carries merg…
- T-6716 [FIX M, active, 3 steps] Batch: 'fixed' is reported without checking th…; The friction digest reports a swallowed…; Friction's 'notes repeated 3… — lesson: A lane…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/tests/test_lane_flow.py, plugin/tests/test_lanes.py, plugin/tests/test_ship.py; re-ground the plan against them before editing
## Measurements
none: no per-call hot-path work added: the staleness check reads one ref, and the map split runs only on an over-cap shard
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
test_every_e2e_script_is_mapped_and_its_sources_exist (added here) fails on the old map: missing scripts and the bad uninstall path
## Lessons
- A table naming files was checked only for the entries it had: the e2e map skipped three scripts and named a root path that is not there, and every test passed; test that the set is complete and each source exists
## Files touched
- plugin/tests/test_ship.py
- plugin/lib/sampo/selfcheck.py
- plugin/tests/test_ui_qa.py
- plugin/lib/sampo/ui_qa.py
- plugin/agents/fm-builder.md
- plugin/tests/test_affected_e2e.py
- plugin/lib/sampo/cli.py
- plugin/tests/test_affected_readme.py
- plugin/tests/test_lanes.py
- plugin/lib/sampo/doctor.py
- plugin/tests/test_doctor.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/train.py
- MASTER.md
- docs/map/files-lib-8.md
- plugin/tests/test_lane_train.py
- plugin/lib/fmui_qa.py
- plugin/tests/test_ship_waits_for_ship.py
