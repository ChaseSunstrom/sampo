---
id: T-4408
type: CLEAN
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-11T22:02:50Z
updated: 2026-11-11T23:17:40Z
base: d62eb9acf78c66e7196a018b6aeb5582b15e6a34
base_tree: cc1a740c863bc78d6941b216e9fbd0723ac66a26
predict_minutes: 1
predict_attempts: 1
plan0_at: 2026-11-11T22:03:10Z
plan0_scope: []
check_state: running
check_tip: a7aa817f78b6dfa335f0438ac75a724dd9d2d344
check_pid: 2320128
check_ticks: 21581382
check_tries: 2
check_log: ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4408.log
lane_stop: merged 2026-11-11T23:05:06Z
verified: ok
unproven: [docs]
lane_verified: 94fa26c3c8ebdf988174bf4a29a9a085cc7e8082
---
# CLEAN: docs/map/files-lib-1.md is 3 KB from its read cap and four waiting lanes add 5 KB: move fmcore..fmevolve to a new shard files-lib-5 with their MASTER.md links
## Raw request
> CLEAN: docs/map/files-lib-1.md is 3 KB from its read cap and four waiting lanes add 5 KB: move fmcore..fmevolve to a new shard files-lib-5 with their MASTER.md links
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] files-lib-1.md is under 70,000 bytes, every moved entry is whole in files-lib-5.md and its MASTER.md index line links there, and the map checks pass — verify with `python3 plugin/tests/run.py test_selfcheck test_docs`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] move the block of entries no waiting lane touches (fmcore to fmevolve) to docs/map/files-lib-5.md and relink their MASTER.md index lines
## Resume here
## Docs impact
docs/map/files-lib-5.md (new shard), docs/map/files-lib-1.md, MASTER.md (20 index links)
## Verification evidence
- (step 1) `sampo check: fm doctor; python3 plugin/tests/e2e/roundtrip.py; python3 plugin/tests/bench_hooks.py --runs 20; claude plugin test mods/foreman-ui; python3 plugin/tests/run.py; fm replay` → exit 0 · 6 passed on this tree (run 2026-11-11 20:42 UTC, code_tree 532aec9a3520, from a train, the suite on 408 affected module(s) on the same code tree) [ran] [tree 7532b38d69ee] [world c30dcdb9a4] (2026-11-11T22:05:09Z)
- (step 1) `python3 plugin/tests/run.py test_selfcheck test_docs` → exit 0 · Ran 29 tests in 167.3s (6 jobs, 16 at a time; slowest: Site 2s, TaskLifecycle 1s, BoardClose 0s; cpu 10.2 s; waited 377 s for a slot); 118 more green in the cache / OK [ran] [tree 2dcb14d081f2] [world c30dcdb9a4] (2026-11-11T22:11:13Z)
- (ac 1) `python3 plugin/tests/run.py test_selfcheck test_docs` → exit 0 · Ran 5 tests in 34.6s (4 jobs, 16 at a time; slowest: TaskLifecycle 1s, BoardClose 0s, BoardSurfaces 0s; cpu 6.3 s; waited 62 s for a slot); 136 more green in the cache / OK [ran] [tree 2dcb14d081f2] [world c30dcdb9a4] (2026-11-11T22:11:48Z)
- (audit self) `ran split_shard.py's own refusals (every moved entry has exactly one MASTER.md index line that linked the old shard; no name twice), then read the diff's stat and the new shard's head and tail` → 20 entries (26 lines) moved byte for byte, the old shard keeps its head, its details wrapper and every other entry; no waiting lane's hunk meets the moved lines (hub_hunks.sh: 4 branches change the shard, 7 change MASTER.md, none inside the moved ranges), so the four lanes merge clean [tree 2dcb14d081f2] (2026-11-11T22:11:49Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_rules test_ambient test_board_export test_board_verbs test_bookkeeping test_breaker test_bus test_code test_contract test_crash_hygiene test_design_tokens test_docexamples test_docs test_docsdrift test_doctor test_doctrace test_ecosystem test_exam test_find test_followups test_foresight test_gatemap test_genesis test_goal test_hooks test_inbox_spec test_lane_land test_lanes test_left_out test_library test_mcp test_models test_moons_scale test_parallel test_proof test_racemetrics test_readme test_redefinitions test_rename_aliases test_rename_scan test_resilience test_robustness test_run_cache test_scaffold test_scout test_selfcheck test_serve test_session_fixes test_showpieces test_site test_site_build test_site_hero test_site_shell test_small_cards test_snapshots test_suite_hygiene test_ui_signals test_unattended && cd mods/foreman-ui && ~/.local/bin/claude plugin test . && python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → ✗ exit 124 · not run class: test_code_tui.Command.test_extensions_load_from_foremans_home_and_never_from_the_project / run.py: stopped at its deadline [ran] [tree 2dcb14d081f2] [world c30dcdb9a4] (2026-11-11T22:34:38Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_rules test_ambient test_board_export test_board_verbs test_bookkeeping test_breaker test_bus test_code test_contract test_crash_hygiene test_design_tokens test_docexamples test_docs test_docsdrift test_doctor test_doctrace test_ecosystem test_exam test_find test_followups test_foresight test_gatemap test_genesis test_goal test_hooks test_inbox_spec test_lane_land test_lanes test_left_out test_library test_mcp test_models test_moons_scale test_parallel test_proof test_racemetrics test_readme test_redefinitions test_rename_aliases test_rename_scan test_resilience test_robustness test_run_cache test_scaffold test_scout test_selfcheck test_serve test_session_fixes test_showpieces test_site test_site_build test_site_hero test_site_shell test_small_cards test_snapshots test_suite_hygiene test_ui_signals test_unattended && (cd mods/foreman-ui && ~/.local/bin/claude plugin test .) && python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → exit 0 · Ran 11 tests in 18.0s (11 jobs, 16 at a time; slowest: RenameAliases.test_nothing_but_the_shims_names_an_old_module 7s, RenameAliases.test_completion_and_help_teach_the_sampo_names 1s, RenameAliases.t [ran] [tree 2dcb14d081f2] [world c30dcdb9a4] (2026-11-11T22:51:50Z)
- (ac 1) `python3 plugin/tests/run.py test_selfcheck test_docs` → exit 0 · Ran 37 tests in 174.0s (6 jobs, 16 at a time; slowest: Site 2s, CardDates 0s, DocTrace 0s; cpu 9.6 s; waited 410 s for a slot); 150 more green in the cache / OK [ran] [tree 57c6f0b12de4] [world c30dcdb9a4] (2026-11-11T23:08:06Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a7aa817f7)` → as recorded before the merge, after lane tip a7aa817f7 [tree 57c6f0b12de4] (2026-11-11T23:08:06Z)
## Log
- 2026-11-11T22:02:50Z created
- 2026-11-11T22:02:54Z lane: ~/.claude/foreman.lanes/T-4408 on foreman/T-4408
- 2026-11-11T22:03:10Z focused
- 2026-11-11T22:03:10Z predicted from its closes: 1 min, 1 attempt(s)
- 2026-11-11T22:11:49Z check started on a7aa817f7 (pid 4108210, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4408.log)
- 2026-11-11T22:34:38Z check started on a7aa817f7 (pid 2320128, try 2, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4408.log)
- 2026-11-11T23:05:06Z merged foreman/T-4408 in merge train
- 2026-11-11T23:08:16Z done
- 2026-11-11T23:08:23Z lane removed: ~/.claude/foreman.lanes/T-4408
- 2026-11-11T23:17:40Z verified: the full suite is green on 94fa26c3c
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2915 [FEATURE M, done, 4 steps] MASTER.md opens whole in one Read: each over-long section moves to docs/map shards, MASTER.md keeps a one-line-per-entry index with lin…
- T-4057 [FIX S, done, 2 steps] FIX: docs/map/files-lib-3.md sits at 89,990 of its 90,000-byte limit after T-3482… — lesson: a hard cap needs a soft warning ahead of it, o…
- T-2952 [CLEAN S, done, 1 steps] Ideas --model local follow-ups: with no local profile all lenses run on one thread at up…
- decision 2026-11-05: Recommendation: keep the notes as the cold read for these files; the fm*.py aliases point at plugin/lib/sampo, so a session reading them should open…
- similar finished tasks took 1–4 steps
## Close fields
CHANGELOG: none (the map's entries moved between files; no behaviour changed)
TITLE: docs/map/files-lib-1 split: fmcore to fmevolve move to files-lib-5 (T-4408)
LESSON: A shared file with a size cap fills from the lanes that are waiting, not only from what is on the trunk: the warning has to add up what the waiting lanes bring, or the first sign is a red train.
NUMBERS: files-lib-1.md 86,822 to 64,793 bytes; files-lib-5.md 22,371 bytes; 20 entries and 20 MASTER.md links moved; the four waiting lanes add 5,077 bytes
DOCS: docs/map/files-lib-5.md (new shard), docs/map/files-lib-1.md, MASTER.md (20 index links)
## Measurements
files-lib-1.md 86,822 to 64,793 bytes; files-lib-5.md 22,371 bytes; 20 entries and 20 MASTER.md links moved; the four waiting lanes add 5,077 bytes
## Lessons
- A shared file with a size cap fills from the lanes that are waiting, not only from what is on the trunk: the warning has to add up what the waiting lanes bring, or the first sign is a red train.
## Files touched
- MASTER.md
- docs/map/files-lib-1.md
- docs/map/files-lib-5.md
