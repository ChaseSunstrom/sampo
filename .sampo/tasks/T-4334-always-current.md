---
id: T-4334
type: FEATURE
tier: XL
status: planned
priority: normal
scope: []
depends_on: [T-5293, T-5294, T-5295, T-5296, T-5297, T-5298, T-5299, T-5300]
source: user
created: 2026-11-11T16:55:59Z
updated: 2026-11-26T01:50:49Z
parent: T-4237
inferred_deps: [T-3854]
inferred_why: T-3854: named in its request
batched_in: T-6733
---
# Always current
## Raw request
> Milestone m3 of T-4237 (PROGRAMME 6 Ward and ops: safe without friction, private, always current): Always current. Outcome: new model versions are picked up and re-pinned after a downgrade, installs keep sampo on PATH, and the old name is gone from folders and files (T-3854, T-3881)
## Interpretation
new model versions are picked up and re-pinned after a downgrade, installs keep sampo on PATH, and the old name is gone from folders and files (T-3854, T-3881)
This milestone is part of T-4237's Design: its own full plan (Design, Breakdown, Integration) is written when it starts: sampo big plan T-4334.
## Assumptions (confidence)
## Acceptance criteria
- [ ] new model versions are picked up and re-pinned after a downgrade, installs keep sampo on PATH, and the old name is gone from folders and files (T-3854, T-3881)
- [ ] a downgraded session goes back to the pinned model (with no pin, the alias of the model it fell from), and models.newest is re-applied once a day without the user, each change a ledger event — verify with `python3 plugin/tests/run.py test_model_current`
- [ ] no tracked file or folder outside history names foreman except a symlink to its Sampo twin or a listed old-URL copy; the design plugin, output style, theme and opencode plugin carry the Sampo name — verify with `python3 plugin/tests/run.py test_old_names`
- [ ] a fresh install lands in ~/.claude/sampo and the docs, prompts and templates name that home — verify with `python3 plugin/tests/run.py test_home_text`
- [ ] after the home moves, session start points the PATH and rules links at the new home and the CLAUDE.md block names it — verify with `python3 plugin/tests/run.py test_setup_home`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the full plan: sampo big plan T-4334, then sampo big check T-4334  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-11T16:55:59Z created
- 2026-11-18T21:02:48Z slice: T-5048 rules file renamed to sampo.md with a link; slice: T-3881 sampo update (existing M). Built already: modelup repin (modelup.py after_stop), PATH links (setup.py:82), sampo migrate home (homemove.py). Left for later: mods/foreman-ui rename
- 2026-11-19T05:23:55Z big plan: skeleton written (Design, Breakdown, Integration)
- 2026-11-19T06:13:41Z big expand: c1=T-5293, c2a=T-5294, c2b=T-5295, c3a=T-5296, c4=T-5297, c2c=T-5298, c3b=T-5299, c3c=T-5300
- 2026-11-19T06:23:55Z expanded by the milestone planner workflow: c1=T-5293 c2a=T-5294 c2b=T-5295 c3a=T-5296 c4=T-5297 c2c=T-5298 c3b=T-5299 c3c=T-5300; cross-milestone file clashes ordered T-4336 first (owns the measure registry), then by milestone number
- 2026-11-26T01:50:49Z batched into T-6733
## Follow-ups captured
## Design
outcome: models stay newest and come back to the chosen one after a downgrade without the user; every install keeps fm and sampo on PATH through updates, plugin moves and the home move; no folder or file of Sampo itself (the repo outside history, the home, its links in ~/.local/bin and ~/.claude/rules) carries the Foreman name, a fresh install lands in ~/.claude/sampo, and what still says foreman is history or a symlink kept for old pointers
note: done, relied on: T-3742 models.newest (plugin/lib/sampo/modelup.py target_model line 75, apply_newest 94, after_stop 325; hooks.py 5329 to 5434; setup._model_step 131 and fix_model 143; doctor.check_model_alias 2112)
note: done, relied on: T-1333 and T-4841 PATH links (setup.ensure_fm_links plugin/lib/sampo/setup.py line 82, SessionStart hooks.py 874, doctor.check_fm_link and check_sampo_link doctor.py 1249 and 1275, install.sh 203)
note: on trunk already (their lanes hold nothing past it): T-3506 sampo link and the CLAUDE.md block refresh; T-3369 install.sh reads SAMPO_HOME first (install.sh line 27)
note: in flight, relied on: T-4867 marketplace cache links (lane edits setup.py, hooks.py, doctor.py); T-3881 sampo update (lane edits INSTALL.md, MASTER.md, README.md)
note: in flight, relied on (slices of T-3854): T-5048 rules file sampo.md (lane edits setup.py, night.py, agents.py, hooks.py, doctor.py, test_docs.py, MASTER.md, docs/map/files-1.md, plugin/skills/improve/SKILL.md); T-5059 mods/sampo-ui (lane edits release.py, test_release.py, test_rename_scan.py, test_settings.py, test_docs.py, install.sh, README.md, MASTER.md, docs/map/ops-3.md); T-5060 home and slug helper (the hooks, fmguard and the native fast path find the home sampo first); T-5061 migrate home rewrites pointers; T-3957 the demo recorder (lane edits test_rename_scan.py); T-3854 step 4 runs the move on this machine at a quiet moment
note: T-3854 leftover text sweep of plugin/evals is done here by c3c; T-3854 keeps only its step 4
note: captured, adopt rather than copy: T-3883 install.sh cleanup (runs the foreman migration from install); T-3741 the user request for models, answered by T-3742 plus c1
note: other milestones own: automatic updates and the session carry-on (T-3882 under T-4311); purposes and model cards in models.py and modelup.cmd_models (T-4316 h1, h2b: h2b edits only the cmd_models words, c1 edits _send, downgraded and a new daily); the direct-API default ids in models.CLOUD are left to them; T-4331 turns site/assets/foreman.svg into a link that c2c keeps
note: dedupe checked 2026-11-19 over every task file and sampo lane list: no open task outside this plan restores a pin after a downgrade, refreshes models daily, renames plugins/foreman-design (T-3707 named it a non-goal), the output style, theme or opencode plugin, changes the install default home, or repoints the PATH and rules links through a moved home
note: external order for expand: c1 after T-5048; c2a after T-5059, T-3957, T-5048, T-3881; c2b after T-5048, T-5059, T-3881; c2c after T-5059, T-5048, T-3957; c3a after T-5060, T-5061, T-5059, T-3881; c3b after T-5059, T-3881; c3c after T-5048; c4 after T-5048, T-4867, T-5060, T-5061
note: size: c2a, c2b, c3b and c3c own more than three paths because each is one mechanical name or path change across them (well under 150 changed lines each, a git mv counts as a path); the split is by surface so each lands and reverts alone
note: core: c3c edits plugin/rules/sampo.md, BUILD_PROMPT.md and plugin/evals, which the Ward holds as core; the rules file keeps its character cap
note: not grounded: how Claude Code ids a plugin theme (its file name or its name field); c2b reads the Claude Code plugin docs first and its CHANGELOG line says to pick the theme again if the id moved
note: not in this milestone, for capture: names Sampo writes into a project or the machine outside its home: .claude/rules/foreman-lessons (recall.py 1120, 1211), .cursor/rules/foreman.mdc (cost.py 1789), the foreman-night and foreman-tick systemd unit names (night.py 199, doctor.py 886, foresight.py 227, serve.py 25), the foreman-home export file name (home.py 396), the state fallbacks under XDG state and the temp folder (core.py 422, fastbuild.py 264), the friction review prompt home path (friction.py 399)
decision: the way back after a downgrade is modelup.target_model(the model before the fallback, the pin): a pin wins, else the alias of what the session ran; never a bare best over a pin
decision: models.newest is re-applied without the user once a day from the night tick (the hourly timer and the Stop sweep both run it, in a child process, never inside a hook) through setup.fix_model; the once-a-day stamp is one per machine under the home, so ten projects ticking change settings once; each settings or Codex change is a ledger event model_repin, each session restore model_back
decision: a renamed path keeps its old name as a symlink only where an install or a link may point at it (mods/foreman-ui, plugins/foreman-design, plugin/rules/foreman.md); a file only Sampo reads moves outright; site/assets/foreman.svg stays as the old-URL copy
decision: history keeps the old name as written: CHANGELOG.md, site/genesis records, everything under .sampo (tasks, archive, research), git refs (foreman/build, foreman/T-*) and the pinned project slug are not folders or files a user names
decision: a fresh install lands in ~/.claude/sampo; an existing ~/.claude/foreman install is updated where it is and moved by sampo migrate home (T-5061; run by sampo update T-3881 and by install T-3883)
decision: code finds the home through core.foreman_home (T-5060); a fallback that cannot ask it (plugin/settings.json when CLAUDE_PLUGIN_ROOT is unset, bus.REMOTE_FM on another machine, reset-claude.sh) tries the sampo home first and the foreman home second, since a fresh install has no old path and an unmoved install has no new one; docs, prompts and templates name ~/.claude/sampo and INSTALL.md says the old home once
decision: the user rules link is ~/.claude/rules/sampo.md: session start moves an own foreman.md link there (c4), replacing the keep-the-name step of T-5048; never both links, so Claude Code loads the rules once
interface: modelup.way_back(down, pin) gives the /model argument; modelup.daily(p) runs fix_model at most once a day per machine and returns what it changed
interface: plugin/tests/test_old_names.py holds KEPT, the inventory of every tracked path naming foreman outside history, each a symlink to its Sampo twin or a reason; a new one fails the test
interface: plugin/tests/test_home_text.py counts the old home path on README.md, INSTALL.md, plugin/README.md, MASTER.md, docs/map/ops-3.md (c3b) and BUILD_PROMPT.md, plugin/rules, plugin/skills, plugin/commands, plugin/templates, plugin/lib/ui-demo.json, plugin/evals (c3c); its baseline only goes down and ends at the one INSTALL.md line
## Breakdown
[c1] Models come back to the chosen one after a downgrade and stay newest unattended
type: FEATURE
tier: M
files: plugin/lib/sampo/modelup.py, plugin/lib/sampo/night.py, plugin/tests/test_model_current.py
covers: 2
criterion: with a pin set a downgraded session is sent /model with the pin (SDK set_model the pin), with none the alias of the model it fell from, and the band names that way back; the daily refresh puts a drifted settings.json model back to its alias or pin and Codex to its newest at most once a day per machine (one stamp under the home however many projects tick), logs model_repin in the ledger of the project whose tick ran it and model_back for a session switched back, and changes nothing with models.newest off :: python3 plugin/tests/run.py test_model_current
step: failing tests on a scratch HOME: the way back with and without a pin, the band text, the machine-wide daily stamp across two projects, newest off
step: modelup.way_back through target_model, used by _send and downgraded(); modelup.daily(p) calling setup.fix_model from the night tick, with the model_repin and model_back events

