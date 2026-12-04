---
id: T-3285
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/lane_overlap.py plugin/lib/fmlane_overlap.py plugin/lib/sampo/lanes.py plugin/tests/test_lane_overlap.py MASTER.md docs/map/files-lib-2.md CHANGELOG.md, plugin/tests/test_lane_overlap.py, plugin/lib/sampo/lane_overlap.py, plugin/lib/fmlane_overlap.py, plugin/lib/sampo/lanes.py, ANDON.md, MASTER.md, docs/map/files-lib-2.md]
depends_on: []
source: user
created: 2026-11-06T02:34:16Z
updated: 2026-11-09T17:27:12Z
builder_model: haiku
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-06T02:43:11Z
plan0_scope: [plugin/lib/sampo/lane_overlap.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lane_overlap.py, CHANGELOG.md]
builder_returned: 2026-11-06T06:12:03Z
base: 1c74379ca66e8f0ce23ec99efc855d26cbffbf6a
base_tree: 51740874556099898cd8f6a1d774fd753acc9cba
lane_stop: merged 2026-11-08T05:25:55Z
lane_verified: fd8496308c6456a7fa00ac392ce855348222a6b2
verified: strong
unproven: [docs]
---
# Moon C-005835: tell the lead which open builder lanes overlap (same files or same new function) so one can be merged or stopped
## Raw request
> Moon C-005835: tell the lead which open builder lanes overlap (same files or same new function) so one can be merged or stopped
## Interpretation
Reading 1 (chosen): detect overlap between open lanes from their branch diffs (shared new function names, shared touched files) and show it in fm lane list so the lead merges or stops one. Reading 2 (ruled out): comparing brief text by similarity, because titles are short and give false hits; diffs are the ground truth. lanes.twins (post-merge string literals) and louhi lanes_dup (recovered lanes) are different things and stay.
## Assumptions (confidence)
## Acceptance criteria
- [x] overlap() flags two lanes that add the same function name or touch the same file, and ignores unrelated lanes — verify with `python3 plugin/tests/run.py test_lane_overlap`
- [x] fm lane list prints an OVERLAP line for a flagged pair naming both task ids and the shared symbols/files, and none otherwise — verify with `python3 plugin/tests/run.py test_lane_overlap`
- [x] existing lane tests still pass — verify with `python3 plugin/tests/run.py test_lanes`
## Non-goals
## Approach (options → choice → why)
1. New module lane_overlap.py: per open lane, files and added defs from git diff base...branch; pair lanes sharing a def or file; list prints OVERLAP lines. Likely outcome: small, no collisions with big files, catches same-helper and same-file cases.
2. Token-similarity of brief texts. Likely outcome: noisy, misses lanes that have not described the same thing alike.
3. Check at merge time only via twins. fails if: the lead wants to stop a duplicate before it finishes, merge-time is too late.
4. Do less: same-file only, no function names. Likely outcome: floods with false hits on hot files like cli.py.
5) use what exists: lanes.functions_changed and _SIGNED_DEF already parse a diff into {file: [functions]}, and lane list already enumerates lanes with branches; reuse both, no new diff parser. Likely outcome: least new code.

