---
id: T-4907
type: CLEAN
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-17T13:15:55Z
updated: 2026-11-17T14:56:49Z
base: 56e09ee12e1e266bae75544625fd71e1cb90602a
base_tree: c6e62346aea82745fc1d41be92580e66a80753cb
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-17T13:15:56Z
plan0_scope: []
verified: strong
unproven: [docs]
---
# Split docs/map/files-lib-4.md: the train and lane-land block moves to files-lib-6.md (T-3303 parked on 667 bytes of room)
## Raw request
> Split docs/map/files-lib-4.md: the train and lane-land block moves to files-lib-6.md (T-3303 parked on 667 bytes of room)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] files-lib-4.md keeps over 4 KB of room, MASTER links the new shard, the map tests pass — verify with `python3 plugin/tests/run.py test_docs test_map_room test_selfcheck`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] move lines train..accept_batch to files-lib-6.md; MASTER's lane land ship link points there
## Resume here
<!-- auto -->
- 2026-11-17T13:44:05Z steps 1/1 done
- git: foreman/build; 3 uncommitted: MASTER.md, docs/map/files-lib-4.md, docs/map/files-lib-6.md
- touched since last checkpoint: /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/split_map.py, docs/map/files-lib-4.md, docs/map/files-lib-6.md, MASTER.md, ../foreman.lanes/T-4906/plugin/tests/test_guard_sampo.py, ../foreman.lanes/T-4906/plugin/tests/test_guard.py, ../foreman.lanes/T-4906/plugin/lib/fmguard.py, ../foreman.lanes/T-4906/plugin/tests/test_guard_writer_index.py, ../foreman.lanes/T-4906/plugin/tests/test_zz_debug_t4906.py, ../foreman.lanes/T-4906/docs/map/files-lib-5.md, /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/msg-T-4906.txt, CHANGELOG.md
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_docs test_map_room test_selfcheck` → exit 0 · Ran 70 tests in 23.6s (21 jobs, 8 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 8s, Fences.test_the_checks_catch_a_template_gone_loose 1s, Site 1s; cpu 15.8 s; waited 16 s of 24 s wall for a slot (70%), 57 s summed over jobs); 132 more green in the cache / OK [ran] [tree c7a85e2b5d16] [world c30dcdb9a4] (2026-11-17T13:17:05Z)
- (ac 1) `python3 plugin/tests/run.py test_docs test_map_room test_selfcheck` → exit 0 · reused: the same command passed on this tree and world at 2026-11-17T13:17:05Z [ran] [tree c7a85e2b5d16] [world c30dcdb9a4] (2026-11-17T13:17:41Z)
- (audit edge) `moved 18 entries verbatim (19911 bytes) by a script that asserts the block is entries; MASTER's one link into the block repointed, so every shard is linked; test_docs, test_map_room, test_selfcheck green` → files-lib-4 now 67415 bytes (22 KB room), files-lib-6 20309; MASTER 11826 left [tree c7a85e2b5d16] (2026-11-17T13:17:41Z)
- (audit self) `moved 18 entries verbatim (19911 bytes) by a script that asserts the block is entries; MASTER's one link into the block repointed, so every shard is linked; test_docs, test_map_room, test_selfcheck green` → no findings [tree c7a85e2b5d16] (2026-11-17T13:17:41Z)
- (step 1) `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_rules test_agents test_ambient test_away test_board_export test_board_hooks test_board_posture test_board_verbs test_bookkeeping test_breaker test_bus test_cloned_config test_close_fields_tail test_code test_code_hardening test_context_tax test_contract test_crash_hygiene test_design_tokens test_docexamples test_docs test_docsdrift test_doctor test_doctrace test_ecosystem test_exam test_fast_equiv test_find test_finish_refusal_round test_firewall test_followups test_foresight test_gatemap test_genesis test_goal test_hand_close_covered test_hooks test_inbox_spec test_lane_land test_lanes test_left_out test_library test_map_room test_mcp test_models test_moons_scale test_parallel test_pause_both test_pause_owner test_profile test_prompt_lock test_proof test_racemetrics test_readme test_recover test_redefinitions test_relate test_release test_rename_aliases test_rename_scan test_repro test_resilience test_rewind test_risk test_risk_collisions test_robustness test_round_f test_round_g test_run_cache test_sampo_spelling test_scaffold test_scout test_second test_selfcheck test_serve test_session_fixes test_setup test_showpieces test_site test_site_build test_site_hero test_site_shell test_small_cards test_smith_survey test_snapshots test_spar test_stale test_suite_hygiene test_sync test_tidy test_tool_taint test_ui_signals test_unattended test_visibility test_wants_hardening && (cd mods/foreman-ui && ~/.local/bin/claude plugin test .) && python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → exit 0 · Ran 14 tests in 22.4s (3 jobs, 8 at a time; slowest: RenameAliases 8s, LeftOut 0s, EnvClassified 0s; cpu 15.3 s); 10 more green in the cache / OK [ran] [tree dba2ab59f925] [world c30dcdb9a4] (2026-11-17T13:45:16Z)
- (audit edge) `moved 18 entries verbatim (19911 bytes) by a script that asserts the block is entries; MASTER's one link into the block repointed, so every shard is linked; test_docs, test_map_room, test_selfcheck green; the 97 linked modules green under sampo check --affected` → files-lib-4 now 67415 bytes (22 KB room), files-lib-6 20309; MASTER 11826 left [tree dba2ab59f925] (2026-11-17T13:46:09Z)
- (audit self) `moved 18 entries verbatim (19911 bytes) by a script that asserts the block is entries; MASTER's one link into the block repointed, so every shard is linked; test_docs, test_map_room, test_selfcheck green; the 97 linked modules green under sampo check --affected` → no findings [tree dba2ab59f925] (2026-11-17T13:46:09Z)
- (audit edge) `moved 18 entries verbatim (19911 bytes) by a script that asserts the block is entries; MASTER's one link into the block repointed, so every shard is linked; test_docs, test_map_room, test_selfcheck green; the 97 linked modules green under sampo check --affected` → files-lib-4 now 67415 bytes (22 KB room), files-lib-6 20309; MASTER 11826 left [tree dba2ab59f925] (2026-11-17T14:39:52Z)
- (audit self) `moved 18 entries verbatim (19911 bytes) by a script that asserts the block is entries; MASTER's one link into the block repointed, so every shard is linked; test_docs, test_map_room, test_selfcheck green; the 97 linked modules green under sampo check --affected` → no findings [tree dba2ab59f925] (2026-11-17T14:39:52Z)
## Log
- 2026-11-17T13:15:55Z created
- 2026-11-17T13:15:56Z focused
- 2026-11-17T13:15:56Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-17T14:56:41Z done
- 2026-11-17T14:56:49Z committed 44179463f (3 files)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4562 [CLEAN S, done, 1 steps] CLEAN: MASTER.md has about 2.1 KB left of its 90000 bytes, so any lane that adds to an… — lesson: Move prose out of a capped index into a…
- T-4702 [CLEAN S, done, 1 steps] Split docs/map/ops-3.md: move its Sampo Code section to a new shard ops-4.md with its MASTER.md index links (ops-3 had 2010 bytes left, T…
- T-4375 [FEATURE M, done, 3 steps] FEATURE: a lane that conflicts with main only in docs/map/*.md is not parked by the… — lesson: A conflict gate has more than one door (…
- decision 2026-11-14: [confidence: 90%] Snapshot before a one-way step: reproduce the refused close for a lane-built CLEAN task; failing tests in plugin/tests/test_lane_b…
## Behaviour lock
A docs-only move: no code changed, so no test's behaviour can move; the lock is the map tests themselves (test_docs MapShards: size, line length, every shard linked; test_map_room; test_selfcheck map_room), green after the move.
## Files touched
- docs/map/files-lib-4.md
- docs/map/files-lib-6.md
- MASTER.md
- CHANGELOG.md
