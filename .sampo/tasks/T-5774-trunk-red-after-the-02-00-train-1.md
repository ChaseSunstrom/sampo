---
id: T-5774
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-22T08:23:16Z
updated: 2026-11-22T22:30:05Z
builder_model: haiku
base: e43bde7865840d98cc78516faf7bb420f8064b6e
base_tree: fec5fd02c4f6fce23214f073c1a292c41371017c
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-22T08:24:16Z
plan0_scope: []
pilot_for: 2026-11-22T11:21:31Z
reviewed_tip: 74a5513e32b088c9788caa3ce9fefddc3dcf363b
accepted_at: 1795355455.8
lane_stop_tip: e877e1d84ba4444c4055d42aa9240ed5ac7747e2
builder_returned: 2026-11-22T11:21:31Z
recoveries: [merge_conflict@2026-11-22T13:37:00Z]
lane_stop: merged 2026-11-22T14:22:33Z
ptier: risky
ptier_why: sensitive: plugin/tests/test_sessions.py
verified: strong
unproven: [docs, meaning]
---
# Trunk red after the 02:00 train: (1)…
## Raw request
> Trunk red after the 02:00 train: (1) test_lane_land.CloseFields.test_only_a_building_agents_trailing_lines_for_an_open_lane_with_commits_are_recorded fails because sampo:fm-fixer stop lines are recorded as a builder's (T-5681's new agent types are missing from the building-agent check); (2) test_fast_equiv.Passthrough.test_mirrored_python_is_unchanged fails because hooks._pre_tool_use changed and the sampo-fast MIRRORS hash was not re-checked. Fix both on trunk.
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the four trunk failures pass — verify with `python3 plugin/tests/run.py test_docs test_lane_land test_fast_equiv test_affected_rules`
- [x] sampo lane brief for a task with a code scope no longer crashes: lane_fn_overlap unpacks T-5682's 4-tuple _defs rows (lanes.py 3726, 3750) — verify with `python3 plugin/tests/run.py test_lane_brief -k fn_overlap`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] fix each of the four failures named in the Log (agent wording, fm-fixer close-field test, sampo-fast MIRRORS hash, MASTER.md pulse lines)
2. [x] Fix lane_fn_overlap's two 3-tuple unpacks of _defs (T-5682 made it 4) with a red test first
## Resume here
<!-- auto -->
- 2026-11-22T08:48:49Z step 2/2: Fix lane_fn_overlap's two 3-tuple unpacks of _defs (T-5682 made it 4) with a red test first
- git: worktree-agent-abdc099be99791fbb; 2 uncommitted: CHANGELOG.md, MASTER.md
- touched since last checkpoint: CHANGELOG.md, MASTER.md
## Docs impact
MASTER.md and docs/map/files-lib-2.md (fmpulse), plugin/agents/fm-fixer.md and fm-resolver.md (report cap)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_docs test_lane_land test_fast_equiv test_affected_rules test_lane_brief` → exit 0 · Ran 85 tests in 140.5s (60 jobs, 16 at a time; slowest: Land.test_ships_after_each_train 22s, Land.test_first_puts_lanes_ahead_and_a_running_land_takes_them_at_its_next_train 21s, Land.test_each_train_s_lanes_close_before_the_next_train_and_earlier_merges_first 16s; cpu 131.2 s; waited 99 s of 140 s wall for a slot (70%), 925 s summed over jobs); 201 more green in the cache / OK [ran] [tree 79e415391a8d] [world c30dcdb9a4] (2026-11-22T08:41:01Z)
- `python3 plugin/tests/run.py test_lane_brief -k fn_overlap` → ✗ exit 1 · Ran 1 tests in 10.4s (1 jobs, 16 at a time; slowest: FnOverlap 0s; cpu 5.2 s) / FAILED (1 classes: test_lane_brief.FnOverlap) (start tree + this task's tests) [ran] [tree 79e415391a8d] [world c30dcdb9a4] (2026-11-22T08:41:30Z)
- `python3 plugin/tests/run.py test_lane_brief -k fn_overlap` → exit 0 · Ran 1 tests in 12.2s (1 jobs, 16 at a time; slowest: FnOverlap 0s; cpu 1.2 s; waited 10 s of 12 s wall for a slot (79%), 10 s summed over jobs) / OK [ran] [tree 79e415391a8d] [world c30dcdb9a4] (2026-11-22T08:41:30Z)
- (step 2) `python3 plugin/tests/run.py test_map_room test_rename_aliases test_lane_brief` → exit 0 · Ran 10 tests in 43.5s (3 jobs, 16 at a time; slowest: MapRoom 1s, StaleGitLock 1s, Lanes 1s; cpu 27.3 s; waited 5 s of 43 s wall for a slot (12%), 12 s summed over jobs); 13 more green in the cache / OK [ran] [tree 404abaded3be] [world c30dcdb9a4] (2026-11-22T09:02:18Z)
- (audit intent) `round-2 lead read of eda5045d5 and cead21592` → the four trunk reds fixed: fn_overlap unpacks four, close fields from the builder only, sampo-fast defers fixer launches and re-hashes, agent report cap 1500; MASTER.md has one fmpulse bullet under 160 chars [tree 404abaded3be] (2026-11-22T09:03:38Z)
- (audit adversary) `conflict resolution in MASTER.md read` → exactly one fmpulse line, no conflict markers; T-5778's long line replaced by an index-format bullet [tree 404abaded3be] (2026-11-22T09:03:38Z)
- (audit edge) `builder ran test_map_room test_rename_aliases test_docs test_affected_rules test_lane_brief test_fast_equiv together (208 OK); fn_overlap proved red then green` → test_lane_land CloseFields not rerun in round 2: the post-merge suite runs it [tree 404abaded3be] (2026-11-22T09:03:39Z)
- (audit operator) `ops-1 size moved under its cap` → six ops-1 entries moved to ops-4 (88617 to 81135 bytes); index lines re-pointed [tree 404abaded3be] (2026-11-22T09:03:39Z)
- (audit maintainer) `three fm shims made exact; three long index lines cut` → lesson: a new module needs its shim and a 160-char index line in the same commit [tree 404abaded3be] (2026-11-22T09:03:39Z)
- (audit intent) `read the second merge and report` → pass: trunk's fixer/resolver files taken whole; lane keeps lane_fn_overlap unpack, close fields, sampo-fast defer, fmpulse, shims [tree 37990eaabd9a] (2026-11-22T11:23:22Z)
- (audit adversary) `checked overlap with T-5808's identical _defs unpack fix` → pass: same edit on the same lines merges clean whichever lands first [tree 37990eaabd9a] (2026-11-22T11:23:22Z)
- (audit edge) `checked the fmkeeper index line` → pass: cut to 160 chars, full entry in files-lib-4; test_map_room green [tree 37990eaabd9a] (2026-11-22T11:23:22Z)
- (audit operator) `ran 279 then 122 tests across docs and shape modules` → pass: green after the MASTER.md cut [tree 37990eaabd9a] (2026-11-22T11:23:22Z)
- (audit maintainer) `read the MASTER.md change` → pass: index line short, detail in the shard [tree 37990eaabd9a] (2026-11-22T11:23:22Z)
- (step 1) `python3 plugin/tests/run.py test_lane_land -k CloseFields` → exit 0 · Ran 7 tests in 12.4s (7 jobs, 16 at a time; slowest: CloseFields.test_a_changelog_field_of_none_adds_no_line 2s, CloseFields.test_only_a_building_agents_trailing_lines_for_an_open_lane_with_commits_are_recorded 2s, CloseFields.test_the_close_reads_the_fields_and_adds_its_own_changelog_line_once 1s; cpu 5.8 s; waited 9 s of 12 s wall for a slot (76%), 45 s summed over jobs) / OK [ran] [tree 7f66501228d6] [world c30dcdb9a4] (2026-11-22T13:47:28Z)
- (step 2) `python3 plugin/tests/run.py test_lane_brief -k fn_overlap` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: FnOverlap 0s; cpu 1.2 s) / OK [ran] [tree 7f66501228d6] [world c30dcdb9a4] (2026-11-22T13:47:30Z)
- `python3 plugin/tests/run.py test_lane_land -k only_a_building` → ✗ exit 1 · Ran 1 tests in 34.5s (1 jobs, 16 at a time; slowest: CloseFields 1s; cpu 5.8 s; waited 25 s of 35 s wall for a slot (73%), 25 s summed over jobs) / FAILED (1 classes: test_lane_land.CloseFields) (start tree + this task's tests) [ran] [tree 7f66501228d6] [world c30dcdb9a4] (2026-11-22T13:48:11Z)
- `python3 plugin/tests/run.py test_lane_land -k only_a_building` → exit 0 · Ran 1 tests in 3.3s (1 jobs, 16 at a time; slowest: CloseFields 2s; cpu 2.0 s) / OK [ran] [tree 7f66501228d6] [world c30dcdb9a4] (2026-11-22T13:48:11Z)
- (audit intent) `recovery onto trunk with T-5845: took trunk's MASTER.md, lanes.py and map files whole; kept the hooks.py close-fields allow-list (fm-builder, general-purpose, claude) and a lane_fn_overlap test; test_lane_land -k CloseFields green (red first via task prove), test_fast_equiv 61 OK, test_lane_brief 6 OK` → pass: a fixer's or resolver's stop lines are no longer recorded as a builder's close fields; the known CloseFields trunk red is fixed [tree 7f66501228d6] (2026-11-22T13:50:53Z)
- (audit adversary) `checked the regex narrowing` → pass: fullmatch on a fixed pattern; an unknown agent type records nothing (fails closed) [tree 7f66501228d6] (2026-11-22T13:50:54Z)
- (audit edge) `checked trunk already had the _defs 4-tuple fix (T-5808 path)` → pass: the unpack fix was dropped as already on trunk; the test pins behaviour [tree 7f66501228d6] (2026-11-22T13:50:54Z)
- (audit operator) `checked cost` → pass: one regex per SubagentStop [tree 7f66501228d6] (2026-11-22T13:50:54Z)
- (audit maintainer) `read the resolution` → pass: no duplicate map moves; a new editing agent type must be added to the pattern (noted) [tree 7f66501228d6] (2026-11-22T13:50:54Z)
- (ac 1) `python3 plugin/tests/run.py test_docs test_lane_land test_fast_equiv test_affected_rules` → ✗ exit 1 · Ran 331 tests in 143.2s (219 jobs, 16 at a time; slowest: Installer.test_status_names_each_way_an_install_goes_stale 49s, RestartClose.test_restart_cl … LED (4 classes: test_lane_land.CloseFields.test_every_editing_agents_trailing_lines_are_recorded_for_an_open_lane_with_commits, test_lane_land.StaleCheckStart.test_stale_lane_with_a_red_check_is_reported_and_does_not_train, test_lane_land.StaleCheckStart.test_stale_lane_whose_check_did_not_start_is_not_tried_again_on_every_poll, test_lane_land.StaleCheckStart.test_stale_lane_wait_releases_a_close_whose_fix_landed_without_waiting_out_the_check) [ran] [tree 126b103cc2cc] [world c30dcdb9a4] (2026-11-22T19:20:04Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_brief -k fn_overlap` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: FnOverlap 0s; cpu 1.2 s) / OK [ran] [tree 126b103cc2cc] [world c30dcdb9a4] (2026-11-22T19:20:04Z)
- (ac 1) `python3 plugin/tests/run.py test_docs test_lane_land test_fast_equiv test_affected_rules` → ✗ exit 1 · Ran 170 tests in 50.7s (131 jobs, 16 at a time; slowest: Installer.test_status_names_each_way_an_install_goes_stale 23s, Outward.test_schedulers_and_g … LED (4 classes: test_lane_land.StaleCheckStart.test_stale_lane_whose_check_did_not_start_is_not_tried_again_on_every_poll, test_lane_land.StaleCheckStart.test_stale_lane_wait_releases_a_close_whose_fix_landed_without_waiting_out_the_check, test_lane_land.StaleCheckStart.test_stale_lane_with_a_red_check_is_reported_and_does_not_train, test_lane_land.CloseFields.test_every_editing_agents_trailing_lines_are_recorded_for_an_open_lane_with_commits) [ran] [tree d1fb7431bb02] [world c30dcdb9a4] (2026-11-22T20:24:34Z)
- (ac 1) `python3 plugin/tests/run.py test_docs test_lane_land test_fast_equiv test_affected_rules` → ✗ exit 1 · Ran 213 tests in 53.7s (121 jobs, 16 at a time; slowest: Installer.test_status_names_each_way_an_install_goes_stale 36s, Outward.test_schedulers_and_g … LED (4 classes: test_lane_land.StaleCheckStart.test_stale_lane_whose_check_did_not_start_is_not_tried_again_on_every_poll, test_lane_land.CloseFields.test_every_editing_agents_trailing_lines_are_recorded_for_an_open_lane_with_commits, test_lane_land.StaleCheckStart.test_stale_lane_wait_releases_a_close_whose_fix_landed_without_waiting_out_the_check, test_lane_land.StaleCheckStart.test_stale_lane_with_a_red_check_is_reported_and_does_not_train) [ran] [tree cc0c79a47e0a] [world c30dcdb9a4] (2026-11-22T21:16:04Z)
- (ac 1) `python3 plugin/tests/run.py test_docs test_lane_land test_fast_equiv test_affected_rules` → exit 0 · Ran 171 tests in 53.7s (89 jobs, 16 at a time; slowest: Installer.test_status_names_each_way_an_install_goes_stale 36s, Fences.test_a_panel_that_quits_or_hangs_never_passes 12s, Installer.test_a_real_offline_locked_build_of_the_committed_tree 10s; cpu 158.4 s; waited 21 s of 54 s wall for a slot (40%), 189 s summed over jobs; left free slots to others: fair share 10 s of 54 s wall); 158 more green in the cache; joined 3 (3 tests green in a run beside this one) / OK [ran] [tree 0a0883804e0b] [world c30dcdb9a4] (2026-11-22T21:52:20Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 74a5513e3)` → as recorded before the merge, after lane tip 74a5513e3 [tree 0a0883804e0b] (2026-11-22T21:52:20Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 74a5513e3)` → as recorded before the merge, after lane tip 74a5513e3 [tree 0a0883804e0b] (2026-11-22T21:52:20Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 74a5513e3)` → as recorded before the merge, after lane tip 74a5513e3 [tree 0a0883804e0b] (2026-11-22T21:52:20Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 74a5513e3)` → as recorded before the merge, after lane tip 74a5513e3 [tree 0a0883804e0b] (2026-11-22T21:52:20Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 74a5513e3)` → as recorded before the merge, after lane tip 74a5513e3 [tree 0a0883804e0b] (2026-11-22T21:52:20Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 74a5513e3)` → as recorded before the merge, after lane tip 74a5513e3 [tree 0a0883804e0b] (2026-11-22T21:52:20Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 74a5513e3)` → as recorded before the merge, after lane tip 74a5513e3 [tree 0018d016ea45] (2026-11-22T21:53:00Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 74a5513e3)` → as recorded before the merge, after lane tip 74a5513e3 [tree 0018d016ea45] (2026-11-22T21:53:00Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 74a5513e3)` → as recorded before the merge, after lane tip 74a5513e3 [tree 0018d016ea45] (2026-11-22T21:53:00Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 74a5513e3)` → as recorded before the merge, after lane tip 74a5513e3 [tree 0018d016ea45] (2026-11-22T21:53:00Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 74a5513e3)` → as recorded before the merge, after lane tip 74a5513e3 [tree 0018d016ea45] (2026-11-22T21:53:00Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 74a5513e3)` → as recorded before the merge, after lane tip 74a5513e3 [tree 0018d016ea45] (2026-11-22T21:53:00Z)
## Log
- 2026-11-22T08:23:16Z created
- 2026-11-22T08:23:25Z set type=FIX, tier=S, priority=urgent
- 2026-11-22T08:23:42Z Also on trunk, folded in from T-5738: (3) fm-fixer.md and fm-resolver.md still say 'Report in ≤ 400 words' while test_docs.Agents wants '1500 characters' (T-5598); change both lines to 'Report in ≤ 1500 characters:'. (4) self docs: MASTER.md lacks fm pulse (T-5591's verb) and the module pulse, so every close fails its self-docs check (T-5599 and T-5479 were left for hand closes); add the MASTER.md lines. Verify: test_docs -k Agents, test_lane_land -k CloseFields, test_fast_equiv, test_affected_rules -k SelfDocs.
- 2026-11-22T08:24:00Z planned: it has criteria and steps
- 2026-11-22T08:24:03Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5774.builder.md
- 2026-11-22T08:24:16Z focused
- 2026-11-22T08:24:16Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-22T08:41:56Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-22T09:02:43Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T11:05:56Z land: parked: conflicts with foreman/build: plugin/agents/fm-fixer.md, plugin/agents/fm-resolver.md
- 2026-11-22T11:21:31Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T13:20:57Z land: parked: conflicts with foreman/build: MASTER.md, plugin/lib/sampo/lanes.py
- 2026-11-22T13:37:00Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-abdc099be99791fbb removed, work kept on worktree-agent-abdc099be99791fbb — recovery 1 of 2: merge conflict
- 2026-11-22T13:37:04Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5774.builder.md
- 2026-11-22T13:38:07Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a8595d99be2a48bff: its start point is now this checkout's (was 8bbc2c773); work done in the other is not in this diff
- 2026-11-22T13:38:07Z focused
- 2026-11-22T13:49:47Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-22T14:22:33Z merged worktree-agent-a8595d99be2a48bff in merge train
- 2026-11-22T19:20:04Z land: close refused: T-5774 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_docs test_lane_land test_fast_equiv test_affected_rules → ✗ exit 1 · Ran 331 tests in 143.2s (219 jobs, 16 at a time; slowest: Installer.test_status_names_each_way_an_install_goes_stale 49s, RestartClose.test_restart_cl … LED (4 classes: test_lane_land.CloseFields.test_every_editing_agents_trailing_lines_are_recorded… @ 67f386c6591d 74a5513e3 87bce364e083
- 2026-11-22T20:24:35Z land: close refused: T-5774 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_docs test_lane_land test_fast_equiv test_affected_rules → ✗ exit 1 · Ran 170 tests in 50.7s (131 jobs, 16 at a time; slowest: Installer.test_status_names_each_way_an_install_goes_stale 23s, Outward.test_schedulers_and_g … LED (4 classes: test_lane_land.StaleCheckStart.test_stale_lane_whose_check_did_not_start_is_not_… @ cdaae2db264c 74a5513e3 43dedc7f8b7d
- 2026-11-22T21:16:04Z land: close refused: T-5774 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_docs test_lane_land test_fast_equiv test_affected_rules → ✗ exit 1 · Ran 213 tests in 53.7s (121 jobs, 16 at a time; slowest: Installer.test_status_names_each_way_an_install_goes_stale 36s, Outward.test_schedulers_and_g … LED (4 classes: test_lane_land.StaleCheckStart.test_stale_lane_whose_check_did_not_start_is_not_… @ 577b98a2abd0 74a5513e3 1b55ee0c5f21
- 2026-11-22T21:52:44Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T21:53:23Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T21:53:31Z done
- 2026-11-22T21:53:31Z land: close commit pending
- 2026-11-22T22:30:03Z committed 4dec9363e (1 file)
- 2026-11-22T22:30:04Z land: close committed
- 2026-11-22T22:30:05Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a8595d99be2a48bff
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4542 [FIX M, done, 2 steps] FIX: three of nine lanes in one train were red only on repo-shape tests their builders… — lesson: a gate that only the train runs finds red…
- T-5506 [FIX M, done, 3 steps] Trunk is red in five places, which makes every lane's run noisy and starts bisects:… — lesson: A red trunk class that every builder notices…
- T-5681 [PERFORMANCE M, active, 4 steps] Lean fixer and resolver agent types (sampo:fm-fixer, sampo:fm-resolver) replace the…
- decision 2026-11-18: [costly] [confidence: 75%] [revisit: after 2026-11-19] Train 3 takes 41 lanes with T-4976 (CI red on main) first; T-4938, T-3365, T-3010, T-4968 go …
- similar past tasks were M: consider --tier M
## Close fields
CHANGELOG: Trunk green again after the 02:00 train: lane brief no longer crashes on a code scope, a fixer's or resolver's stop lines are not recorded as a builder's, sampo-fast defers a fixer launch to Python and its MIRRORS are re-checked, and sampo pulse has its docs and shim (T-5774).
TITLE: Trunk red fixes: lane_fn_overlap, close-field agents, sampo-fast mirrors, pulse docs (T-5774)
LESSON: a change that widens a shared constant (EDITING_AGENTS) or a return tuple (_defs) needs its other readers checked in the same lane, and a mirrored hooks branch needs sampo-fast re-read, not just re-hashed.
NUMBERS: none: a repair of red tests
DOCS: MASTER.md and docs/map/files-lib-2.md (fmpulse), plugin/agents/fm-fixer.md and fm-resolver.md (report cap)
WHY-NOT-CAUGHT: none: each red was found by the existing tests, which only ran at the train; the missing sampo-fast re-check was caught by `test_fast_equiv` after the merge.
## Measurements
none: a repair of red tests
## Why not caught
none: each red was found by the existing tests, which only ran at the train; the missing sampo-fast re-check was caught by `test_fast_equiv` after the merge.
## Lessons
- a change that widens a shared constant (EDITING_AGENTS) or a return tuple (_defs) needs its other readers checked in the same lane, and a mirrored hooks branch needs sampo-fast re-read, not just re-hashed.
## Files touched
- plugin/tests/test_lane_brief.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/hooks.py
- plugin/native/crates/sampo-fast/src/main.rs
- plugin/tests/test_fast_equiv.py
- plugin/agents/fm-fixer.md
- plugin/agents/fm-resolver.md
- plugin/lib/fmpulse.py
- MASTER.md
- docs/map/files-lib-2.md
- CHANGELOG.md
- plugin/lib/fmdeadfeatures.py
- plugin/lib/fmpilotsig.py
- plugin/lib/fmtargets.py
- .fm-scratch/move.py
- docs/map/ops-1.md
- docs/map/ops-4.md
- docs/map/files-lib-4.md
- docs/map/files-lib-6.md
- docs/map/ops-3.md
- plugin/agents/fm-builder.md
- plugin/lib/fmflowreport.py
- plugin/lib/fmkeeper.py
- plugin/lib/fmtmuxpane.py
- plugin/lib/sampo/bus.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/cost.py
- plugin/lib/sampo/deadfeatures.py
- plugin/lib/sampo/flowreport.py
