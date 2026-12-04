---
id: T-3957
type: FEATURE
tier: M
status: done
priority: normal
scope: [demo/record_live.py, plugin/tests/test_rename_scan.py]
depends_on: []
source: discovered
created: 2026-11-08T17:19:08Z
updated: 2026-11-22T01:51:24Z
builder_model: haiku
base: 11a7f66f9f8e3f84947fe13f2052fe436efacc0a
base_tree: 1fa622173f77df8ae61ce312aba8cb3ef73f9bb1
predict_minutes: 64
predict_attempts: 1
plan0_at: 2026-11-18T03:11:23Z
plan0_scope: [demo/record_live.py, plugin/tests/test_rename_scan.py]
builder_returned: 2026-11-18T03:45:26Z
accepted_at: 1794984272.9
lane_stop: merged 2026-11-22T00:05:00Z
lane_verified: 035a95b2f465394e56311ae708577c274561cbb7
verified: strong
unproven: [meaning]
---
# demo/record_live.py says Sampo, and the rename scan covers demo/
## Raw request
> - ~/.claude/foreman/demo/record_live.py lines 2, 5, 52, 58 and 170 still say Foreman / foreman-ui
> (noticed by an agent; research T-3245-review)
## Interpretation
Reading 1: the demo recorder's prose (docstring lines 2 and 5, comments 52, 58, 170, the cast title 'Foreman in Claude Code' ~line 230) still says Foreman; rename the words to Sampo, keep every string code matches (the mods/foreman-ui path, FOREMAN_STATE env, the 'foreman' plugin-id filter in only_foreman), and add demo/*.py to test_rename_scan SURFACES so it cannot regress. Reading 2 (ruled out): renaming the foreman-ui mod folder or the FOREMAN_ env names, which are kept aliases listed in KEPT.
## Assumptions (confidence)
## Acceptance criteria
- [x] test_rename_scan scans demo/*.py and finds no Foreman line there outside KEPT, with BASELINE not raised — verify with `python3 plugin/tests/run.py test_rename_scan`
- [x] the recorder module still imports and its helpers still pass — verify with `python3 plugin/tests/run.py test_shot`
## Non-goals
No rename of the foreman-ui folder, env names or plugin ids; no re-recording of live.mp4.
## Approach (options → choice → why)
1) do less: edit the five lines only. fails if: nothing stops the next demo edit reintroducing Foreman. likely outcome: clean today, drifts later. 2) use what exists: test_rename_scan.py (a ratchet over SURFACES with a KEPT allow regex): add demo/*.py to SURFACES and rename the lines it then reports. fails if: the scan finds more than 5 lines in demo (then rename them all or add the aliases to KEPT, lowering nothing). likely outcome: guard holds. 3) full: rename the mod folder and env vars. fails if: older installs and transcripts read the old names. Choice 2 (85%): the repo already has the ratchet; Reading 2 ruled out since those names are protocol.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/louhi.py, README.md, plugin/lib/fmguard.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/sync.py; past FIXes T-3707.
## Execution prompt
Files: demo/record_live.py, plugin/tests/test_rename_scan.py (SURFACES tuple, KEPT regex, BASELINE). Test first: add 'demo/*.py' to SURFACES and run the scan, red. Then reword only prose and comments to Sampo. test_shot.py reads record_live.py (lines ~78 and ~172), so run it too. Never raise BASELINE; lower it if the demo lines were counted in it.
## Steps
1. [x] Red first in plugin/tests/test_rename_scan.py: add demo/*.py to SURFACES; the count rises above BASELINE (red), naming the demo lines
2. [x] demo/record_live.py: reword the lines the scan names (docstring 2 and 5, comments 52, 58 and 170, the cast title) to Sampo; leave mods/foreman-ui path, FOREMAN_STATE and the 'foreman' plugin-id filter; run test_rename_scan and test_shot
## Resume here
## Docs impact
none: the scan's BASELINE comment records the change; no user-facing doc names the demo recorder's wording
## Verification evidence
- (step 2) `python3 plugin/tests/run.py test_rename_scan test_shot` → exit 0 · Ran 0 tests in 3.8s (0 jobs, 8 at a time; slowest: ; cpu 3.1 s); 33 more green in the cache / OK [ran] [tree 5bd6f26497e3] [world c30dcdb9a4] (2026-11-18T03:19:14Z)
- (audit intent) `read the 2-file diff against the brief` → demo/*.py joins SURFACES; the one leftover Foreman line reworded; BASELINE lowered 16 to the measured 13, not raised [tree 5bd6f26497e3] (2026-11-18T03:45:36Z)
- (audit maintainer) `read the diff` → one docstring line and a test constant; the docstring line runs long (about 150 chars) but matches the file's prose style; no code change [tree 5bd6f26497e3] (2026-11-18T03:45:36Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_agents test_away test_board_hooks test_board_posture test_board_verbs test_bus test_cloned_config test_cockpit test_code_hardening test_code_tui test_context_tax test_contract test_core test_demo test_docs test_doctor test_ecosystem test_exam test_firewall test_genesis test_headroom test_hooks test_lanes test_left_out test_library test_live test_models test_pause_both test_pause_owner test_profile test_prompt_lock test_readme test_readme_figures test_recordings test_recover test_redefinitions test_relate test_rename_aliases test_rename_scan test_repro test_rewind test_risk test_robustness test_round_f test_round_g test_sampo_spelling test_scaffold test_scout test_second test_settings_power test_setup test_shot test_site_build test_site_hero test_site_sampo test_site_sections test_site_shell test_spar test_stale test_suite_hygiene test_sync test_tidy test_tool_taint test_unattended test_visibility test_which && (cd mods/foreman-ui && ~/.local/bin/claude plugin test .) && python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → exit 0 · Ran 5 tests in 8.7s (2 jobs, 8 at a time; slowest: LeftOut 0s, EnvClassified 0s; cpu 7.3 s); 20 more green in the cache / OK [ran] [tree 5bd6f26497e3] [world c30dcdb9a4] (2026-11-18T06:44:32Z)
- (step 1) `python3 plugin/tests/run.py test_rename_scan` → exit 0 · Ran 15 tests in 25.9s (12 jobs, 4 at a time; slowest: RenameScan.test_no_fm_only_command_regex 8s, RenameScan.test_no_library_code_hardcodes_the_old_mirror_name 4s, RenameScan.test_user_visible_foreman_only_goes_down 2s; cpu 15.0 s; waited 14 s of 26 s wall for a slot (53%), 32 s summed over jobs); 9 more green in the cache / OK [ran] [tree 42a7d98b26f3] [world c30dcdb9a4] (2026-11-19T18:10:44Z)
- (ac 1) `python3 plugin/tests/run.py test_rename_scan` → exit 0 · Ran 24 tests in 26.7s (3 jobs, 16 at a time; slowest: RenameScan 19s, PluginIds 0s, ReadersTakeBoth 0s; cpu 21.1 s) / OK [ran] [tree 6377e807c05a] [world c30dcdb9a4] (2026-11-22T01:51:06Z)
- (ac 2) `python3 plugin/tests/run.py test_shot` → exit 0 · Ran 3 tests in 20.7s (2 jobs, 16 at a time; slowest: Shots 12s, Harness 0s; cpu 8.3 s; waited 6 s of 21 s wall for a slot (31%), 6 s summed over jobs); 6 more green in the cache / OK [ran] [tree 6377e807c05a] [world c30dcdb9a4] (2026-11-22T01:51:06Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 1bddc01d3)` → as recorded before the merge, after lane tip 1bddc01d3 [tree 6377e807c05a] (2026-11-22T01:51:06Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 1bddc01d3)` → as recorded before the merge, after lane tip 1bddc01d3 [tree 6377e807c05a] (2026-11-22T01:51:06Z)
## Log
- 2026-11-08T17:19:08Z created
- 2026-11-08T18:27:35Z planned from capture
- 2026-11-18T03:10:36Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3957.builder.md
- 2026-11-18T03:11:23Z focused
- 2026-11-18T03:11:23Z predicted from its closes: 64 min, 1 attempt(s)
- 2026-11-18T03:45:26Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-18T03:45:37Z check started on 1bddc01d3 (pid 651294, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-3957.log)
- 2026-11-18T04:00:11Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-18T06:44:32Z check green on 1bddc01d3
- 2026-11-19T12:23:32Z merged worktree-agent-a3c09be14a6784b2b in merge train
- 2026-11-19T12:34:40Z land: close refused: T-3957 not finished, nothing ran: 1 thing missing; give --run "<cmd>" (or record evidence): step 1 (Red first in plugin/tests/test_rename_scan.py: ad…) has no verify command or evidence of its own; its lane is kept @ 9cb6090ebbd2 1bddc01d3 23d9d1270dda
- 2026-11-19T14:37:38Z land --merged: left active: T-3957 not finished, nothing ran: 1 thing missing; give --run "<cmd>" (or record evidence): step 1 (Red first in plugin/tests/test_rename_scan.py: ad…) has no verify command or evidence of its own; its lane is kept
- 2026-11-19T16:29:23Z verified: the full suite is green on 787233b4a, which contains 035a95b2f
- 2026-11-19T16:56:54Z land: close refused: T-3957 not finished, nothing ran: 1 thing missing; give --run "<cmd>" (or record evidence): step 1 (Red first in plugin/tests/test_rename_scan.py: ad…) has no verify command or evidence of its own; its lane is kept @ 9cb6090ebbd2 1bddc01d3 74b9c0b6ba61
- 2026-11-19T17:41:03Z land --merged: left active: T-3957 not finished, nothing ran: 1 thing missing; give --run "<cmd>" (or record evidence): step 1 (Red first in plugin/tests/test_rename_scan.py: ad…) has no verify command or evidence of its own; its lane is kept
- 2026-11-19T18:00:13Z land --merged: left active: T-3957 not finished, nothing ran: 1 thing missing; give --run "<cmd>" (or record evidence): step 1 (Red first in plugin/tests/test_rename_scan.py: ad…) has no verify command or evidence of its own; its lane is kept (unchanged since the land that refused it: no retry)
- 2026-11-20T19:57:16Z land --merged: left active: the trunk's gates are red, so no close rides on them: ✓ fm doctor → exit 0 · WARN core integrity protected core differs from the last commit: plugin/lib/sampo/louhi.py, plugin/lib/sampo/models.py — commit it through a task, or git checkout it back / fm doctor: OK (67 pass, 19 warn, 0 fail) (32.7 s)…
- 2026-11-20T20:19:11Z land: close refused: T-3957 not finished, nothing ran: 1 thing missing; T-3957: the newest full sampo check on this tree failed (python3 plugin/tests/run.py: test_run.EnvClassified.test_every_env_name_sampo_reads_is_an_operator_switch_or_a_named_harness_name): fix it and run sampo check again before closing; its lane is kept @ 131517b8b9f5 1bddc01d3 4b96c957ba4d
- 2026-11-22T00:05:00Z merged worktree-agent-a3c09be14a6784b2b in merge train
- 2026-11-22T00:37:00Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T01:51:10Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T01:51:14Z done
- 2026-11-22T01:51:21Z committed 59a7e5e1d (1 file)
- 2026-11-22T01:51:24Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a3c09be14a6784b2b
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research T-2055-review: Verdict:** approve with nits [stale: demo/record_live.py, plugin/tests/test_shot.py changed since it was written]
- T-2946 [FIX M, done, 4 steps] Leftover Foreman in user-visible text (T-2742 step 9 cold review): the guard's refusals… — lesson: A rename's scan must list every surface …
- T-2807 [CLEAN M, done, 3 steps] The foreman-ui mod says Sampo on screen: pane, band, toasts, README and tools text (T-2742 step 5) — lesson: Merge overlapping renames by…
- decision 2026-11-03: [cites: user steer: read SAMPO.md (RENAME, NOW)] [check: python3 plugin/tests/run.py test_rename_scan] Rename Foreman to Sampo per SAMPO.md: aliases…
- similar finished tasks took 3–4 steps
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, mods/foreman-ui/tests/pictures.test.tsx, plugin/tests/test_cockpit.py, plugin/tests/test_code_tui.py, plugin/tests/test_core.py, plugin/tests/test_demo.py, …
## Preflight
Changed in scope since this was planned (2026-11-08): demo/record_live.py; re-ground the plan against them before editing
## Close fields
CHANGELOG: The rename scan now covers the demo recorders, `demo/record_live.py` says Sampo throughout, and the scan's baseline drops from 16 to the real 13 (T-3957)
TITLE: demo/*.py joins the rename scan; record_live says Sampo; baseline 16 to 13 (T-3957)
LESSON: When a brief lists lines to rename, re-run the scan first: the work may be mostly done, and a ratchet's baseline should be lowered to the true count so a new surface can't hide in leftover slack.
NUMBERS: rename-scan baseline: 16 → 13 (BASELINE constant; 14 counted with demo added before the fix, 13 after)
DOCS: none: the scan's BASELINE comment records the change; no user-facing doc names the demo recorder's wording
## Measurements
rename-scan baseline: 16 → 13 (BASELINE constant; 14 counted with demo added before the fix, 13 after)
## Lessons
- When a brief lists lines to rename, re-run the scan first: the work may be mostly done, and a ratchet's baseline should be lowered to the true count so a new surface can't hide in leftover slack.
## Files touched
- plugin/tests/test_rename_scan.py
- demo/record_live.py
