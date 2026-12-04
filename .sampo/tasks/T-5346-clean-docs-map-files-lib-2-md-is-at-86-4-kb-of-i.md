---
id: T-5346
type: CLEAN
tier: S
status: done
priority: urgent
scope: []
depends_on: [T-5361]
source: discovered
created: 2026-11-19T07:13:25Z
updated: 2026-11-22T04:50:42Z
builder_model: haiku
base: a5f7e20860166f4c389c4aa0aa2587adf3c69f8f
base_tree: 13f32579251e9cea980c575c3e8388566bdb66b2
predict_minutes: 13
predict_attempts: 1
plan0_at: 2026-11-19T17:24:56Z
plan0_scope: []
builder_returned: 2026-11-19T17:28:26Z
reviewed_tip: 847188b08cda476fc0a7b9b1f45448e23ffb1083
accepted_at: 1795144303.0
lane_stop: merged 2026-11-20T23:37:04Z
lane_verified: 2924c04069c60bd85612f910ef088e49c3867ec8
inferred_deps: [T-3290, T-3291, T-3326, T-5020, T-5025]
inferred_why: T-3290: named in its request; T-3291: named in its request; T-3326: named in its request; T-5020: named in its request; T-5025: named in its request
group: docs map shard caps
verified: strong
unproven: [docs]
---
# CLEAN: docs/map/files-lib-2.md is at 86.4 KB of its 90 KB read limit; train 6b and 6c's…
## Raw request
> CLEAN: docs/map/files-lib-2.md is at 86.4 KB of its 90 KB read limit; train 6b and 6c's lanes (T-3326, T-5020, T-5025, T-3290, T-3291) push it to 90.2 KB and turn test_docs.MapShards and test_map_room.MapRoom red: split it (a block of entries to a new shard, their MASTER.md index links with it) on trunk after train 7 lands, before train 6b
## Interpretation
Reading 1: split files-lib-2 so the waiting lanes' entries fit under the 90 KB cap without conflicting with them (chosen). Reading 2: split by name order (ruled out: the tail block is where six waiting lanes add entries).
## Assumptions (confidence)
## Acceptance criteria
- [x] files-lib-2.md is under 70 KB and the new files-lib-7.md holds the moved entries word for word; every MASTER.md index link of a moved entry points at files-lib-7 — verify with `python3 plugin/tests/run.py test_docs.MapShards test_map_room`
- [x] The map and doc shape tests are green on the split tree — verify with `python3 plugin/tests/run.py test_docs test_map_room test_left_out`
## Non-goals
## Approach (options → choice → why)
Shards are not kept in name order across files (files-lib-5 is fmblocked to fmevolve, files-lib-6 is train and lane land). 1) Use what exists: move a block of whole entries to a new docs/map/files-lib-7.md with the same header shape and repoint their MASTER.md index links. 2) Do less: trim long entries in place — fails: 13.4 KB of waiting lane additions need ~20 KB of room, trimming won't free it. 3) Move the tail block (fmlake to fmmandate) — fails now: six waiting lanes (T-5040, T-5034, T-5031, T-3268, T-4938, T-5038, T-3290) edit lines 64-87 and would conflict. Choice 1 (85%), moving lines 32-60 of today's trunk (the fmgenesis, fmgrants and fmgraph entries, ~34 KB): no waiting lane edits them (their hunks are at lines 22, 29, 30 and 64-87, and lines 31 and 61-63 stay as separators), leaving files-lib-2 near 53 KB.
## Risks and rollback
## Execution prompt
## Steps
1. [x] After train 7 lands: move fmlake..fmmandate to files-lib-7.md, repoint MASTER.md links, run the map tests
## Resume here
## Docs impact
docs/map/files-lib-7.md (new), docs/map/files-lib-2.md, MASTER.md (three index links)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_docs test_map_room test_left_out` → exit 0 · Ran 72 tests in 138.3s (25 jobs, 8 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 8s, Fences.test_fm_new_lists_copies_and_never_overwrites 2s, Site 2s; cpu 23.5 s; waited 127 s of 138 s wall for a slot (92%), 817 s summed over jobs); 82 more green in the cache / OK [ran] [tree 93c3c52e95a7] [world c30dcdb9a4] (2026-11-19T17:28:09Z)
- (audit intent) `read 847188b08: grep -Fx finds all 29 lines of trunk's files-lib-2.md 32-60 in files-lib-7.md; files-lib-2 has only those 29 deletions; MASTER.md changes 3 index links; builder: test_docs test_map_room test_left_out 72 tests OK` → met: files-lib-2 is 51.3 KB (under 70 KB), the moved entries are word for word in files-lib-7 and their MASTER links point there [tree 93c3c52e95a7] (2026-11-19T17:29:01Z)
- (audit adversary) `read 847188b08: grep -Fx finds all 29 lines of trunk's files-lib-2.md 32-60 in files-lib-7.md; files-lib-2 has only those 29 deletions; MASTER.md changes 3 index links; builder: test_docs test_map_room test_left_out 72 tests OK` → holds: docs only, no code, input or path changed [tree 93c3c52e95a7] (2026-11-19T17:29:01Z)
- (audit edge) `read 847188b08: grep -Fx finds all 29 lines of trunk's files-lib-2.md 32-60 in files-lib-7.md; files-lib-2 has only those 29 deletions; MASTER.md changes 3 index links; builder: test_docs test_map_room test_left_out 72 tests OK` → met: lines 31 and 61-63 stay as separators, so the 14 waiting lanes' hunks at 22, 29, 30 and 64-87 still merge cleanly [tree 93c3c52e95a7] (2026-11-19T17:29:01Z)
- (audit operator) `read 847188b08: grep -Fx finds all 29 lines of trunk's files-lib-2.md 32-60 in files-lib-7.md; files-lib-2 has only those 29 deletions; MASTER.md changes 3 index links; builder: test_docs test_map_room test_left_out 72 tests OK` → met: core.map_shards globs docs/map, so the new shard is found with no list to update [tree 93c3c52e95a7] (2026-11-19T17:29:02Z)
- (audit maintainer) `read 847188b08: grep -Fx finds all 29 lines of trunk's files-lib-2.md 32-60 in files-lib-7.md; files-lib-2 has only those 29 deletions; MASTER.md changes 3 index links; builder: test_docs test_map_room test_left_out 72 tests OK` → met with a nit: files-lib-2's heading still says fmextras to fmmandate, left so the waiting lanes do not conflict [tree 93c3c52e95a7] (2026-11-19T17:29:02Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_rules test_agents test_ambient test_away test_bench_hooks test_board_export test_board_hooks test_board_posture test_board_verbs test_bookkeeping test_breaker test_bus test_cardauthor test_cloned_config test_close_fields_tail test_close_gates test_code test_code_hardening test_context_tax test_contract test_crash_hygiene test_design_tokens test_docexamples test_docs test_docsdrift test_doctor test_doctrace test_ecosystem test_exam test_find test_finish_refusal_round test_firewall test_fits test_followups test_foresight test_funcreview test_gatemap test_genesis test_goal test_hand_close_covered test_hooks test_inbox_spec test_lane_land test_lanes test_left_out test_library test_map_room test_mcp test_models test_moons_scale test_parallel test_pause_both test_pause_owner test_profile test_prompt_lock test_proof test_racemetrics test_readme test_recover test_redefinitions test_relate test_release test_rename_aliases test_rename_scan test_repro test_resilience test_rewind test_risk test_risk_collisions test_robustness test_round_f test_round_g test_run_cache test_sampo_spelling test_scaffold test_scout test_second test_selfcheck test_serve test_session_fixes test_setup test_showpieces test_site test_site_build test_site_hero test_site_shell test_small_cards test_smith_survey test_snapshots test_spar test_stale test_suite_hygiene test_sync test_tidy test_tool_taint test_ui_signals test_unattended test_visibility test_wants_hardening && (cd mods/foreman-ui && ~/.local/bin/claude plugin test .) && python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → exit 0 · Ran 1 tests in 20.4s (1 jobs, 4 at a time; slowest: EnvClassified 1s; cpu 12.1 s); 24 more green in the cache / OK [ran] [tree 93c3c52e95a7] [world c30dcdb9a4] (2026-11-20T03:11:42Z)
- (ac 1) `python3 plugin/tests/run.py test_docs.MapShards test_map_room` → exit 0 · covered by the train's gate run: 'python3 plugin/tests/run.py' ran test_docs, test_map_room on tree 4a1ebef37579 [ran] [tree 4a1ebef37579] [world c30dcdb9a4] (2026-11-20T23:37:06Z)
- (ac 2) `python3 plugin/tests/run.py test_docs test_map_room test_left_out` → exit 0 · covered by the train's gate run: 'python3 plugin/tests/run.py' ran test_docs, test_left_out, test_map_room on tree 4a1ebef37579 [ran] [tree 4a1ebef37579] [world c30dcdb9a4] (2026-11-20T23:37:06Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 847188b08)` → as recorded before the merge, after lane tip 847188b08 [tree 2122fdb2aaca] (2026-11-20T23:37:13Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 847188b08)` → as recorded before the merge, after lane tip 847188b08 [tree 2122fdb2aaca] (2026-11-20T23:37:13Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 847188b08)` → as recorded before the merge, after lane tip 847188b08 [tree 2122fdb2aaca] (2026-11-20T23:37:13Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 847188b08)` → as recorded before the merge, after lane tip 847188b08 [tree 2122fdb2aaca] (2026-11-20T23:37:13Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 847188b08)` → as recorded before the merge, after lane tip 847188b08 [tree 2122fdb2aaca] (2026-11-20T23:37:13Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 847188b08)` → as recorded before the merge, after lane tip 847188b08 [tree 2122fdb2aaca] (2026-11-20T23:37:13Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 88a26af5602c] [world c30dcdb9a4] (2026-11-22T02:55:53Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 847188b08)` → as recorded before the merge, after lane tip 847188b08 [tree 88a26af5602c] (2026-11-22T02:55:53Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 847188b08)` → as recorded before the merge, after lane tip 847188b08 [tree 88a26af5602c] (2026-11-22T02:55:53Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 847188b08)` → as recorded before the merge, after lane tip 847188b08 [tree 88a26af5602c] (2026-11-22T02:55:53Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 847188b08)` → as recorded before the merge, after lane tip 847188b08 [tree 88a26af5602c] (2026-11-22T02:55:53Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 847188b08)` → as recorded before the merge, after lane tip 847188b08 [tree 88a26af5602c] (2026-11-22T02:55:53Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 847188b08)` → as recorded before the merge, after lane tip 847188b08 [tree 88a26af5602c] (2026-11-22T02:55:53Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree e0d9dc26db2b] [world c30dcdb9a4] (2026-11-22T04:50:42Z)
- (audit self) `the lens audits already recorded on the task (fm-reviewer passes and main-thread reads, each named in its entry); merged by the lane train; no new review at this close` → no findings [tree e0d9dc26db2b] (2026-11-22T04:50:42Z)
## Log
- 2026-11-19T07:13:25Z created
- 2026-11-19T07:29:29Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_docs.MapShards test_map_room`
- 2026-11-19T07:29:30Z criterion 2 verify: `placeholder` → `python3 plugin/tests/run.py test_docs test_map_room test_left_out`
- 2026-11-19T07:29:30Z planned: it has criteria and steps
- 2026-11-19T07:29:31Z set status=planned
- 2026-11-19T13:01:48Z set depends_on=['T-5361']
- 2026-11-19T13:01:49Z waits for T-5361: both rewrite MASTER.md's file-map index lines (T-5361 cuts the long ones, this repoints the moved modules' links to files-lib-7), so building them side by side conflicts; trunk is also frozen while lane land closes train 7. Brief a builder once T-5361 lands (train 8)
- 2026-11-19T17:24:28Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5346.builder.md
- 2026-11-19T17:24:56Z focused
- 2026-11-19T17:24:56Z predicted from its closes: 13 min, 1 attempt(s)
- 2026-11-19T17:28:26Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-19T17:29:02Z check started on 847188b08 (pid 2398394, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5346.log)
- 2026-11-19T17:29:02Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T19:40:45Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-20T03:11:43Z check green on 847188b08
- 2026-11-20T23:37:04Z merged worktree-agent-add83af6d4f450bb2 in merge train
- 2026-11-21T00:16:59Z land: close refused: T-5346 not finished: the tests linked to its changes timed out at 2400 s (python3 plugin/tests/run.py test_affected_rules test_agents test_ambient test_away test_bench_hooks test_board_export test_board_hooks test_board_posture test_board_verbs test_bookkeeping test_breaker test_bus test_cardauthor test_cloned_config test_close_fields_tail test_close_gates test_code test_code_hardening test_conte… @ b2d14e44db7c 847188b08 ca937f17fdc3
- 2026-11-21T04:49:58Z verified: the full suite is green on 0f9f55962, which contains 2924c0406
- 2026-11-22T00:37:00Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T02:15:38Z land: close refused: T-5346 not finished, nothing ran: 1 thing missing; T-5346: the newest full sampo check on this tree failed (python3 plugin/tests/bench_hooks.py --runs 20): fix it and run sampo check again before closing; its lane is kept @ b2d14e44db7c 847188b08 c17377dad809
- 2026-11-22T02:56:00Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T02:56:07Z done
- 2026-11-22T02:56:16Z committed 0209c2f9a (1 file)
- 2026-11-22T02:56:22Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-add83af6d4f450bb2
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4562 [CLEAN S, done, 1 steps] CLEAN: MASTER.md has about 2.1 KB left of its 90000 bytes, so any lane that adds to an… — lesson: Move prose out of a capped index into a…
- T-5339 [FIX S, planned, 2 steps] MASTER.md has 0.6 KB of room past its 10 KB floor, so train 5's lanes (0.6 KB of file-map lines together) turned test_map_room.MapRoom r…
- T-4411 [FIX S, done, 2 steps] FIX: a docs/map shard's read cap is checked on the trunk only: four waiting lanes added… — lesson: A limit on a shared file has to be check…
- decision 2026-11-18: [costly] [confidence: 70%] [revisit: after 2026-11-20] Land the 63 finished lanes in four hand trains: train 2 (20), train 3 (trains 3a and 3b, 37, …
## Behaviour lock
none: a docs-only move of whole map entries between shards; test_docs, test_map_room and test_left_out cover the shape
## Close fields
CHANGELOG: Moved the fmgenesis, fmgrants and fmgraph map entries from docs/map/files-lib-2.md to a new files-lib-7.md, taking files-lib-2 from 86.9 KB to 51.3 KB so the waiting lanes' additions fit under the 90 KB read limit (T-5346).
TITLE: Split files-lib-2: fmgenesis, fmgrants and fmgraph move to files-lib-7 (T-5346)
LESSON: Split a near-full map shard on the entries no waiting lane edits, keeping separator lines in place, so the queued lanes still merge cleanly.
NUMBERS: docs/map/files-lib-2.md 86,859 → 51,328 bytes; files-lib-7.md 0 → 35,897 bytes (wc -c); the 14 waiting lanes add 13.4 KB to files-lib-2
DOCS: docs/map/files-lib-7.md (new), docs/map/files-lib-2.md, MASTER.md (three index links)
WHY-NOT-CAUGHT: none: the cap test catches an overrun only once the lanes' entries land together; T-5381 makes the train move a lane's new entries when the combination overflows
## Measurements
docs/map/files-lib-2.md 86,859 → 51,328 bytes; files-lib-7.md 0 → 35,897 bytes (wc -c); the 14 waiting lanes add 13.4 KB to files-lib-2
## Why not caught
none: the cap test catches an overrun only once the lanes' entries land together; T-5381 makes the train move a lane's new entries when the combination overflows
## Lessons
- Split a near-full map shard on the entries no waiting lane edits, keeping separator lines in place, so the queued lanes still merge cleanly.
## Files touched
- .fm-scratch/split.py
- MASTER.md
- docs/map/files-lib-2.md
- docs/map/files-lib-7.md