[c2a] The design plugin folder is plugins/sampo-design and the old folder a link to it
type: FEATURE
tier: M
files: plugins/foreman-design, plugins/sampo-design, .claude-plugin/marketplace.json, plugin/lib/sampo/release.py, plugin/tests/test_release.py, plugin/tests/test_rename_scan.py, README.md, docs/map/files-lib-5.md
covers: 3
criterion: plugins/sampo-design is the real folder holding plugin.json and the skill links (which still resolve), plugins/foreman-design is a symlink to it, the marketplace source and the design manifest path release bumps name sampo-design, and a release bump writes the design version through the new path :: python3 plugin/tests/run.py test_rename_scan test_release
step: failing cases: the marketplace sources assertion and a release bump of the design plugin at plugins/sampo-design
step: git mv the folder, link the old path back, then marketplace.json, release.DESIGN_PJ, the README tree line and the docs map line

[c2b] The output style, theme and opencode plugin carry the Sampo name
type: FEATURE
tier: M
files: plugin/output-styles, plugin/themes, plugin/integrations/opencode, plugin/lib/sampo/agents.py, plugin/tests/test_agents.py, plugin/tests/test_docs.py, MASTER.md, docs/map/files-1.md
covers: 3
criterion: plugin/output-styles/sampo.md, plugin/themes/sampo.json (shown name Sampo) and plugin/integrations/opencode/sampo.ts are the files and no foreman-named copy is left; in a scratch HOME sampo agents install opencode writes plugins/sampo.ts and removes a plugins/foreman.ts only when its text is the Sampo plugin (a foreign one stays), the agent listing counts either name as installed, and uninstall removes both :: python3 plugin/tests/run.py test_agents test_docs
step: failing cases in test_agents (a scratch HOME holding an own old foreman.ts, and a foreign one) and test_docs (the theme and the style read by their new names)
step: git mv the three files; agents._files and _opencode_plugin read sampo.ts and move an own old foreman.ts; the MASTER and docs map lines

