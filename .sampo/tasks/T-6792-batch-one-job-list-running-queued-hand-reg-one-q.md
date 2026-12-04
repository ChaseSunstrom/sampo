---
id: T-6792
type: FEATURE
tier: M
status: planned
priority: normal
scope: [.claude-plugin/marketplace.json, BUILD_PROMPT.md, INSTALL.md, MASTER.md, README.md, docs/map/files-1.md, docs/map/files-lib-2.md, docs/map/files-lib-4.md, docs/map/files-lib-5.md, docs/map/ops-3.md, mods/sampo-ui/tests, plugin/README.md, plugin/commands/build.md, plugin/evals, plugin/integrations/opencode, plugin/lib/fmjobsview.py, plugin/lib/fmvisuals.py, plugin/lib/sampo/agents.py, plugin/lib/sampo/jobsview.py, plugin/lib/sampo/release.py, plugin/lib/sampo/visuals.py, plugin/lib/sampo/watch.py, plugin/lib/ui-demo.json, plugin/output-styles, plugin/rules/sampo.md, plugin/skills/improve/SKILL.md, plugin/templates/tui, plugin/tests/test_agents.py, plugin/tests/test_docs.py, plugin/tests/test_home_text.py, plugin/tests/test_jobsview.py, plugin/tests/test_old_names.py, plugin/tests/test_release.py, plugin/tests/test_rename_scan.py, plugin/tests/test_settings.py, plugin/tests/test_visuals_check.py, plugin/themes, plugins/foreman-design, plugins/sampo-design]
depends_on: [T-3881, T-3957, T-4327, T-4331, T-5031, T-5034, T-5048, T-5059, T-5099, T-5233, T-5266, T-5267, T-5272, T-5274, T-5296]
source: user
created: 2026-11-26T01:51:20Z
updated: 2026-11-26T01:51:20Z
asked: derived
batch: [T-5271, T-5276, T-5294, T-5295, T-5298, T-5299, T-5300, T-5661]
---
# Batch: One job list: running, queued, hand-reg…; One quality bar: visuals.check; The design plugin folder is plugins/sa…
## Raw request
> T-5271: Child jobsview of T-4329 (The mod and the terminal): One job list: running, queued, hand-registered and ended
> T-5276: Child gate of T-4330 (Skills for any project): One quality bar: visuals.check
> T-5294: Child c2a of T-4334 (Always current): The design plugin folder is plugins/sampo-design and the old folder a link to it
> T-5295: Child c2b of T-4334 (Always current): The output style, theme and opencode plugin carry the Sampo name
> T-5298: Child c2c of T-4334 (Always current): Every tracked path naming foreman is a link to its Sampo twin or a listed reason, proved by an inventory
> T-5299: Child c3b of T-4334 (Always current): The user docs name ~/.claude/sampo and the old home once
> T-5300: Child c3c of T-4334 (Always current): Prompts, rules, skills, evals and templates name ~/.claude/sampo
> T-5661: FEATURE: `sampo ship --bg` starts the ship detached with its log in state and `sampo ship --status` prints one line: phase, elapsed against typical, result @plugin/lib/sampo/release.py
> CONTEXT: (C44, saving 3) sampo ship (release.py:1429) runs in the foreground for its whole gate run, so it is backgrounded by hand: 18 ship*.out files in ~/.cache/claude-ops and a solved-before row that polls `pgrep -f "[s]ampo ship"` and tails ship-1115l.out; sampo lane land --bg does it already (lanes.py:3359). Release and CI exist as verbs (release.py:215, ci.py:1, workflowlint.py:1) and a card cannot ship (callcards.py:9-14: no socket). Tier hint: M.
> DONE-WHEN: --bg returns at once with the log path and registers a job, and --status reads it :: python3 plugin/tests/run.py test_ship -k bg_status
> DONE-WHEN: the help lists both flags :: sampo ship --help | grep -q -- --bg
## Interpretation
Reading 1: do T-5271, T-5276, T-5294, T-5295, T-5298, T-5299, T-5300, T-5661 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6792. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-5271: jobsview.rows lists each job once: a running sampo verb with done of total or elapsed against typical and its last line, a hand-registered job (jobsreg source manual) with its why, a journal entry whose pid live.jobs already lists not again, a lane check waiting on a check slot and a lane queued for the land (the land-first ids, read without calling train.first_ids, the file unchanged) as queued with their place, and an ended job with its result; 60 jobs keep the newest 24 and count the rest, no home path shows, and sampo ui --json carries them as view.jobs — verify with `python3 plugin/tests/run.py test_jobsview`
- [ ] T-5276: visuals.check(root) runs the one GATES tuple (readme check files, alt text, pairs, budgets and walls; works figure gates; panelkit.check_svg; private text and foreign names; panels qa on each spec in docs/assets/panels) over docs/assets and the README of any project; a seeded fault per gate fails naming file and gate, a figure naming Sampo or a task id in a fixture fails foreign names, a clean set passes, and the gate names are the same for this repo and a fixture — verify with `python3 plugin/tests/run.py test_visuals_check`
- [ ] T-5294: plugins/sampo-design is the real folder holding plugin.json and the skill links (which still resolve), plugins/foreman-design is a symlink to it, the marketplace source and the design manifest path release bumps name sampo-design, and a release bump writes the design version through the new path — verify with `python3 plugin/tests/run.py test_rename_scan test_release`
- [ ] T-5295: plugin/output-styles/sampo.md, plugin/themes/sampo.json (shown name Sampo) and plugin/integrations/opencode/sampo.ts are the files and no foreman-named copy is left; in a scratch HOME sampo agents install opencode writes plugins/sampo.ts and removes a plugins/foreman.ts only when its text is the Sampo plugin (a foreign one stays), the agent listing counts either name as installed, and uninstall removes both — verify with `python3 plugin/tests/run.py test_agents test_docs`
- [ ] T-5298: git ls-files outside history (.sampo and CHANGELOG.md) names foreman only for KEPT entries, each a symlink whose target carries the Sampo name (mods/foreman-ui, plugins/foreman-design, plugin/rules/foreman.md) or site/assets/foreman.svg as the old-URL copy; the mod test file foreman-ui.test.tsx is sampo-ui.test.tsx; a planted foreman-named file, or a KEPT entry that stopped being a link, fails the test — verify with `python3 plugin/tests/run.py test_old_names`
- [ ] T-5299: the old home path is on none of README.md, INSTALL.md, plugin/README.md, MASTER.md and docs/map/ops-3.md except the one INSTALL.md line that names it as the old home and says sampo migrate home moves it; the scan baseline only goes down — verify with `python3 plugin/tests/run.py test_home_text`
- [ ] T-5300: the old home path is on none of BUILD_PROMPT.md, plugin/rules, plugin/skills, plugin/commands, plugin/templates, plugin/lib/ui-demo.json and plugin/evals, the rules file stays under its character cap, and the test_home_text baseline reaches the one INSTALL.md line — verify with `python3 plugin/tests/run.py test_home_text`
- [ ] T-5661: --bg returns at once with the log path and registers a job, and --status reads it — verify with `python3 plugin/tests/run.py test_ship -k bg_status`
- [ ] T-5661: the help lists both flags — verify with `sampo ship --help | grep -q -- --bg`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-5271: failing tests over seeded live.jobs rows, a jobsreg journal (a manual entry, and a journal entry sharing a live pid), lane metas with check_queued and a land-first ids file; then rows() in jobsview.py  <- CURRENT
2. [ ] T-5271: view.jobs in watch.py at no more cost on the poll than the jobprog shared typical; the shim, its MASTER bullet and its map line
3. [ ] T-5276: failing tests with one seeded fault per gate in a temp project, then check() in visuals.py calling the existing checks plus the foreign-names scan, its shim, MASTER bullet and map line
4. [ ] T-5294: failing cases: the marketplace sources assertion and a release bump of the design plugin at plugins/sampo-design
5. [ ] T-5294: git mv the folder, link the old path back, then marketplace.json, release.DESIGN_PJ, the README tree line and the docs map line
6. [ ] T-5295: failing cases in test_agents (a scratch HOME holding an own old foreman.ts, and a foreign one) and test_docs (the theme and the style read by their new names)
7. [ ] T-5295: git mv the three files; agents._files and _opencode_plugin read sampo.ts and move an own old foreman.ts; the MASTER and docs map lines
8. [ ] T-5298: the inventory test, red on the mod test file name
9. [ ] T-5298: git mv the mod test file and update its readers in test_settings and test_rename_scan; KEPT as the tree then reads
10. [ ] T-5299: the docs scan in test_home_text with its baseline at the count it finds, red against the target for these files
11. [ ] T-5299: the docs sweep and the one INSTALL.md old-home line
12. [ ] T-5300: widen the scan to these surfaces, red
13. [ ] T-5300: the sweep (core files: one Ward ask covers the rules, BUILD_PROMPT and the evals)
14. [ ] T-5661: `sampo ship --bg` starts the ship detached with its log in state and `sampo ship…
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:51:20Z created
## Follow-ups captured
