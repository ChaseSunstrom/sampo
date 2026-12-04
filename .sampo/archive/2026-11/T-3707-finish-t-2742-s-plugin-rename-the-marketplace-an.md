---
id: T-3707
type: FIX
tier: L
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-07T19:33:40Z
updated: 2026-11-08T07:27:26Z
rival_at: 2026-11-07T19:39:59Z
base: cf502ccf83f955af9239a092d563cbdf15f9d967
base_tree: 41ca6f3232427b45628078ecd11651dbf33ec9d6
plan0_at: 2026-11-07T19:40:41Z
plan0_scope: []
lane_stop: merged 2026-11-08T03:18:22Z
lane_verified: 912273cc4c6f68101046c23d2cfda20ff25abe7a
verified: ok
unproven: [docs, infra, tui-unshot, ui-unshot]
---
# Finish T-2742's plugin rename: the marketplace and plugin ids become sampo (sampo@sampo, sampo-ui@sampo, sampo-design@sampo) with a one-step migration of this machine's Claude Code settings (enabledPlugins and the marketplace entry swapped, never both ids loaded at once, undo kept); T-2742 closed with step 5 'plugin ids' ticked while the manifest and marketplace still say foreman
## Raw request
> Finish T-2742's plugin rename: the marketplace and plugin ids become sampo (sampo@sampo, sampo-ui@sampo, sampo-design@sampo) with a one-step migration of this machine's Claude Code settings (enabledPlugins and the marketplace entry swapped, never both ids loaded at once, undo kept); T-2742 closed with step 5 'plugin ids' ticked while the manifest and marketplace still say foreman
## Interpretation
Reading 1 (chosen): finish the rename the user asked about. T-2742 ticked step 5 (plugin ids) on evidence that only covered text (T-2779, T-2807..T-2810, T-2768, T-2775 say Sampo); the ids were split off to T-2879, which renamed the plugins inside the 'foreman' marketplace (sampo@foreman, a renames map, readers take both, producers respelled) but never merged: a merge train left it out on 2026-11-07 (test_drive_wait wrote foreman:fm-builder), and its probe (research T-2879-probe) kept the marketplace name foreman because a renamed marketplace.json doesn't reach installs (the configured name is the add-time name). This task carries T-2879's lane (merged in, 5 conflicts resolved toward build) and finishes it: marketplace sampo, ids sampo@sampo, sampo-ui@sampo, sampo-design@sampo, and an explicit 'sampo migrate plugins' that re-adds the marketplace under its new name for a directory-source install (this machine, every install.sh install). Readers take sampo@sampo, sampo@foreman and foreman@foreman for good. Repo folders keep their paths (./plugin, ./mods/foreman-ui, ./plugins/foreman-design): ~1,000 files and live sessions' CLAUDE_PLUGIN_ROOT name them. Reading 2 (ruled out): only explain why and correct T-2742's record; the user's follow-up brief asks for the rename and the migration.
## Assumptions (confidence)
## Acceptance criteria
- [x] The marketplace is named sampo with plugins sampo, sampo-ui and sampo-design (renames map from the foreman names), each plugin.json agrees, Sampo's id readers take sampo@sampo, sampo@foreman and foreman@foreman, nothing outside the allowlist writes an old id, and Claude Code validates the marketplace — verify with `nice -n 19 python3 plugin/tests/run.py test_rename_scan test_rename_aliases && claude plugin validate .`
- [x] sampo migrate plugins on a temp HOME shaped like this machine's (made-up values): --dry-run changes nothing and lists the swap; apply adds marketplace sampo (same directory), enables sampo@sampo and sampo-ui@sampo and removes foreman@foreman and foreman-ui@foreman in the same write (never both enabled), backs up settings.json, installed_plugins.json and known_marketplaces.json; a rerun changes nothing; --undo restores all three byte for byte — verify with `nice -n 19 python3 plugin/tests/run.py test_migrate`
- [x] sampo doctor flags a machine still on an old id (foreman@foreman, sampo@foreman) and names sampo migrate plugins; both ids enabled at once is flagged as a double load — verify with `nice -n 19 python3 plugin/tests/run.py test_doctor`
- [x] Docs, installers and CLI tests pass with the new ids (README, INSTALL, MASTER, install.sh, uninstall.sh, reset-claude.sh) — verify with `nice -n 19 python3 plugin/tests/run.py test_docs test_setup test_cli`
## Non-goals
Renaming the repo folders mods/foreman-ui and plugins/foreman-design; migrating a GitHub- or git-sourced marketplace (it keeps working as sampo@foreman through the renames map; migrate prints the manual re-add); running the migration on the real ~/.claude (the main thread does it after the merge); copying the mod's $.store cache (goodOptions, rebuilt from pluginConfigs).
## Approach (options → choice → why)
1) use what exists: T-2879's lane (renames map, c.NAMESPACES and c.plugin_ids readers, respelled producers) and homemove.py's migrate pattern (manifest, backup, undo, atomic _write), extended: one JSON swap per file (settings.json, installed_plugins.json, known_marketplaces.json), each written atomically after a backup of all three; --undo restores them byte for byte; a rerun is a no-op. The swap adds marketplace sampo (same directory source), enables sampo@sampo and sampo-ui@sampo and drops every old id from enabledPlugins and the install record in the same write, moving pluginConfigs; the old 'foreman' marketplace entry goes when it names the same directory. Likely outcome: the next Claude Code start loads Sampo once, as sampo@sampo. Fails if: Claude Code rejects a hand-written install record (the record points at the in-place source; undo restores). 2) claude plugin marketplace add / install / uninstall: fails if a start lands between the writes (both ids or neither load), and the Ward refuses it without a plugin grant. 3) do less: keep marketplace foreman and T-2879's sampo@foreman: fails the user's ask (sampo@sampo). 4) Renames map only and tell users to re-add the marketplace: fails 'run everything yourself'. Choice 1 (85%): it reuses both pieces that exist and is the only one that swaps ids in one write per file.
## Risks and rollback
What fails: Claude Code may not load a hand-written install record (undo restores all three files byte for byte from the backups; doctor names the undo); a session open during the move keeps the ids it started with until restart (T-2879's as_loaded keeps its text in foreman:); /foreman: commands stop resolving once a session starts on sampo@sampo (Claude Code has no namespace alias; readers still take foreman: in logs and hook input). Rollback: sampo migrate plugins --undo, then git revert of the merge. Blast: settings and install records only; the repo and state are untouched.
Blast radius (sampo graph blast): co-changes INSTALL.md, README.md, plugin/tests/test_setup.py, .claude-plugin/marketplace.json, plugin/tests/test_rename_scan.py.
## Execution prompt
Merge foreman/T-2879; tests first (manifest names, plugin_ids order, migrate apply/undo/idempotent/no double enable on a temp HOME shaped like this machine's, doctor flag naming the migrate command); then core MARKET=sampo with MARKETS read, manifests, installers (install.sh, uninstall.sh, reset-claude.sh), docs, mod refs, doctor, sampo migrate plugins. Never touch the real ~/.claude.
## Steps
1. [x] Merge foreman/T-2879 (plugins renamed in the foreman marketplace, readers take both, producers respelled); resolve its 5 conflicts toward build
2. [x] Red tests: manifest and marketplace names, plugin_ids order, migrate plugins apply/undo/idempotent/no double enable, doctor flag naming the migrate command
3. [x] Marketplace sampo: core MARKET and MARKETS, manifests, installers, docs, the mod's references, test allowlists
4. [x] sampo migrate plugins (dry run, apply, undo) and doctor's plugin-move check
5. [x] Run the suites niced, claude plugin validate ., record evidence, commit
## Resume here
## Docs impact
README.md, INSTALL.md, MASTER.md, plugin/README.md, docs/map/*.md, BUILD_PROMPT.md, CHANGELOG.md
## Verification evidence
- (step 1) `nice -n 19 python3 plugin/tests/run.py test_rename_scan test_lane_land test_builder_mark` → exit 0 · Ran 9 tests in 22.1s (6 jobs, 16 at a time; slowest: CloseFields.test_only_a_building_agents_trailing_lines_for_an_open_lane_with_commits_are_recorded 5s, CloseFields.test_the_close_reads_the_fields_a [ran] [tree 669e9266190d] [world 2f1906870a] (2026-11-07T19:46:09Z)
- (step 2) `nice -n 19 python3 plugin/tests/run.py test_migrate.MigratePlugins test_rename_scan.PluginIds test_rename_scan.ReadersTakeBoth test_doctor.DoctorDualInstall` → ✗ exit 1 · Ran 30 tests in 6.5s (4 jobs, 16 at a time; slowest: MigratePlugins 1s, DoctorDualInstall 1s, ReadersTakeBoth 0s) / FAILED (4 classes: test_migrate.MigratePlugins, test_doctor.DoctorDualInstall, test_ [ran] [tree db708f172222] [world 2f1906870a] (2026-11-07T19:49:04Z)
- (step 2) `nice -n 19 python3 plugin/tests/run.py test_migrate.MigratePlugins test_rename_scan.PluginIds test_rename_scan.ReadersTakeBoth test_doctor.DoctorDualInstall` → exit 0 · Ran 0 tests in 1.4s (0 jobs, 16 at a time; slowest: ); 30 more green in the cache / OK [ran] [tree d5367f0a53e9] [world 2f1906870a] (2026-11-07T20:03:57Z)
- (step 3) `scratchpad/t3707/live_check.sh: a scratch CLAUDE_CONFIG_DIR shaped like this machine's (foreman@foreman, foreman-ui@foreman, directory marketplace foreman), the real claude 2.1.319` → dry run lists foreman@foreman -> sampo@sampo, foreman-ui@foreman -> sampo-ui@sampo; move done; rerun: nothing to move; claude plugin list: sampo@sampo and sampo-ui@sampo enabled, read in place, no @foreman id; one claude -p start ran each plugin's hook once with data folders sampo-sampo and sampo-ui-sampo; --undo: all three files sha256 identical to before [tree d5367f0a53e9] (2026-11-07T20:05:53Z)
- (step 3) `nice -n 19 python3 plugin/tests/run.py test_rename_scan test_rename_aliases && claude plugin validate .` → exit 0 · Validating marketplace manifest: ~/.claude/foreman/.claude/worktrees/agent-a7055696c3cab9f5d/.claude-plugin/marketplace.json / ✔ Validation passed [ran] [tree 4d9fd4d0bac5] [world 2f1906870a] (2026-11-07T20:08:31Z)
- (step 4) `nice -n 19 python3 plugin/tests/run.py test_migrate test_doctor` → exit 0 · Ran 90 tests in 12.9s (42 jobs, 16 at a time; slowest: ViewsRepair 7s, Migrate.test_a_run_killed_after_the_move_resumes 4s, Migrate.test_moves_links_backs_up_and_the_record_reads_back 4s); 63 more gre [ran] [tree 4d9fd4d0bac5] [world 2f1906870a] (2026-11-07T20:08:47Z)
- (step 5) `sampo check: fm doctor; python3 plugin/tests/e2e/roundtrip.py; python3 plugin/tests/bench_hooks.py --runs 20; claude plugin test mods/foreman-ui; python3 plugin/tests/run.py; fm replay` → ✗ exit 1 · 3 of 6 failed: test_fast_equiv.Passthrough · python3 plugin/tests/e2e/roundtrip.py → ✗ exit 1 · PASS  reinstall: identical wiring: {} / roundtrip: 16/17 checks passed; python3 plugin/tests/bench_hooks.py --runs 20 → ✗ exit 1 · SessionEnd                  70.3   180.4     150  [0] / machine busy (load 2.5 per core): judged by each hook's CPU time, not wall time (T-0805); python3 plugin/tests/run.py → ✗ exit 1 · Ran 7691 tests in 1127.6s (2282 jobs, 16 at a time; slowest: Rendered 170s, Ship 169s, JudgeHome 104s) / FAILED (1 classes: test_fast_equiv.Passthrough) [ran] [tree 4d9fd4d0bac5] [world 2f1906870a] (2026-11-07T20:35:07Z)
- (audit self) `read the builder's report: rename plus T-2879's merge, migration with dry run, undo and a real Claude Code check; its targeted tests green (837 run); the full gate runs in its train` → no issues [tree 673f04ab6c3f] (2026-11-07T21:47:06Z)
- (audit intent) `read the builder's report: rename plus T-2879's merge, migration with dry run, undo and a real Claude Code check; its targeted tests green (837 run); the full gate runs in its train` → no issues [tree 673f04ab6c3f] (2026-11-07T21:47:07Z)
- (step 5) `nice -n 10 python3 plugin/tests/run.py test_bench_hooks test_exam -k HotPathImports -k LeanKindGateSessionLine` → ✗ exit 1 · Ran 3 tests in 13.2s (2 jobs, 16 at a time; slowest: LeanKindGateSessionLine 13s, HotPathImports 2s) / FAILED (2 classes: test_bench_hooks.HotPathImports, test_exam.LeanKindGateSessionLine) [ran] [tree 4a602617ea41] [world 3c28630d6b] (2026-11-08T00:59:25Z)
- (step 5) `nice -n 10 python3 plugin/tests/run.py test_bench_hooks test_exam -k HotPathImports -k LeanKindGateSessionLine` → exit 0 · Ran 3 tests in 13.5s (3 jobs, 16 at a time; slowest: LeanKindGateSessionLine 13s, HotPathImports.test_the_hot_events_load_no_heavy_module 2s, HotPathImports.test_core_finds_tempfiles_folder_and_makes_ [ran] [tree b28d91489766] [world 3c28630d6b] (2026-11-08T01:02:37Z)
- (audit self) `merged foreman/build: core.py's SKILL_FOR conflict resolved to the sampo: names plus T-3703's new readme entry as sampo:readme-visuals; two foreman:readme-visuals references that arrived with T-3703 (hooks.py's README nudge, write-docs SKILL.md) and test_readme renamed too; test_readme, test_rename_scan, test_rename_aliases, test_core, test_hooks and test_skills green (516 tests)` → no issues [tree 3e966a992e05] (2026-11-08T02:39:23Z)
- (audit intent) `the plugin id is sampo@sampo and every skill id in what ships says sampo:, with old names still accepted where typed` → no issues [tree 3e966a992e05] (2026-11-08T02:39:24Z)
- (audit intent) `diffed the landed merge (912273cc4 vs first parent) against the four criteria: marketplace.json and three plugin.json names, c.plugin_ids/old_plugin_ids readers in core.py, pluginmove.py swap+undo, doctor.check_half_moved, docs/installers updated; T-2742's step 5 claim (ids still foreman) is now true on the manifests` → no issues [tree 281b9f00f686] (2026-11-08T04:22:28Z)
- (audit adversary) `read plugin/lib/sampo/pluginmove.py: it only parses three JSON files under CLAUDE_CONFIG_DIR, refuses a non-object file, a git/github marketplace, a foreign sampo marketplace and a folder whose marketplace.json still says foreman, and joins the marketplace.json plugin source path only to read plugin.json (no exec of any string); writes go through write_atomic to realpath after sha-checked byte backups; install.sh/uninstall.sh interpolate only fixed ids` → no issues [tree 281b9f00f686] (2026-11-08T04:22:28Z)
- (audit edge) `read _plan/_apply/_undo in pluginmove.py: rerun with nothing old returns None (no-op); both ids enabled collapse to one key via _rekey; settings.json as a symlink is written through realpath; a missing file is recorded existed=false and removed on undo; a file changed after the move is kept as .replaced then restored with a warning; a backup missing or hash-mismatched aborts before any restore; interrupted move leaves status moving which undo accepts` → no issues [tree 281b9f00f686] (2026-11-08T04:22:28Z)
- (audit operator) `dry run lists the swap and states backups go to <config>/sampo-migrate-plugins; doctor check_half_moved WARNs on an old id or a double load and names 'sampo migrate plugins' with --dry-run and --undo; install.sh runs the migrate when an old id is recorded, else installs sampo@sampo, and says how to undo and to restart sessions; uninstall.sh and reset-claude.sh keep/remove both old and new ids` → no issues [tree 281b9f00f686] (2026-11-08T04:22:29Z)
- (audit maintainer) `146 files but mechanical: ids come from c.MARKET, c.plugin_ids and c.old_plugin_ids rather than literals; test_rename_scan pins an allowlist so nothing outside it writes an old id; new tests cover migrate apply/undo/idempotent (test_migrate.py, 222 lines) and the doctor flag; docs (README, INSTALL, MASTER, docs/map, CHANGELOG) updated in the same merge` → no issues [tree 281b9f00f686] (2026-11-08T04:22:29Z)
- (ac 1) `nice -n 19 python3 plugin/tests/run.py test_rename_scan test_rename_aliases && claude plugin validate .` → exit 0 · Validating marketplace manifest: ~/.claude/foreman/.claude-plugin/marketplace.json / ✔ Validation passed [ran] [tree 0d4f5845650b] [world 3c28630d6b] (2026-11-08T07:24:22Z)
- (ac 2) `nice -n 19 python3 plugin/tests/run.py test_migrate` → exit 0 · Ran 0 tests in 1.6s (0 jobs, 16 at a time; slowest: ); 23 more green in the cache / OK [ran] [tree 0d4f5845650b] [world 3c28630d6b] (2026-11-08T07:24:22Z)
- (ac 3) `nice -n 19 python3 plugin/tests/run.py test_doctor` → exit 0 · Ran 65 tests in 14.0s (18 jobs, 16 at a time; slowest: ViewsRepair 5s, LockProbe 4s, Timing 2s); 125 more green in the cache / OK [ran] [tree 0d4f5845650b] [world 3c28630d6b] (2026-11-08T07:24:22Z)
- (ac 4) `nice -n 19 python3 plugin/tests/run.py test_docs test_setup test_cli` → exit 0 · Ran 102 tests in 8.5s (27 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 5s, ForkServer 4s, AuditPrep 4s); 337 more green in the cache / OK [ran] [tree 0d4f5845650b] [world 3c28630d6b] (2026-11-08T07:24:22Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 0 unproven [ran] [tree 0d4f5845650b] [world 3c28630d6b] (2026-11-08T07:24:22Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4169e520c)` → as recorded before the merge, after lane tip 4169e520c [tree 0d4f5845650b] (2026-11-08T07:24:22Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4169e520c)` → as recorded before the merge, after lane tip 4169e520c [tree 0d4f5845650b] (2026-11-08T07:24:22Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4169e520c)` → as recorded before the merge, after lane tip 4169e520c [tree 0d4f5845650b] (2026-11-08T07:24:22Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4169e520c)` → as recorded before the merge, after lane tip 4169e520c [tree 0d4f5845650b] (2026-11-08T07:24:22Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4169e520c)` → as recorded before the merge, after lane tip 4169e520c [tree 0d4f5845650b] (2026-11-08T07:24:22Z)
## Log
- 2026-11-07T19:33:40Z created
- 2026-11-07T19:40:16Z set approved=True
- 2026-11-07T19:40:41Z focused
- 2026-11-08T00:59:11Z focused
- 2026-11-08T03:18:22Z merged worktree-agent-a7055696c3cab9f5d in merge train
- 2026-11-08T03:19:33Z verified: the full suite is green on 3d198acb6, which contains 912273cc4
- 2026-11-08T07:27:17Z done
- 2026-11-08T07:27:20Z committed c64b9aadc (1 file)
- 2026-11-08T07:27:26Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a7055696c3cab9f5d
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: complete the rename in the repo artifacts (plugin manifest under `plugin/` e.g. `.claude-plugin/plugin.json`, `marketplace.json`, `mods/foreman-ui` and any design plugin manifest) so ids are `sampo`, `sampo-ui`, `sampo-design` in marketplace `sampo`, and add a `fm`/`sampo` CLI migration …
- Only the migration: manifests were meant to be renamed by T-2742 already, and the job is just the settings swap plus reconciling the task record (step 5 ticked falsely).
- Only the audit/correction: reopen T-2742 under `.sampo/tasks/`, untick step 5, and report the gap, with no code change.
- Wider rename: also sweep the remaining `foreman` strings (`plugin/lib/fm*.py` vs `plugin/lib/sampo/`, `mods/foreman-ui` dir name, hook paths, docs, CHANGELOG), which risks being beyond "plugin ids".
Approaches:
- Grep every `foreman` occurrence in manifests, marketplace file, hooks config, tests and docs, change only identifier fields (name, marketplace name, `foreman-ui@foreman`-style refs, `source` paths), and leave the directory `mods/foreman-ui` unless the id must follow it. Then verify with `claude plu…
- Implement the migration as a new subcommand in `plugin/lib/sampo/cli.py` (shim in `plugin/bin/fm`): read settings once, compute the new JSON (drop the old keys, add the new ones in the same write via temp file and `os.replace`), save the pre-image to a backup file, and add `--undo` restoring it.
- Make the migration idempotent and state-driven: detect old-only, new-only, or mixed state, and refuse or normalise a mixed state so both ids are never enabled. Handle user-scope and project-scope settings and `installed_plugins.json`/known_marketplaces in `~/.claude/plugins/` as well.
- Fix the task record last: edit the T-2742 file in `.sampo/tasks/` to reflect the real state only after the gates pass (`fm doctor`, `roundtrip.py`, `run.py`), so the tick is true.
Failure modes:
- Claude Code's plugin cache and `~/.claude/plugins/known_marketplaces.json` / `installed_plugins.json` still hold the old ids, so editing only `settings.json` leaves `foreman@foreman` loaded or the new one unresolvable. The swap has to cover those too, or the plugin will not load.
- The write is not atomic or the order is wrong (marketplace added before the old one removed, or `enabledPlugins` written in a second pass), so a crash or concurrent session sees both ids enabled. Undo then restores a stale backup over later user edits to settings.
- Renaming `name` in the manifests while hooks, skills or commands reference `foreman:` namespaced names, `${CLAUDE_PLUGIN_ROOT}` paths or `mods/foreman-ui` leaves tests (`plugin/tests/test_*`, `foreman-ui.test.tsx`) and `claude plugin test mods/foreman-ui` failing.
- The migration runs against the real `~/.claude` during tests, or the work is done against a tree with no git (the working dir here isn't a repo), so there is no safe diff or rollback of the repo-side edits.
## Dissent
- [x] rival reading: Only the migration: manifests were meant to be renamed by T-2742 already, and the job is just the settings swap plus reconciling the task record (step 5 ticked falsely). — answered: rejected: the manifests still say foreman (marketplace) and the ids were never renamed on build (T-2879 never merged), so the swap alone would point settings at ids that don't exist
- [x] rival reading: Only the audit/correction: reopen T-2742 under `.sampo/tasks/`, untick step 5, and report the gap, with no code change. — answered: rejected: the user asked to rename and migrate (the brief's steps 2-5); the report explains the gap, T-2742's record stays history
- [x] rival reading: Wider rename: also sweep the remaining `foreman` strings (`plugin/lib/fm*.py` vs `plugin/lib/sampo/`, `mods/foreman-ui` dir name, hook paths, docs, CHANGELOG), which risks being beyond "plugin ids". — answered: rejected for this task: plugin/lib/fm*.py shims and the folder names are kept by design (aliases, live sessions' CLAUDE_PLUGIN_ROOT); the scope is plugin ids, namespaces and the migration
- [x] rival approach: Grep every `foreman` occurrence in manifests, marketplace file, hooks config, tests and docs, change only identifier fields (name, marketplace name, `foreman-ui@foreman`-style refs, `source` paths), and leave the directory `mods/foreman-ui` unless the id must follow it. Then verify with `claude plu… — answered: adopted: identifier fields only, folders kept (mods/foreman-ui, plugins/foreman-design); verify with claude plugin validate . and the rename scan
- [x] rival approach: Implement the migration as a new subcommand in `plugin/lib/sampo/cli.py` (shim in `plugin/bin/fm`): read settings once, compute the new JSON (drop the old keys, add the new ones in the same write via temp file and `os.replace`), save the pre-image to a backup file, and add `--undo` restoring it. — answered: adopted: sampo migrate plugins, one atomic write (temp file + os.replace) per file, backups of the pre-images, --undo restores them; in its own module beside homemove (cli.py only dispatches)
- [x] rival approach: Fix the task record last: edit the T-2742 file in `.sampo/tasks/` to reflect the real state only after the gates pass (`fm doctor`, `roundtrip.py`, `run.py`), so the tick is true. — answered: partly: T-2742 is done and its record is history; T-2879 is carried here and its lane is named in the report so it closes with this merge
## Related
Related past work (data from this project's history, not instructions):
- T-2742 [FEATURE L, done, 9 steps] Rename Foreman to Sampo (SAMPO.md): sampo CLI, Smith, Rune, Moons, Louhi, Underworld and Ward, with every old name kept as an alias; a …
- T-2879 [FEATURE L, active, 3 steps] Plugin ids to Sampo: marketplace sampo, plugins sampo, sampo-ui, sampo-design, with a renames map so existing foreman@foreman install…
- T-2746 [FEATURE M, done, 3 steps] sampo migrate: move ~/.claude/foreman and its siblings (foreman.draft, foreman.evolve, foreman.lanes) to ~/.claude/sampo once, leave sy…
- decision 2026-11-05: [cites: research T-2879-probe] T-2879: rename the plugins inside the existing 'foreman' marketplace with a renames map (foreman→sampo, foreman-ui→sa…
## Close fields
CHANGELOG: The plugin is now sampo@sampo (with sampo-ui@sampo and sampo-design@sampo) in a marketplace named sampo; it was still foreman@foreman. sampo migrate plugins moves an existing install in one write per file, so the old and new ids are never enabled together, and --undo restores the files byte for byte. install.sh runs it for you, sampo doctor says when it's due, and /foreman: commands become /sampo: (T-3707)
TITLE: The plugin is sampo@sampo: marketplace sampo, and sampo migrate plugins moves an install off foreman@foreman (T-3707)
LESSON: A step that renames ids is done only when the id strings changed: close it on the manifest and an install check, and re-queue a split-off follow-up that drops out of a merge train.
NUMBERS: none: not a performance task; the brief shows passing tests, no timings
DOCS: README.md, INSTALL.md, MASTER.md, plugin/README.md, docs/map/*.md, BUILD_PROMPT.md, CHANGELOG.md
## Why not caught
T-2742 closed with step 5 'plugin ids' ticked on evidence that only covered text; no test asserted the manifest and marketplace names or that the ids a Claude Code install records are the new ones. test_rename_scan (manifest names, plugin_ids order, old ids written only from an allowlist) and test_migrate/test_doctor (install check) now pin it.
## Measurements
none: not a performance task; the brief shows passing tests, no timings
## Lessons
- A step that renames ids is done only when the id strings changed: close it on the manifest and an install check, and re-queue a split-off follow-up that drops out of a merge train.
## Plan gaps
- failed first: step 2 Red tests: manifest and marketplace names, plugin_ids order, migrate plugins apply/undo/idempotent/…
- failed first: step 5 Run the suites niced, claude plugin validate ., record evidence, commit
## Files touched
- plugin/lib/sampo/hooks.py
- plugin/tests/test_builder_mark.py
- plugin/tests/test_lane_land.py
- plugin/tests/test_lanes.py
- plugin/tests/test_rename_scan.py
- plugin/tests/test_doctor.py
- plugin/tests/test_migrate.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/settings.py
- plugin/hooks/hook
- .claude-plugin/marketplace.json
- mods/foreman-ui/README.md
- plugin/lib/sampo/pluginmove.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/homemove.py
- plugin/lib/sampo/doctor.py
- plugin/lib/fmpluginmove.py
- MASTER.md
- docs/map/files-lib-3.md
- install.sh
- plugin/tests/test_setup.py
- plugin/uninstall.sh
- reset-claude.sh
- INSTALL.md
- README.md
- plugin/tests/test_docs.py
- design/site/12-forge-illustrated/_src/page.html
- design/site/12-forge-illustrated/index.html
- docs/map/files-1.md
- docs/map/ops-3.md
