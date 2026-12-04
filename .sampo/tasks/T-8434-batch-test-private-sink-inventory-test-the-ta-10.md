---
id: T-8434
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/tests/test_private_sink_inventory.py, plugin/lib/sampo/sinks.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/custompanels.py, plugin/lib/sampo/lanes.py, plugin/tests/test_push_scope.py, plugin/tests/test_train.py, plugin/tests/test_ui.py, plugin/tests/test_close_fields_trailer.py, plugin/skills/directions/SKILL.md]
depends_on: []
source: discovered
created: 2026-11-29T23:28:09Z
updated: 2026-12-03T13:45:23Z
asked: derived
batch: [T-7640, T-7973]
planned_by: run-plan
plan_verify: [python3 -m unittest plugin.tests.test_lanepilot_trigger]
base: a839afdf9a5b81b5e101aaf1f77000696283c6c4
base_tree: 8a935081048c22aae0e56ab0771fa9645f208fae
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-30T05:27:23Z
plan0_scope: [plugin/tests/test_private_sink_inventory.py, plugin/lib/sampo/sinks.py]
builder_model: haiku
run_kept: ~/.claude/foreman.lanes/T-8434
recoveries: [run_unfinished@2026-11-30T16:40:03Z, run_unfinished@2026-11-30T21:21:44Z]
pilot_for: tip:73d6e265b1c9020ae6929d8e050eb7a482da7127
review_tree: 46b9e68aa581
deferred_to: T-9126
deferred_tree: 46b9e68aa581
reviewed_tip: 765c0a51417d3f29cf1223934bf0725dc11da693
ptier: normal
ptier_why: agent-driving prose: plugin/skills/directions/SKILL.md
accepted_tip: 765c0a51417d3f29cf1223934bf0725dc11da693
accepted_at: 1796080808.5
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: tip:73d6e265b1c9020ae6929d8e050eb7a482da7127
pilot_done_tip: 73d6e265b1c9020ae6929d8e050eb7a482da7127
pilot_done_at: 2026-11-30T23:20:09Z
lane_stop: merged 2026-12-01T01:26:59Z
verified: strong
unproven: [meaning]
---
# Batch: test_private_sink_inventory test_the_ta…; 10 test classes red on trunk 1bd777af0 …
## Raw request
> T-7640: FIX: test_private_sink_inventory test_the_target_the_walk_cannot_place_does_not_grow is red on trunk 6e5f75357: 246 unclassified sinks vs UNCLASSIFIED_MAX 242; T-6321 adds none (same set before and after)
> T-7973: FIX: 10 test classes red on trunk 1bd777af0 under the test_t prefix sweep (test_cli test_board_verbs test_t; same failures on a git-archive export of the base): test_private_sink_inventory.PrivateSinkInventory.test_the_target_the_walk_cannot_place_does_not_grow; test_child_launch.LaunchSites.test_the_lists_hold_no_stale_site_and_every_reason_is_a_sentence; test_moons_scale.KeepGrow; test_train.ExcuseSitesKnownRed; test_perf_cost.DegradeOnPace; test_ui.UiView.test_the_pane_reads_the_board_layouts_order_hidden_panels_and_spans; test_push_scope.HeldLine; test_push_scope.PushRefused; test_close_fields_trailer.ContractAsksForTrailers; test_taste_ledger.Surfaces
## Interpretation
Replanned 2026-11-30 05:10 CST from the 4000-test trunk run on 735d467bfb. Reading 1: commit the private-sink fix already in the lane (step 1), then fix the five trunk-red classes no other task owns, one step each, each with its own root cause: test_push_scope (ImportError at line 9), test_train.ExcuseSitesKnownRed (cli.py _no_target_smoke), test_ui.UiView (board layout order, hidden panels, spans), test_close_fields_trailer stacked lane ('active' != 'done'), test_taste_ledger.Surfaces (directions skill text). Reading 2: the whole old test_t sweep; ruled out because T-8761 owns MapRoom, T-8773 owns UiCost, KalevalaGiant, DegradeOnPace and drive_wait_requeue, the T-8214 hand close owns test_serve.PlanGate, and test_watchdog.Ticks went green on the rerun. These classes are now in scope: do not block over distinct root causes.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-7640: test_private_sink_inventory test_the_target_the_walk_cannot_place_does_not_grow is red… works — verify with `python3 plugin/tests/run.py test_private_sink_inventory -k test_the_target_the_walk_cannot_place_does_not_grow`
- [x] test_push_scope imports and is green — verify with `python3 plugin/tests/run.py test_push_scope`
- [x] test_train.ExcuseSitesKnownRed is green — verify with `python3 plugin/tests/run.py test_train.ExcuseSitesKnownRed`
- [x] test_ui.UiView is green — verify with `python3 plugin/tests/run.py test_ui.UiView`
- [x] test_close_fields_trailer is green — verify with `python3 plugin/tests/run.py test_close_fields_trailer`
- [x] test_taste_ledger.Surfaces is green — verify with `python3 plugin/tests/run.py test_taste_ledger.Surfaces`
## Non-goals
## Approach (options → choice → why)
1. use what exists: correct the stale UNCLASSIFIED_MAX in the private sink inventory and fix the other nine red classes under the test_t sweep where their failures match the base export. fails if: the 246 unclassified sinks include new code that needs a real classification, not a count change. 2. do less: fix T-7640 only and leave the nine other classes (T-7973); likely outcome: the T-7973 criterion stays red. 3. revert the trunk to the 6e5f75357 inventory state; fails if: later commits depend on the grown sink set and the revert breaks them. Choice 1 (60%): the failing inventory count is the only known cause, the T-7973 failures match a git-archive export of the base, and one gate run covers both members.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/headroom.py, docs/map/files-lib-8.md, plugin/lib/sampo/cli.py, plugin/tests/test_sinks.py, CHANGELOG.md; past FIXes T-7903.
## Execution prompt
## Steps
1. [x] T-7640: test_private_sink_inventory test_the_target_the_walk_cannot_place_does_not_grow is red…
2. [x] Merge trunk into the lane, commit the private-sink fix already there; then test_push_scope imports when run alone (sys.path before from sampo import) and is green
3. [x] ExcuseSitesKnownRed: cli.py _no_target_smoke (cf38d17fd0, T-7044) uses c.is_own_test, or ALLOW lists it with its reason
4. [x] UiView: the pane reads the board layout's order, hidden panels and spans again (bisect the turning commit)
5. [x] close_fields_trailer: a stacked lane closes done and takes no lower lane's trailers
6. [x] taste_ledger.Surfaces: the directions skill names the user-only looks keep/revert command the test quotes
7. [x] Run the six classes and the repo-shape set together; green
## Resume here
## Docs impact
plugin/skills/directions/SKILL.md (its ledger sentence names the keep and revert commands)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_private_sink_inventory -k test_the_target_the_walk_cannot_place_does_not_grow 2>&1 | tail -60` → ✗ exit 1 · Ran 1 tests in 51.6s (1 jobs, 16 at a time; slowest: PrivateSinkInventory 23s; cpu 27.0 s) / FAILED (1 classes: test_private_sink_inventory.PrivateSinkInventory) [ran] [tree c3bab3f74f21] [world c30dcdb9a4] (2026-11-30T05:28:37Z)
- (step 1) `python3 plugin/tests/run.py test_private_sink_inventory` → exit 0 · Ran 0 tests in 13.8s (0 jobs, 16 at a time; slowest: ; cpu 12.9 s); 12 more green in the cache / OK [ran] [tree ac3cfbd81672] [world c30dcdb9a4] (2026-11-30T05:34:48Z)
- (ac 2) `python3 plugin/tests/run.py test_push_scope 2>&1 | tail -60` → ✗ exit 1 (never ran: the test module test_push_scope couldn't import) · Ran 4 tests in 74.3s (4 jobs, 16 at a time; slowest: ScopeLine 0s, HeldLine 0s, PushRefused 0s; cpu 6.1 s; waited 61 s of 74 s wall for a slot (82%), 89 s summed over jobs) / FAILED (4 classes: test_push_scope.PushHeld, test_push_scope.ScopeLine, test_push_scope.PushRefused, test_push_scope.HeldLine) [ran] [tree dcf41ca3cc21] [world c30dcdb9a4] (2026-11-30T21:26:53Z)
- (ac 2) `python3 plugin/tests/run.py test_push_scope 2>&1 | tail -25` → exit 0 · Ran 11 tests in 39.0s (4 jobs, 16 at a time; slowest: HeldLine 1s, PushHeld 0s, PushRefused 0s; cpu 12.9 s; waited 20 s of 39 s wall for a slot (51%), 67 s summed over jobs) / OK [ran] [tree f32dc7b33b59] [world c30dcdb9a4] (2026-11-30T21:27:44Z)
- (step 2) `python3 plugin/tests/run.py test_push_scope 2>&1 | tail -25` → exit 0 · Ran 11 tests in 39.0s (4 jobs, 16 at a time; slowest: HeldLine 1s, PushHeld 0s, PushRefused 0s; cpu 12.9 s; waited 20 s of 39 s wall for a slot (51%), 67 s summed over jobs) / OK [ran] [tree f32dc7b33b59] [world c30dcdb9a4] (2026-11-30T21:27:44Z)
- (step 2) `python3 plugin/tests/run.py test_push_scope` → exit 0 · Ran 0 tests in 11.4s (0 jobs, 16 at a time; slowest: ; cpu 5.6 s); 11 more green in the cache / OK [ran] [tree f32dc7b33b59] [world c30dcdb9a4] (2026-11-30T21:27:59Z)
- (step 3) `python3 plugin/tests/run.py test_train.ExcuseSitesKnownRed` → ✗ exit 1 · Ran 5 tests in 39.6s (1 jobs, 16 at a time; slowest: ExcuseSitesKnownRed 9s; cpu 18.1 s) / FAILED (1 classes: test_train.ExcuseSitesKnownRed) [ran] [tree f32dc7b33b59] [world c30dcdb9a4] (2026-11-30T21:28:42Z)
- (ac 3) `python3 plugin/tests/run.py test_train.ExcuseSitesKnownRed 2>&1 | tail -3` → exit 0 · Ran 5 tests in 33.8s (5 jobs, 16 at a time; slowest: ExcuseSitesKnownRed.test_the_allowlist_holds_no_stale_or_reasonless_entry 2s, ExcuseSitesKnownRed.test_every_function_that_excuses_a_red_consults_the_lanes_own_tests_or_says_why_not 2s, ExcuseSitesKnownRed.test_the_named_excuse_sites_each_consult_the_lanes_own_tests 2s; cpu 25.4 s; waited 7 s of 34 s wall for a slot (21%), 18 s summed over jobs) / OK [ran] [tree 20c047f16682] [world c30dcdb9a4] (2026-11-30T21:30:31Z)
- (step 3) `python3 plugin/tests/run.py test_train.ExcuseSitesKnownRed` → exit 0 · Ran 0 tests in 19.2s (0 jobs, 16 at a time; slowest: ; cpu 13.0 s); 5 more green in the cache / OK [ran] [tree 20c047f16682] [world c30dcdb9a4] (2026-11-30T21:30:53Z)
- (ac 4) `python3 plugin/tests/run.py test_ui.UiView 2>&1 | grep -v "^$" | tail -40` → ✗ exit 1 · Ran 28 tests in 71.6s (28 jobs, 16 at a time; slowest: UiView.test_the_board_panels_read_a_cache_a_detached_run_refreshes 7s, UiView.test_a_sampo_command_shows_on_the_next_poll_not_the_next_board_cache 5s, UiView.test_today_done_counts_tasks_closed_today 5s; cpu 35.6 s; waited 41 s of 72 s wall for a slot (57%), 294 s summed over jobs) / FAILED (1 classes: test_ui.UiView.test_the_pane_reads_the_board_layouts_order_hidden_panels_and_spans) [ran] [tree 20c047f16682] [world c30dcdb9a4] (2026-11-30T21:32:15Z)
- (ac 4) `python3 plugin/tests/run.py test_ui.UiView 2>&1 | tail -2` → exit 0 · OK [ran] [tree d9ba0df4e9ba] [world c30dcdb9a4] (2026-11-30T21:33:30Z)
- (step 4) `python3 plugin/tests/run.py test_ui.UiView 2>&1 | tail -2` → exit 0 · OK [ran] [tree d9ba0df4e9ba] [world c30dcdb9a4] (2026-11-30T21:33:30Z)
- (step 4) `python3 plugin/tests/run.py test_ui.UiView` → exit 0 · Ran 0 tests in 26.9s (0 jobs, 16 at a time; slowest: ; cpu 13.3 s); 28 more green in the cache / OK [ran] [tree d9ba0df4e9ba] [world c30dcdb9a4] (2026-11-30T21:34:00Z)
- (ac 6) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_taste_ledger.Surfaces 2>&1 | grep -v "^$" | grep -B3 -A12 "^FAIL\|^ERROR" | head -50` → ✗ exit 1 · Ran 1 tests in 26.3s (1 jobs, 16 at a time; slowest: Surfaces 0s; cpu 1.6 s; waited 23 s of 26 s wall for a slot (88%), 23 s summed over jobs) / FAILED (1 classes: test_taste_ledger.Surfaces) [ran] [tree fa62f5f17b23] [world c30dcdb9a4] (2026-11-30T21:47:11Z)
- (step 6) `python3 plugin/tests/run.py test_taste_ledger.Surfaces` → exit 0 · Ran 0 tests in 7.4s (0 jobs, 16 at a time; slowest: ; cpu 3.0 s); 1 more green in the cache / OK [ran] [tree c56d9a35ffc2] [world c30dcdb9a4] (2026-11-30T21:48:29Z)
- (step 5) `python3 plugin/tests/run.py test_close_fields_trailer` → exit 0 · Ran 22 tests in 79.6s (20 jobs, 16 at a time; slowest: CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 22s, CloseFieldsTrailer.test_a_cached_draftable_refusal_from_older_code_is_retried_at_once 15s, CloseFieldsTrailer.test_an_m_lane_owing_only_draftable_lines_closes_with_drafted_ones 15s; cpu 73.4 s; waited 34 s of 80 s wall for a slot (43%), 314 s summed over jobs); 6 more green in the cache / OK [ran] [tree e67e85605b21] [world c30dcdb9a4] (2026-11-30T22:10:10Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 46b9e68aa581] (2026-11-30T23:20:01Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 46b9e68aa581] (2026-11-30T23:20:02Z)
- (audit intent) `fm audit run (findings deferred to T-9126)` → ok [tree 46b9e68aa581] (2026-11-30T23:20:02Z)
- (audit edge) `fm audit run (findings deferred to T-9126)` → ok [tree 46b9e68aa581] (2026-11-30T23:20:03Z)
- (audit maintainer) `fm audit run (findings deferred to T-9126)` → ok [tree 46b9e68aa581] (2026-11-30T23:20:04Z)
- (ac 1) `python3 plugin/tests/run.py test_private_sink_inventory -k test_the_target_the_walk_cannot_place_does_not_grow` → ✗ exit 1 · Ran 1 tests in 53.5s (1 jobs, 14 at a time; slowest: PrivateSinkInventory 30s; cpu 23.1 s; waited 20 s of 53 s wall for a slot (37%), 20 s summed over jobs) / FAILED (1 classes: test_private_sink_inventory.PrivateSinkInventory) [ran] [tree 5c9610a6468b] [world c30dcdb9a4] (2026-12-02T03:01:51Z)
- (ac 2) `python3 plugin/tests/run.py test_push_scope` → exit 0 · Ran 11 tests in 32.8s (4 jobs, 14 at a time; slowest: HeldLine 1s, ScopeLine 0s, PushRefused 0s; cpu 7.5 s; waited 20 s of 33 s wall for a slot (61%), 80 s summed over jobs) / OK [ran] [tree 5c9610a6468b] [world c30dcdb9a4] (2026-12-02T03:01:51Z)
- (ac 3) `python3 plugin/tests/run.py test_train.ExcuseSitesKnownRed` → exit 0 · Ran 5 tests in 43.4s (5 jobs, 14 at a time; slowest: ExcuseSitesKnownRed.test_the_base_red_put_back_and_the_base_split_ask_the_lane_not_a_frozen_list 2s, ExcuseSitesKnownRed.test_the_allowlist_holds_no_stale_or_reasonless_entry 2s, ExcuseSitesKnownRed.test_the_named_excuse_sites_each_consult_the_lanes_own_tests 2s; cpu 19.9 s; waited 19 s of 43 s wall for a slot (44%), 59 s summed over jobs) / OK [ran] [tree 5c9610a6468b] [world c30dcdb9a4] (2026-12-02T03:01:51Z)
- (ac 4) `python3 plugin/tests/run.py test_ui.UiView` → exit 0 · Ran 28 tests in 64.9s (28 jobs, 14 at a time; slowest: UiView.test_the_board_panels_read_a_cache_a_detached_run_refreshes 7s, UiView.test_a_sampo_command_shows_on_the_next_poll_not_the_next_board_cache 5s, UiView.test_the_inbox_lists_the_users_own_asks_first 4s; cpu 38.0 s; waited 45 s of 65 s wall for a slot (69%), 461 s summed over jobs) / OK [ran] [tree 5c9610a6468b] [world c30dcdb9a4] (2026-12-02T03:01:51Z)
- (ac 5) `python3 plugin/tests/run.py test_close_fields_trailer` → ✗ exit 1 · Ran 28 tests in 160.9s (22 jobs, 14 at a time; slowest: CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 13s, CloseFieldsTrailer.test_a_cached_draftable_refusal_from_older_code_is_retried_at_once 10s, CloseFieldsTrailer.test_trailers_older_than_the_walk_are_not_read 9s; cpu 59.5 s; waited 130 s of 161 s wall for a slot (81%), 695 s summed over jobs) / FAILED (1 classes: test_close_fields_trailer.CloseFieldsTrailer.test_a_lane_whose_tip_carries_no_trailers_is_still_a_hand_close) [ran] [tree 5c9610a6468b] [world c30dcdb9a4] (2026-12-02T03:01:51Z)
- (ac 6) `python3 plugin/tests/run.py test_taste_ledger.Surfaces` → exit 0 · Ran 1 tests in 8.4s (1 jobs, 14 at a time; slowest: Surfaces 0s; cpu 4.2 s) / OK [ran] [tree 5c9610a6468b] [world c30dcdb9a4] (2026-12-02T03:01:51Z)
- (step 7) `python3 plugin/tests/run.py test_private_sink_inventory -k test_the_target_the_walk_cannot_place_does_not_grow` → ✗ exit 1 · Ran 1 tests in 53.5s (1 jobs, 14 at a time; slowest: PrivateSinkInventory 30s; cpu 23.1 s; waited 20 s of 53 s wall for a slot (37%), 20 s summed over jobs) / FAILED (1 classes: test_private_sink_inventory.PrivateSinkInventory) [ran] [tree 5c9610a6468b] [world c30dcdb9a4] (2026-12-02T03:01:51Z)
- (ac 1) `python3 plugin/tests/run.py test_private_sink_inventory -k test_the_target_the_walk_cannot_place_does_not_grow` → ✗ exit 1 · Ran 1 tests in 30.1s (1 jobs, 14 at a time; slowest: PrivateSinkInventory 28s; cpu 23.4 s) / FAILED (1 classes: test_private_sink_inventory.PrivateSinkInventory) [ran] [tree 0533db89f0a1] [world c30dcdb9a4] (2026-12-02T05:18:23Z)
- (ac 5) `python3 plugin/tests/run.py test_close_fields_trailer` → ✗ exit 1 · Ran 28 tests in 70.0s (22 jobs, 14 at a time; slowest: CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 13s, CloseFieldsTrailer.test_a_quoted_close_line_is_not_taken 9s, CloseFieldsTrailer.test_a_bullet_close_line_is_not_taken 8s; cpu 60.2 s; waited 37 s of 70 s wall for a slot (52%), 229 s summed over jobs) / FAILED (1 classes: test_close_fields_trailer.CloseFieldsTrailer.test_a_lane_whose_tip_carries_no_trailers_is_still_a_hand_close) [ran] [tree 0533db89f0a1] [world c30dcdb9a4] (2026-12-02T05:18:23Z)
- (step 7) `python3 plugin/tests/run.py test_private_sink_inventory -k test_the_target_the_walk_cannot_place_does_not_grow` → ✗ exit 1 · Ran 1 tests in 30.1s (1 jobs, 14 at a time; slowest: PrivateSinkInventory 28s; cpu 23.4 s) / FAILED (1 classes: test_private_sink_inventory.PrivateSinkInventory) [ran] [tree 0533db89f0a1] [world c30dcdb9a4] (2026-12-02T05:18:23Z)
- (ac 1) `python3 plugin/tests/run.py test_private_sink_inventory -k test_the_target_the_walk_cannot_place_does_not_grow` → ✗ exit 1 · Ran 1 tests in 86.5s (1 jobs, 14 at a time; slowest: PrivateSinkInventory 28s; cpu 23.7 s) / FAILED (1 classes: test_private_sink_inventory.PrivateSinkInventory) [ran] [tree 4443e5af7b49] [world c30dcdb9a4] (2026-12-02T06:28:33Z)
- (ac 5) `python3 plugin/tests/run.py test_close_fields_trailer` → ✗ exit 1 · Ran 28 tests in 107.1s (22 jobs, 14 at a time; slowest: CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 12s, CloseFieldsTrailer.test_an_m_lane_owing_only_draftable_lines_closes_with_drafted_ones 8s, CloseFieldsTrailer.test_a_cached_draftable_refusal_from_older_code_is_retried_at_once 7s; cpu 60.4 s; waited 79 s of 107 s wall for a slot (74%), 496 s summed over jobs) / FAILED (1 classes: test_close_fields_trailer.CloseFieldsTrailer.test_a_lane_whose_tip_carries_no_trailers_is_still_a_hand_close) [ran] [tree 4443e5af7b49] [world c30dcdb9a4] (2026-12-02T06:28:33Z)
- (step 7) `python3 plugin/tests/run.py test_private_sink_inventory -k test_the_target_the_walk_cannot_place_does_not_grow` → ✗ exit 1 · Ran 1 tests in 86.5s (1 jobs, 14 at a time; slowest: PrivateSinkInventory 28s; cpu 23.7 s) / FAILED (1 classes: test_private_sink_inventory.PrivateSinkInventory) [ran] [tree 4443e5af7b49] [world c30dcdb9a4] (2026-12-02T06:28:33Z)
- (ac 1) `python3 plugin/tests/run.py test_private_sink_inventory -k test_the_target_the_walk_cannot_place_does_not_grow` → ✗ exit 1 · Ran 1 tests in 124.0s (1 jobs, 14 at a time; slowest: PrivateSinkInventory 40s; cpu 24.3 s; waited 40 s of 124 s wall for a slot (33%), 40 s summed over jobs) / FAILED (1 classes: test_private_sink_inventory.PrivateSinkInventory) [ran] [tree 1c11b8a14e0f] [world c30dcdb9a4] (2026-12-02T12:14:55Z)
- (ac 5) `python3 plugin/tests/run.py test_close_fields_trailer` → ✗ exit 1 · Ran 28 tests in 77.4s (22 jobs, 14 at a time; slowest: CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 11s, CloseFieldsTrailer.test_a_cached_draftable_refusal_from_older_code_is_retried_at_once 7s, CloseFieldsTrailer.test_a_lane_whose_tip_carries_no_trailers_is_still_a_hand_close 7s; cpu 63.4 s; waited 46 s of 77 s wall for a slot (60%), 369 s summed over jobs) / FAILED (1 classes: test_close_fields_trailer.CloseFieldsTrailer.test_a_lane_whose_tip_carries_no_trailers_is_still_a_hand_close) [ran] [tree 1c11b8a14e0f] [world c30dcdb9a4] (2026-12-02T12:14:55Z)
- (step 7) `python3 plugin/tests/run.py test_private_sink_inventory -k test_the_target_the_walk_cannot_place_does_not_grow` → ✗ exit 1 · Ran 1 tests in 124.0s (1 jobs, 14 at a time; slowest: PrivateSinkInventory 40s; cpu 24.3 s; waited 40 s of 124 s wall for a slot (33%), 40 s summed over jobs) / FAILED (1 classes: test_private_sink_inventory.PrivateSinkInventory) [ran] [tree 1c11b8a14e0f] [world c30dcdb9a4] (2026-12-02T12:14:55Z)
- (ac 1) `python3 plugin/tests/run.py test_private_sink_inventory -k test_the_target_the_walk_cannot_place_does_not_grow` → ✗ exit 1 · Ran 1 tests in 81.7s (1 jobs, 14 at a time; slowest: PrivateSinkInventory 37s; cpu 25.2 s) / FAILED (1 classes: test_private_sink_inventory.PrivateSinkInventory) [ran] [tree 9c9d40b95df4] [world c30dcdb9a4] (2026-12-02T22:13:44Z)
- (ac 5) `python3 plugin/tests/run.py test_close_fields_trailer` → ✗ exit 1 · Ran 28 tests in 79.7s (22 jobs, 14 at a time; slowest: CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 9s, CloseFieldsTrailer.test_a_cached_draftable_refusal_from_older_code_is_retried_at_once 6s, CloseFieldsTrailer.test_trailers_older_than_the_walk_are_not_read 5s; cpu 65.2 s; waited 46 s of 80 s wall for a slot (57%), 291 s summed over jobs) / FAILED (1 classes: test_close_fields_trailer.CloseFieldsTrailer.test_a_lane_whose_tip_carries_no_trailers_is_still_a_hand_close) [ran] [tree 9c9d40b95df4] [world c30dcdb9a4] (2026-12-02T22:13:44Z)
- (step 7) `python3 plugin/tests/run.py test_private_sink_inventory -k test_the_target_the_walk_cannot_place_does_not_grow` → ✗ exit 1 · Ran 1 tests in 81.7s (1 jobs, 14 at a time; slowest: PrivateSinkInventory 37s; cpu 25.2 s) / FAILED (1 classes: test_private_sink_inventory.PrivateSinkInventory) [ran] [tree 9c9d40b95df4] [world c30dcdb9a4] (2026-12-02T22:13:44Z)
- (ac 1) `python3 plugin/tests/run.py test_private_sink_inventory -k test_the_target_the_walk_cannot_place_does_not_grow` → ✗ exit 1 · Ran 1 tests in 90.5s (1 jobs, 14 at a time; slowest: PrivateSinkInventory 51s; cpu 24.8 s) / FAILED (1 classes: test_private_sink_inventory.PrivateSinkInventory) [ran] [tree a9adcafdcb92] [world c30dcdb9a4] (2026-12-03T02:33:17Z)
- (ac 5) `python3 plugin/tests/run.py test_close_fields_trailer` → ✗ exit 1 · Ran 28 tests in 93.5s (22 jobs, 14 at a time; slowest: CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 12s, CloseFieldsTrailer.test_a_cached_draftable_refusal_from_older_code_is_retried_at_once 9s, CloseFieldsTrailer.test_a_trunk_merge_at_the_tip_keeps_the_trailers 8s; cpu 66.0 s; waited 59 s of 93 s wall for a slot (63%), 418 s summed over jobs) / FAILED (1 classes: test_close_fields_trailer.CloseFieldsTrailer.test_a_lane_whose_tip_carries_no_trailers_is_still_a_hand_close) [ran] [tree a9adcafdcb92] [world c30dcdb9a4] (2026-12-03T02:33:17Z)
- (step 7) `python3 plugin/tests/run.py test_private_sink_inventory -k test_the_target_the_walk_cannot_place_does_not_grow` → ✗ exit 1 · Ran 1 tests in 90.5s (1 jobs, 14 at a time; slowest: PrivateSinkInventory 51s; cpu 24.8 s) / FAILED (1 classes: test_private_sink_inventory.PrivateSinkInventory) [ran] [tree a9adcafdcb92] [world c30dcdb9a4] (2026-12-03T02:33:17Z)
- (ac 1) `python3 plugin/tests/run.py test_private_sink_inventory -k test_the_target_the_walk_cannot_place_does_not_grow` → ✗ exit 1 · Ran 1 tests in 22.9s (1 jobs, 14 at a time; slowest: PrivateSinkInventory 21s; cpu 21.2 s) / FAILED (1 classes: test_private_sink_inventory.PrivateSinkInventory) [ran] [tree 9381bab070d3] [world c30dcdb9a4] (2026-12-03T04:08:53Z)
- (ac 5) `python3 plugin/tests/run.py test_close_fields_trailer` → ✗ exit 1 · Ran 28 tests in 43.3s (22 jobs, 14 at a time; slowest: CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 5s, CloseFieldsTrailer.test_a_cached_draftable_refusal_from_older_code_is_retried_at_once 4s, CloseFieldsTrailer.test_trailers_older_than_the_walk_are_not_read 4s; cpu 59.5 s; waited 23 s of 43 s wall for a slot (53%), 173 s summed over jobs) / FAILED (1 classes: test_close_fields_trailer.CloseFieldsTrailer.test_a_lane_whose_tip_carries_no_trailers_is_still_a_hand_close) [ran] [tree 9381bab070d3] [world c30dcdb9a4] (2026-12-03T04:08:53Z)
- (step 7) `python3 plugin/tests/run.py test_private_sink_inventory -k test_the_target_the_walk_cannot_place_does_not_grow` → ✗ exit 1 · Ran 1 tests in 22.9s (1 jobs, 14 at a time; slowest: PrivateSinkInventory 21s; cpu 21.2 s) / FAILED (1 classes: test_private_sink_inventory.PrivateSinkInventory) [ran] [tree 9381bab070d3] [world c30dcdb9a4] (2026-12-03T04:08:53Z)
- (ac 1) `python3 plugin/tests/run.py test_private_sink_inventory -k test_the_target_the_walk_cannot_place_does_not_grow` → ✗ exit 1 · Ran 1 tests in 231.2s (1 jobs, 14 at a time; slowest: PrivateSinkInventory 131s; cpu 27.7 s; waited 40 s of 231 s wall for a slot (17%), 40 s summed over jobs) / FAILED (1 classes: test_private_sink_inventory.PrivateSinkInventory) [ran] [tree 07c8d01cc3c5] [world c30dcdb9a4] (2026-12-03T06:59:35Z)
- (ac 5) `python3 plugin/tests/run.py test_close_fields_trailer` → ✗ exit 1 · Ran 28 tests in 899.0s (22 jobs, 14 at a time; slowest: CloseFieldsTrailer.test_trailers_older_than_the_walk_are_not_read 216s, CloseFieldsTrailer.test_a_cached_draftable_refusal_from_older_code_is_retried_at_once 41s, CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 22s; cpu 95.2 s; waited 836 s of 899 s wall for a slot (93%), 4698 s summed over jobs) / FAILED (1 classes: test_close_fields_trailer.CloseFieldsTrailer.test_a_lane_whose_tip_carries_no_trailers_is_still_a_hand_close) [ran] [tree 07c8d01cc3c5] [world c30dcdb9a4] (2026-12-03T06:59:35Z)
- (step 7) `python3 plugin/tests/run.py test_private_sink_inventory -k test_the_target_the_walk_cannot_place_does_not_grow` → ✗ exit 1 · Ran 1 tests in 231.2s (1 jobs, 14 at a time; slowest: PrivateSinkInventory 131s; cpu 27.7 s; waited 40 s of 231 s wall for a slot (17%), 40 s summed over jobs) / FAILED (1 classes: test_private_sink_inventory.PrivateSinkInventory) [ran] [tree 07c8d01cc3c5] [world c30dcdb9a4] (2026-12-03T06:59:35Z)
- (ac 1) `python3 plugin/tests/run.py test_private_sink_inventory -k test_the_target_the_walk_cannot_place_does_not_grow` → exit 0 · Ran 1 tests in 16.1s (1 jobs, 16 at a time; slowest: PrivateSinkInventory 15s; cpu 15.8 s) / OK [ran] [tree d50810b28984] [world c30dcdb9a4] (2026-12-03T13:05:03Z)
- (ac 5) `python3 plugin/tests/run.py test_close_fields_trailer` → exit 0 · Ran 19 tests in 46.2s (19 jobs, 16 at a time; slowest: CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 7s, CloseFieldsTrailer.test_a_cached_draftable_refusal_from_older_code_is_retried_at_once 5s, CloseFieldsTrailer.test_an_m_lane_owing_only_draftable_lines_closes_with_drafted_ones 4s; cpu 62.3 s; waited 20 s of 46 s wall for a slot (44%), 166 s summed over jobs); 9 more green in the cache / OK [ran] [tree d50810b28984] [world c30dcdb9a4] (2026-12-03T13:05:03Z)
- (step 7) `python3 plugin/tests/run.py test_private_sink_inventory -k test_the_target_the_walk_cannot_place_does_not_grow` → exit 0 · Ran 1 tests in 16.1s (1 jobs, 16 at a time; slowest: PrivateSinkInventory 15s; cpu 15.8 s) / OK [ran] [tree d50810b28984] [world c30dcdb9a4] (2026-12-03T13:05:03Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 765c0a5141)` → as recorded before the merge, after lane tip 765c0a5141 [tree d50810b28984] (2026-12-03T13:05:03Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 765c0a5141)` → as recorded before the merge, after lane tip 765c0a5141 [tree d50810b28984] (2026-12-03T13:05:03Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 765c0a5141)` → as recorded before the merge, after lane tip 765c0a5141 [tree d50810b28984] (2026-12-03T13:05:03Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 765c0a5141)` → as recorded before the merge, after lane tip 765c0a5141 [tree d50810b28984] (2026-12-03T13:05:03Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 765c0a5141)` → as recorded before the merge, after lane tip 765c0a5141 [tree d50810b28984] (2026-12-03T13:05:03Z)
## Log
- 2026-11-29T23:28:09Z created
- 2026-11-30T05:25:49Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T05:26:07Z planning pass: scope plugin/tests/test_private_sink_inventory.py, plugin/lib/sampo/sinks.py
- 2026-11-30T05:27:19Z lane: ~/.claude/foreman.lanes/T-8434 on foreman/T-8434
- 2026-11-30T05:27:23Z focused
- 2026-11-30T05:27:23Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-30T05:27:35Z focused
- 2026-11-30T05:33:22Z set scope=['plugin/tests/test_private_sink_inventory.py', 'plugin/lib/sampo/sinks.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/custompanels.py']
- 2026-11-30T05:33:24Z scope widened: hooks.py (memo path helper so the walk places the two lane-start memo writes) and custompanels.py (route the panel defs and the SVG preview writes through redact_local: both repo-bound and unrouted, the walk's first test). Needed for the trunk-red test_every_write_bound + ratchet, T-7640/T-7973 batch
- 2026-11-30T06:20:10Z blocked: Step 1 (T-7640) done: test_private_sink_inventory green (12/12) after routing the two repo-bound custompanels writes through redact_local and a _memo_path helper in hooks.py; evidence recorded. Step 2 (T-7973) not done: the test_t sweep is 13-14 red classes, and the same classes fail with my two files reverted to base ea8e463860 (run in-lane, not a clean export): test_watch.UiCost, test_kalevala_giant, test_map_room (MASTER.md room 9640 < 10000), test_push_scope (ImportError + PushRefused/PushHeld/ScopeLine/HeldLine), test_taste_ledger.Surfaces, test_close_fields_trailer, test_serve.PlanGate, test_drive_wait_requeue, test_perf_cost.DegradeOnPace, test_ui.UiView, test_watchdog.Ticks. Each has a distinct root cause outside this brief's scope (sinks.py, test_private_sink_inventory.py). Needs its own tasks per subsystem; the lane keeps the uncommitted step-1 edits in hooks.py and custompanels.py
- 2026-11-30T11:13:39Z unblocked: replanned to the six classes still red on 735d467bfb that no other task owns, one step per class
- 2026-11-30T11:13:40Z set priority=urgent
- 2026-11-30T11:14:16Z criterion 2 verify: `python3 plugin/tests/run.py test_cli test_board_verbs test_t test_child_launch test_moons_scale test_train test_perf_cost test_ui test_push_scope test_close_fields_trailer test_taste_ledger` → `python3 plugin/tests/run.py test_push_scope`
- 2026-11-30T11:14:16Z criterion 2 text: T-7973: 10 test classes red on trunk 1bd777af0 under the test_t prefix sweep (test_cli… works → test_push_scope imports and is green
- 2026-11-30T11:14:21Z step 2 text: T-7973: 10 test classes red on trunk 1bd777af0 under the test_t prefix sweep (test_cli… → Merge trunk into the lane, commit the private-sink fix already there; then test_push_scope imports when run alone (sys.path before from sampo import) and is green
- 2026-11-30T21:23:23Z focused
- 2026-11-30T21:45:39Z set scope=['plugin/tests/test_private_sink_inventory.py', 'plugin/lib/sampo/sinks.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/custompanels.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_push_scope.py', 'plugin/tests/test_train.py', 'plugin/tests/test_ui.py', 'plugin/tests/test_close_fields_trailer.py']
- 2026-11-30T21:45:42Z scope widened: lanes.py (the stacked lane's trailer walk takes its own subject when a lower lane's CHANGELOG names no task, T-7973 close_fields_trailer), test_push_scope (imports the lib folder), test_train (no-target smoke allowlist), test_ui (bigs in the panel order)
- 2026-11-30T21:47:21Z set scope=['plugin/tests/test_private_sink_inventory.py', 'plugin/lib/sampo/sinks.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/custompanels.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_push_scope.py', 'plugin/tests/test_train.py', 'plugin/tests/test_ui.py', 'plugin/tests/test_close_fields_trailer.py', 'plugin/skills/directions/SKILL.md']
- 2026-11-30T21:47:21Z scope widened: plugin/skills/directions/SKILL.md (one sentence reads the ledger command in the form test_taste_ledger.Surfaces quotes)
- 2026-12-01T01:26:59Z merged foreman/T-8434 in merge train
- 2026-12-02T02:54:54Z steps settled (land): step 7 took criterion 1's run (python3 plugin/tests/run.py test_private_sink_inventory -k …)
- 2026-12-02T03:01:52Z land: close refused: T-8434 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_private_sink_inventory -k test_the_target_the_walk_cannot_place_does_not_grow → ✗ exit 1 · Ran 1 tests in 53.5s (1 jobs, 14 at a time; slowest: PrivateSinkInventory 30s; cpu 23.1 s; waited 20 s of 53 s wall for a slot (37%), 20 s summed over jobs) / FAILED (1 classes: test_private_sink_inventory.PrivateSinkInventory)… @ 1d737dc30c44 765c0a5141 d1724b6246f5
- 2026-12-02T05:18:24Z land: close refused: T-8434 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_private_sink_inventory -k test_the_target_the_walk_cannot_place_does_not_grow → ✗ exit 1 · Ran 1 tests in 30.1s (1 jobs, 14 at a time; slowest: PrivateSinkInventory 28s; cpu 23.4 s) / FAILED (1 classes: test_private_sink_inventory.PrivateSinkInventory); test_private_sink_inventory.PrivateSinkInventory; ac 5: python3 … @ 7b5cc99a7593 765c0a5141 42decc012e13
- 2026-12-02T06:28:34Z land: close refused: T-8434 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_private_sink_inventory -k test_the_target_the_walk_cannot_place_does_not_grow → ✗ exit 1 · Ran 1 tests in 86.5s (1 jobs, 14 at a time; slowest: PrivateSinkInventory 28s; cpu 23.7 s) / FAILED (1 classes: test_private_sink_inventory.PrivateSinkInventory); test_private_sink_inventory.PrivateSinkInventory; ac 5: python3 … @ 8a10e5696065 765c0a5141 59e25afb6dff
- 2026-12-02T12:14:56Z land: close refused: T-8434 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_private_sink_inventory -k test_the_target_the_walk_cannot_place_does_not_grow → ✗ exit 1 · Ran 1 tests in 124.0s (1 jobs, 14 at a time; slowest: PrivateSinkInventory 40s; cpu 24.3 s; waited 40 s of 124 s wall for a slot (33%), 40 s summed over jobs) / FAILED (1 classes: test_private_sink_inventory.PrivateSinkInventor… @ 01fb9724f803 765c0a5141 9a1e2ad12070
- 2026-12-02T22:13:44Z land: close refused: waiting for the project lock (last known holder: pid 1568352, took it 5.2 s ago: sampo lane land); T-8434 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_private_sink_inventory -k test_the_target_the_walk_cannot_place_does_not_grow → ✗ exit 1 · Ran 1 tests in 81.7s (1 jobs, 14 at a time; slowest: PrivateSinkInventory 37s; cpu 25.2 s) / FAILED (1 classes: test_private_sin… @ 27cf9119cbc4 765c0a5141 9e8ea7ebf0d7
- 2026-12-03T02:33:18Z land: close refused: T-8434 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_private_sink_inventory -k test_the_target_the_walk_cannot_place_does_not_grow → ✗ exit 1 · Ran 1 tests in 90.5s (1 jobs, 14 at a time; slowest: PrivateSinkInventory 51s; cpu 24.8 s) / FAILED (1 classes: test_private_sink_inventory.PrivateSinkInventory); test_private_sink_inventory.PrivateSinkInventory; ac 5: python3 … @ d920e88dfd79 765c0a5141 658827d7068b
- 2026-12-03T04:08:53Z land: close refused: T-8434 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_private_sink_inventory -k test_the_target_the_walk_cannot_place_does_not_grow → ✗ exit 1 · Ran 1 tests in 22.9s (1 jobs, 14 at a time; slowest: PrivateSinkInventory 21s; cpu 21.2 s) / FAILED (1 classes: test_private_sink_inventory.PrivateSinkInventory); test_private_sink_inventory.PrivateSinkInventory; ac 5: python3 … @ dcaf07c7e5f8 765c0a5141 d58d8f6f420a
- 2026-12-03T06:59:43Z land: close refused: T-8434 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_private_sink_inventory -k test_the_target_the_walk_cannot_place_does_not_grow → ✗ exit 1 · Ran 1 tests in 231.2s (1 jobs, 14 at a time; slowest: PrivateSinkInventory 131s; cpu 27.7 s; waited 40 s of 231 s wall for a slot (17%), 40 s summed over jobs) / FAILED (1 classes: test_private_sink_inventory.PrivateSinkInvento… @ b591164e67a6 765c0a5141 9a0e20653e24
- 2026-12-03T13:05:24Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-12-03T13:05:34Z done
- 2026-12-03T13:05:34Z land: close commit pending
- 2026-12-03T13:45:20Z committed edfdf46c83 (1 file)
- 2026-12-03T13:45:23Z land: close committed
- 2026-12-03T13:45:23Z lane removed: ~/.claude/foreman.lanes/T-8434
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6797 [CLEAN M, blocked, 2 steps] Batch: Wrapper sets outside the guard drift fr…; fastbuild.corpus and test_fast_equiv ke… — lesson: a flag after any wrapper hides the…
- T-6831 [PERFORMANCE M, active, 3 steps] Batch: Sampo task dissent resolve reprints eve…; A ship reruns the whole suite after eve…; A behind-verify sweep while … — lesson…
- T-6627 [SECURITY S, done, 2 steps] Batch: Guard: write classification never treat…; Guard: _EVAL_WORD (fmguard ~834) misses…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- the similar finished task took 2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_sinks.py
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/hooks.py; re-ground the plan against them before editing
## Close fields
CHANGELOG: Six trunk-red test classes pass again (private sinks, push scope, the train smoke excuse, UI panel order, the close trailer and the taste ledger), and a stacked lane's close takes its own subject when a lower lane names no task (T-8434)
TITLE: Trunk reds: sinks, push scope, smoke excuse, UI order (T-8434)
LESSON: A test module that imports the library must put the lib folder on sys.path before its first sampo import, or it passes only inside a full run and fails when run alone.
NUMBERS: none: the batch records test results only, with no measured before or after number.
DOCS: plugin/skills/directions/SKILL.md (its ledger sentence names the keep and revert commands)
WHY-NOT-CAUGHT: The reds surfaced only in the full trunk run under the test_t prefix sweep, so no lane gate had run these classes before they reached trunk.
## Measurements
none: the batch records test results only, with no measured before or after number.
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
The reds surfaced only in the full trunk run under the test_t prefix sweep, so no lane gate had run these classes before they reached trunk.
## Lessons
- A test module that imports the library must put the lib folder on sys.path before its first sampo import, or it passes only inside a full run and fails when run alone.
## Files touched
- plugin/lib/sampo/custompanels.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/lanes.py
- plugin/skills/directions/SKILL.md
- plugin/tests/test_push_scope.py
- plugin/tests/test_train.py
- plugin/tests/test_ui.py