Choice 1 (85%): diffs are cheap and exact; reuses option 5's parser; shared new defs rank above shared files. Captured: none.
## Risks and rollback
Blast radius (sampo graph blast): co-changes MASTER.md, plugin/lib/fmcli.py, plugin/lib/fmgenesis.py, plugin/tests/test_genesis.py, plugin/lib/fmcore.py; past FIXes T-1303, T-1468, T-1473, T-1485, T-1521.
## Execution prompt
## Steps
1. [x] Write failing test_lane_overlap.py: pure overlap() over lane facts, then a git-repo case with two branches
2. [x] Add plugin/lib/sampo/lane_overlap.py: facts(main, branch) = files and added defs from git diff base...branch (reuse lanes.functions_changed/_SIGNED_DEF); overlap(facts) pairs with shared defs or files, ranked, with a merge-or-stop advice line
3. [x] Register in lanes.py cmd_lane list: one OVERLAP line per pair and an overlaps key in the JSON
4. [x] CHANGELOG entry
## Resume here
<!-- auto -->
- 2026-11-06T06:11:04Z step 1/4: Write failing test_lane_overlap.py: pure overlap() over lane facts, then a git-repo case with two branches
- git: worktree-agent-afb7472a42a09803e; 0 uncommitted
## Docs impact
MASTER.md and docs/map/files-lib-2.md list the new module.
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lane_overlap` → ✗ exit 1 (never ran: no tests ran) · Ran 0 tests in 3.8s (1 jobs, 16 at a time; slowest: loader._FailedTest 0s) / FAILED (1 classes: unittest.loader._FailedTest) [ran] [tree 7a0ec79f56fe] [world 2f1906870a] (2026-11-06T02:46:00Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_overlap 2>&1 | tail -40` → ✗ exit 1 · Ran 7 tests in 13.7s (3 jobs, 16 at a time; slowest: LaneList 11s, Facts 1s, Overlap 0s) / FAILED (1 classes: test_lane_overlap.LaneList) [ran] [tree 27f3f55b5486] [world 2f1906870a] (2026-11-06T02:48:20Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_overlap 2>&1 | tail -40` → ✗ exit 1 · Ran 7 tests in 13.7s (3 jobs, 16 at a time; slowest: LaneList 11s, Facts 1s, Overlap 0s) / FAILED (1 classes: test_lane_overlap.LaneList) [ran] [tree 27f3f55b5486] [world 2f1906870a] (2026-11-06T02:48:20Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_overlap 2>&1 | tail -30` → exit 0 · Ran 7 tests in 10.9s (4 jobs, 16 at a time; slowest: LaneList.test_fm_lane_list_prints_an_overlap_line_for_a_pair_sharing_a_def_and_none_for_an_unrelated_lane 8s, LaneList.test_fm_lane_list_prints_no_ [ran] [tree f9fe4f709e34] [world 2f1906870a] (2026-11-06T02:48:52Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_overlap 2>&1 | tail -30` → exit 0 · Ran 7 tests in 10.9s (4 jobs, 16 at a time; slowest: LaneList.test_fm_lane_list_prints_an_overlap_line_for_a_pair_sharing_a_def_and_none_for_an_unrelated_lane 8s, LaneList.test_fm_lane_list_prints_no_ [ran] [tree f9fe4f709e34] [world 2f1906870a] (2026-11-06T02:48:52Z)
- (step 3) `python3 plugin/tests/run.py test_lane_overlap 2>&1 | tail -30` → exit 0 · Ran 7 tests in 10.9s (4 jobs, 16 at a time; slowest: LaneList.test_fm_lane_list_prints_an_overlap_line_for_a_pair_sharing_a_def_and_none_for_an_unrelated_lane 8s, LaneList.test_fm_lane_list_prints_no_ [ran] [tree f9fe4f709e34] [world 2f1906870a] (2026-11-06T02:48:52Z)
- (step 2) `python3 plugin/tests/run.py test_lane_overlap` → exit 0 · Ran 7 tests in 18.6s (4 jobs, 16 at a time; slowest: LaneList.test_fm_lane_list_prints_an_overlap_line_for_a_pair_sharing_a_def_and_none_for_an_unrelated_lane 16s, LaneList.test_fm_lane_list_prints_no [ran] [tree f9fe4f709e34] [world 2f1906870a] (2026-11-06T02:49:18Z)
- (step 3) `python3 plugin/tests/run.py test_lanes test_lane_twins test_lane_overlap` → exit 0 · Ran 193 tests in 341.4s (20 jobs, 16 at a time; slowest: Lanes 338s, LaneRecovery 180s, RaceEvidence 130s) / OK [ran] [tree 6299518747de] [world 2f1906870a] (2026-11-06T02:55:15Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_overlap 2>&1 | tail -n 15` → exit 0 · Ran 8 tests in 16.7s (4 jobs, 16 at a time; slowest: LaneList.test_fm_lane_list_prints_an_overlap_line_for_a_pair_sharing_a_def_and_none_for_an_unrelated_lane 12s, LaneList.test_fm_lane_list_prints_no [ran] [tree 0894d5b56108] [world 2f1906870a] (2026-11-06T02:57:13Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_overlap 2>&1 | tail -n 15` → exit 0 · Ran 8 tests in 16.7s (4 jobs, 16 at a time; slowest: LaneList.test_fm_lane_list_prints_an_overlap_line_for_a_pair_sharing_a_def_and_none_for_an_unrelated_lane 12s, LaneList.test_fm_lane_list_prints_no [ran] [tree 0894d5b56108] [world 2f1906870a] (2026-11-06T02:57:13Z)
- (step 4) `python3 plugin/tests/run.py test_lane_overlap 2>&1 | tail -n 15` → exit 0 · Ran 8 tests in 16.7s (4 jobs, 16 at a time; slowest: LaneList.test_fm_lane_list_prints_an_overlap_line_for_a_pair_sharing_a_def_and_none_for_an_unrelated_lane 12s, LaneList.test_fm_lane_list_prints_no [ran] [tree 0894d5b56108] [world 2f1906870a] (2026-11-06T02:57:13Z)
- (step 3) `python3 plugin/tests/run.py test_lanes test_lane_twins test_lane_overlap` → exit 0 · Ran 194 tests in 106.0s (179 jobs, 16 at a time; slowest: ProbeProvisional.test_revert_route_restores_the_dearer_pick_and_pauses_probing_for_twenty_lanes 41s, Lanes.test_another_lanes_merge_of_a_prove [ran] [tree 0894d5b56108] [world 2f1906870a] (2026-11-06T02:59:12Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_ambient test_board_export test_bookkeeping test_bus test_code test_design_tokens test_docs test_docsdrift test_doctor test_exam test_find test_genesis test_goal test_hooks test_inbox_spec test_lane_overlap test_lane_twins test_lanes test_left_out test_library test_mcp test_models test_moons_scale test_parallel test_proof test_rename_scan test_scaffold test_session_fixes test_showpieces test_site_build test_small_cards test_snapshots test_ui_signals && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · Ran 2278 tests in 1196.7s (820 jobs, 16 at a time; slowest: Proof 314s, OutcomeEscalation 276s, LeanKindGateHookDelay 254s) / FAILED (3 classes: test_rename_scan.RenameScan, test_docs.PluginFiles, tes [ran] [tree 0894d5b56108] [world 2f1906870a] (2026-11-06T03:19:40Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_ambient test_board_export test_bookkeeping test_bus test_code test_design_tokens test_docs test_docsdrift test_doctor test_exam test_find test_genesis test_goal test_hooks test_inbox_spec test_lane_overlap test_lane_twins test_lanes test_left_out test_library test_mcp test_models test_moons_scale test_parallel test_proof test_rename_scan test_scaffold test_session_fixes test_showpieces test_site_build test_small_cards test_snapshots test_ui_signals && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · Ran 2278 tests in 799.7s (1758 jobs, 16 at a time; slowest: LeanKindGateHookDelay 364s, LeanKindGateSessionLine 358s, LeanKindGateGuardAllow 352s) / FAILED (1 classes: test_site_build.CardsPage) [ran] [tree 623003e65b13] [world 2f1906870a] (2026-11-06T03:35:42Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_ambient test_board_export test_bookkeeping test_bus test_code test_design_tokens test_docs test_docsdrift test_doctor test_exam test_find test_genesis test_goal test_hooks test_inbox_spec test_lane_overlap test_lane_twins test_lanes test_left_out test_library test_mcp test_models test_moons_scale test_parallel test_proof test_rename_scan test_scaffold test_session_fixes test_showpieces test_site_build test_small_cards test_snapshots test_ui_signals && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 174 tests across 6 files. [47.89s] [ran] [tree 623003e65b13] [world 2f1906870a] (2026-11-06T03:46:08Z)
- (step 1) `PYTHON_CPU_COUNT=2 nice -n 10 python3 plugin/tests/run.py test_lane_overlap` → ✗ exit 1 · Ran 22 tests in 11.8s (7 jobs, 2 at a time; slowest: LaneList.test_fm_lane_list_prints_an_overlap_line_for_a_pair_sharing_a_def_and_none_for_an_unrelated_lane 6s, LaneList.test_uncommitted_lanes_overl [ran] [tree 0bd63bfe41dc] [world 2f1906870a] (2026-11-06T04:33:20Z)
- (step 2) `PYTHON_CPU_COUNT=2 nice -n 10 python3 plugin/tests/run.py test_lane_overlap` → exit 0 · Ran 23 tests in 63.5s (17 jobs, 2 at a time; slowest: LaneList.test_fm_lane_list_prints_an_overlap_line_for_a_pair_sharing_a_def_and_none_for_an_unrelated_lane 25s, LaneList.test_fm_lane_list_prints_n [ran] [tree 6207368b3314] [world 2f1906870a] (2026-11-06T04:39:53Z)
- (step 3) `PYTHON_CPU_COUNT=2 nice -n 10 python3 plugin/tests/run.py test_lanes test_lane_twins test_lane_overlap` → exit 0 · Ran 209 tests in 411.7s (192 jobs, 2 at a time; slowest: Lanes.test_a_merged_file_this_task_also_touched_still_stales_the_audit 41s, ProbeProvisional.test_revert_route_restores_the_dearer_pick_and_pau [ran] [tree 935b57b7a7df] [world 2f1906870a] (2026-11-06T05:36:08Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_ambient test_board_export test_bookkeeping test_bus test_code test_design_tokens test_docs test_docsdrift test_doctor test_exam test_find test_genesis test_goal test_hooks test_inbox_spec test_lane_overlap test_lane_twins test_lanes test_left_out test_library test_mcp test_models test_moons_scale test_parallel test_proof test_rename_scan test_scaffold test_session_fixes test_showpieces test_site_build test_small_cards test_snapshots test_ui_signals && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · Ran 2292 tests in 4539.6s (1600 jobs, 2 at a time; slowest: LeanKindGateSessionLine 486s, LeanKindGateHookDelay 470s, LeanKindGateGuardAllow 437s) / FAILED (2 classes: test_exam.LeanKindGateSessionLin [ran] [tree 935b57b7a7df] [world 2f1906870a] (2026-11-06T06:10:46Z)
- (step 1) `python3 plugin/tests/run.py test_lane_overlap` → exit 0 · Ran 0 tests in 1.0s (0 jobs, 16 at a time; slowest: ; cpu 0.8 s); 23 more green in the cache / OK [ran] [tree 5c36e2e359fd] [world 3c28630d6b] (2026-11-08T17:55:05Z)
- (audit self) `Read the merged diff: lane_overlap.py facts/overlap/scan/lines, lanes.py list hook, fmlane_overlap alias; test_lane_overlap green (23 tests), 4 steps and 3 ACs have evidence` → no issues [tree 5c36e2e359fd] (2026-11-08T17:55:10Z)
- (audit intent) `Compared ACs to diff: overlap() pairs lanes sharing an added def or non-hub file; lane list prints 'OVERLAP A and B: both add/touch ...' lines and an overlaps key in JSON, none when no pair; test_lanes still covered` → no issues [tree 5c36e2e359fd] (2026-11-08T17:55:10Z)
- (audit edge) `facts(): empty lane path, git failure/timeout, >MAX_LINES lane, oversized untracked file, symlinked or non-file untracked entries, binary read with errors=replace; hub files (CHANGELOG, MASTER, docs/map) excluded; dunder/test_/generic names ignored; pairs capped at 8; unreadable lane named under 'OVERLAP ?' and never paired` → no issues [tree 5c36e2e359fd] (2026-11-08T17:55:11Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_overlap` → exit 0 · Ran 0 tests in 1.6s (0 jobs, 16 at a time; slowest: ; cpu 1.3 s); 23 more green in the cache / OK [ran] [tree 423fc079fecc] [world 3c28630d6b] (2026-11-09T17:23:47Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_overlap` → exit 0 · Ran 0 tests in 1.6s (0 jobs, 16 at a time; slowest: ; cpu 1.3 s); 23 more green in the cache / OK [ran] [tree 423fc079fecc] [world 3c28630d6b] (2026-11-09T17:23:47Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes` → exit 0 · Ran 129 tests in 24.0s (100 jobs, 16 at a time; slowest: SelfChangeGate 5s, Land 4s, ProbeProvisional 4s; cpu 68.6 s); 130 more green in the cache / OK [ran] [tree 423fc079fecc] [world 3c28630d6b] (2026-11-09T17:23:47Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 745f0c3a0)` → as recorded before the merge, after lane tip 745f0c3a0 [tree 423fc079fecc] (2026-11-09T17:23:47Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 745f0c3a0)` → as recorded before the merge, after lane tip 745f0c3a0 [tree 423fc079fecc] (2026-11-09T17:23:47Z)
## Log
- 2026-11-06T02:34:16Z created
- 2026-11-06T02:34:24Z set scope=['plugin/lib/sampo/lane_overlap.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_lane_overlap.py', 'CHANGELOG.md']
- 2026-11-06T02:34:32Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3285.builder.md
- 2026-11-06T02:43:07Z focused
- 2026-11-06T02:43:11Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-06T02:47:31Z set scope=['plugin/lib/sampo/lane_overlap.py plugin/lib/fmlane_overlap.py plugin/lib/sampo/lanes.py plugin/tests/test_lane_overlap.py MASTER.md docs/map/files-lib-2.md CHANGELOG.md']
- 2026-11-06T02:47:33Z steer: scope widened to the fm shim, MASTER.md and docs/map/files-lib-2.md: the brief's standing rule needs a shim, a MASTER bullet and a map line for a new lib module (T-3285 step 2)
- 2026-11-06T17:39:24Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-afb7472a42a09803e (branch worktree-agent-afb7472a42a09803e kept: not merged); dropped: relocated beside the repo: the train left it out on a conflict and the Ward refuses git merge under .claude/worktrees; its branch is kept and merged into the new lane
- 2026-11-06T17:39:25Z lane: ~/.claude/foreman.lanes/T-3285 on foreman/T-3285
- 2026-11-06T17:43:08Z focused
- 2026-11-08T05:25:55Z merged foreman/T-3285 in merge train
- 2026-11-08T05:27:29Z verified: the full suite is green on e40817720, which contains fd8496308
- 2026-11-08T17:55:11Z close-prep: self, intent, edge audits; step 1 evidence rerun green; Docs impact set
- 2026-11-08T20:19:51Z land: close refused: T-3285 not finished, nothing ran:; audit missing: adversary or edge or maintainer or operator (files changed since the audit; re-audit) (security-sensitive: install.sh, plugin/cards/py-none-guard/card.json, plugin/evals/guard-force-push/prompt.md, plugin/evals/guard-publish/prompt.md, plugin/hooks/hooks.json, innerHTML, sha1(); record it in this close: --lens "adversary: <what you tried and what … @ 22c8e88d09da 745f0c3a0
- 2026-11-09T02:56:33Z land: close refused: T-3285 not finished, nothing ran:; audit missing: adversary or edge or maintainer or operator (files changed since the audit; re-audit) (security-sensitive: install.sh, plugin/cards/py-none-guard/card.json, plugin/evals/guard-force-push/prompt.md, plugin/evals/guard-publish/prompt.md, plugin/hooks/hooks.json, innerHTML, sha1(); record it in this close: --lens "adversary: <what you tried and what … @ 22c8e88d09da 745f0c3a0
- 2026-11-09T09:09:45Z land: close refused: T-3285 not finished, nothing ran:; edited outside scope [plugin/lib/sampo/lane_overlap.py plugin/lib/fmlane_overlap.py plugin/lib/sampo/lanes.py plugin/tests/test_lane_overlap.py MASTER.md docs/map/files-lib-2.md CHANGELOG.md]: plugin/tests/test_lane_overlap.py, plugin/lib/sampo/lane_overlap.py, plugin/lib/fmlane_overlap.py, plugin/lib/sampo/lanes.py, ANDON.md, MASTER.md, docs/map/files-lib-2.md;… @ 22c8e88d09da 745f0c3a0
- 2026-11-09T09:36:59Z set scope=['plugin/lib/sampo/lane_overlap.py plugin/lib/fmlane_overlap.py plugin/lib/sampo/lanes.py plugin/tests/test_lane_overlap.py MASTER.md docs/map/files-lib-2.md CHANGELOG.md', 'plugin/tests/test_lane_overlap.py', 'plugin/lib/sampo/lane_overlap.py', 'plugin/lib/fmlane_overlap.py', 'plugin/lib/sampo/lanes.py', 'ANDON.md', 'MASTER.md', 'docs/map/files-lib-2.md']
- 2026-11-09T09:36:59Z scope: the new lane_overlap module, its test and alias shim, its use in lanes.py, its map lines, and the builder's andon note
- 2026-11-09T15:41:28Z land: close refused: T-3285: the newest full sampo check on this tree failed (fm doctor): fix it and run sampo check again before closing; its lane is kept @ 22c8e88d09da 745f0c3a0
- 2026-11-09T17:27:06Z done
- 2026-11-09T17:27:09Z committed dcd8f03ec (1 file)
- 2026-11-09T17:27:12Z lane removed: ~/.claude/foreman.lanes/T-3285
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2768 [CLEAN M, done, 3 steps] The skills, commands and output style say Sampo (T-2742 step 5b): every prose Foreman in plugin/skills, plugin/commands and plugin/output…
- T-3268 [FEATURE M, active, 4 steps] Moon C-000616: lane_preview trial-merges every open lane branch against main and each other (git merge-tree) and lane list names the …
- T-2807 [CLEAN M, done, 3 steps] The foreman-ui mod says Sampo on screen: pane, band, toasts, README and tools text (T-2742 step 5) — lesson: Merge overlapping renames by…
- decision 2026-11-04: [cites: user steer 2026-11-04: MOON CATALOGUE AT SCALE: grow the Moons catalogue to 10,000 candidate moons, all about what Sampo can do for its user…
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_lane_twins.py, plugin/tests/test_lanes.py
## Close fields
CHANGELOG: sampo lane list now prints an OVERLAP line naming two open builder lanes that touch the same file or add the same function, so the lead can merge or stop one early (T-3285).
TITLE: Flag overlapping open builder lanes in lane list (T-3285)
LESSON: Overlap between parallel lanes is cheapest to catch while both are open, by comparing touched files and newly added function names.
NUMBERS: none: the diff adds lane_overlap.py (148 lines) and test_lane_overlap.py (229 lines); no overlap rate was measured.
DOCS: MASTER.md and docs/map/files-lib-2.md list the new module.
## Measurements
none: the diff adds lane_overlap.py (148 lines) and test_lane_overlap.py (229 lines); no overlap rate was measured.
## Lessons
- Overlap between parallel lanes is cheapest to catch while both are open, by comparing touched files and newly added function names.
## Files touched
- plugin/tests/test_lane_overlap.py
- plugin/lib/sampo/lane_overlap.py
- plugin/lib/fmlane_overlap.py
- plugin/lib/sampo/lanes.py
- ANDON.md
- MASTER.md
- docs/map/files-lib-2.md