[c2c] Every tracked path naming foreman is a link to its Sampo twin or a listed reason, proved by an inventory
type: FEATURE
tier: M
files: plugin/tests/test_old_names.py, mods/sampo-ui/tests, plugin/tests/test_settings.py, plugin/tests/test_rename_scan.py
after: c2a, c2b
covers: 3
criterion: git ls-files outside history (.sampo and CHANGELOG.md) names foreman only for KEPT entries, each a symlink whose target carries the Sampo name (mods/foreman-ui, plugins/foreman-design, plugin/rules/foreman.md) or site/assets/foreman.svg as the old-URL copy; the mod test file foreman-ui.test.tsx is sampo-ui.test.tsx; a planted foreman-named file, or a KEPT entry that stopped being a link, fails the test :: python3 plugin/tests/run.py test_old_names
step: the inventory test, red on the mod test file name
step: git mv the mod test file and update its readers in test_settings and test_rename_scan; KEPT as the tree then reads

[c3a] A fresh install lands in ~/.claude/sampo and every fallback finds either home
type: FEATURE
tier: M
files: install.sh, plugin/settings.json, plugin/lib/sampo/bus.py, reset-claude.sh, plugin/tests/test_home_text.py
covers: 4
criterion: install.sh in a scratch HOME with no SAMPO_HOME, no FOREMAN_HOME and no old home chooses ~/.claude/sampo; with an old ~/.claude/foreman checkout it updates that one in place and names sampo migrate home; with a moved home (the old path a link) it updates ~/.claude/sampo; the subagent status line command with CLAUDE_PLUGIN_ROOT unset and the bus remote fm command each reach their target in a scratch HOME holding only the sampo home and in one holding only the foreman home :: python3 plugin/tests/run.py test_home_text
step: failing tests in a scratch HOME with a stub git and claude: the three install cases and the two fallbacks
step: the install.sh default home; the settings.json and bus.REMOTE_FM fallbacks sampo first then foreman; the reset-claude.sh next line

[c3b] The user docs name ~/.claude/sampo and the old home once
type: FEATURE
tier: M
files: INSTALL.md, README.md, plugin/README.md, MASTER.md, docs/map/ops-3.md, plugin/tests/test_home_text.py
after: c2a, c2b, c3a
covers: 4
criterion: the old home path is on none of README.md, INSTALL.md, plugin/README.md, MASTER.md and docs/map/ops-3.md except the one INSTALL.md line that names it as the old home and says sampo migrate home moves it; the scan baseline only goes down :: python3 plugin/tests/run.py test_home_text
step: the docs scan in test_home_text with its baseline at the count it finds, red against the target for these files
step: the docs sweep and the one INSTALL.md old-home line

[c3c] Prompts, rules, skills, evals and templates name ~/.claude/sampo
type: FEATURE
tier: M
files: BUILD_PROMPT.md, plugin/rules/sampo.md, plugin/skills/improve/SKILL.md, plugin/commands/build.md, plugin/templates/tui, plugin/lib/ui-demo.json, plugin/evals, plugin/tests/test_home_text.py
after: c3b
covers: 4
criterion: the old home path is on none of BUILD_PROMPT.md, plugin/rules, plugin/skills, plugin/commands, plugin/templates, plugin/lib/ui-demo.json and plugin/evals, the rules file stays under its character cap, and the test_home_text baseline reaches the one INSTALL.md line :: python3 plugin/tests/run.py test_home_text
step: widen the scan to these surfaces, red
step: the sweep (core files: one Ward ask covers the rules, BUILD_PROMPT and the evals)

[c4] Session start points the PATH and rules links at the home they resolve to, the rules link takes the Sampo name, and the CLAUDE.md block names both
type: FEATURE
tier: M
files: plugin/lib/sampo/setup.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/hooks.py, plugin/tests/test_setup_home.py
covers: 5
criterion: in a scratch HOME where ~/.claude/foreman is a link to ~/.claude/sampo, the session start link step repoints ~/.local/bin/fm, ~/.local/bin/sampo and the rules link to the sampo path and leaves a foreign or another checkout link alone; the rules link is ~/.claude/rules/sampo.md, an own foreman.md link is moved there (never both, never a foreign file), doctor and the session start notice accept either name, uninstall removes both; the CLAUDE.md block names the home core.foreman_home returns and the sampo.md rules link :: python3 plugin/tests/run.py test_setup_home
step: failing tests on a scratch HOME
step: _link_one repoints an own link whose target runs through the old home link; ensure_fm_links also keeps the rules link; the block lines from the home helper; doctor.check_rules_symlink and the hooks.py session start check take either name
## Integration
criterion: models, installs and names hold together: the new modules, the ones the children extend and the relied-on ones pass in one run once every child and slice is in :: python3 plugin/tests/run.py test_model_current test_old_names test_home_text test_setup_home test_agents test_docs test_release test_rename_scan test_models test_setup test_doctor test_install test_migrate test_update test_rules_name test_mod_rename test_home_slug test_migrate_pointers
covers: 1
## Children
c1 → T-5293  Models come back to the chosen one after a downgrade and st…  (block c6a000a0)
c2a → T-5294  The design plugin folder is plugins/sampo-design and the ol…  (block ebfa01cf)
c2b → T-5295  The output style, theme and opencode plugin carry the Sampo…  (block 035f1039)
c3a → T-5296  A fresh install lands in ~/.claude/sampo and every fallback…  (block ac748ad3)
c4 → T-5297  Session start points the PATH and rules links at the home t…  (block ced406c3)
c2c → T-5298  Every tracked path naming foreman is a link to its Sampo tw…  (block ff3801ae)
c3b → T-5299  The user docs name ~/.claude/sampo and the old home once  (block 27b9f397)
c3c → T-5300  Prompts, rules, skills, evals and templates name ~/.claude/…  (block ccc4223c)
