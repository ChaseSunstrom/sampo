---
id: T-5297
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/setup.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/hooks.py, plugin/tests/test_setup_home.py]
depends_on: [T-5048, T-4867, T-5060, T-5061, T-5232, T-5248, T-5291]
source: user
created: 2026-11-19T06:13:41Z
updated: 2026-12-02T18:50:28Z
parent: T-4334
big_key: c4
big_sig: ced406c3
harness_plan: big
batched_in: T-6794
---
# Session start points the PATH and rules links at the home they resolve to, the rules link takes the Sampo name, and the CLAUDE.md block names both
## Raw request
> Child c4 of T-4334 (Always current): Session start points the PATH and rules links at the home they resolve to, the rules link takes the Sampo name, and the CLAUDE.md block names both
## Interpretation
T-4334's Design, the interfaces this child touches:
- note: done, relied on: T-3742 models.newest (plugin/lib/sampo/modelup.py target_model line 75, apply_newest 94, after_stop 325; hooks.py 5329 to 5434; setup._model_step 131 and fix_model 143; doctor.check_model_alias 2112)
- note: done, relied on: T-1333 and T-4841 PATH links (setup.ensure_fm_links plugin/lib/sampo/setup.py line 82, SessionStart hooks.py 874, doctor.check_fm_link and check_sampo_link doctor.py 1249 and 1275, install.sh 203)
- note: in flight, relied on: T-4867 marketplace cache links (lane edits setup.py, hooks.py, doctor.py); T-3881 sampo update (lane edits INSTALL.md, MASTER.md, README.md)
- note: in flight, relied on (slices of T-3854): T-5048 rules file sampo.md (lane edits setup.py, night.py, agents.py, hooks.py, doctor.py, test_docs.py, MASTER.md, docs/map/files-1.md, plugin/skills/improve/SKILL.md); T-5059 mods/sampo-ui (lane edits release.py, test_release.py, test_rename_scan.py, test_settings.py, test_docs.py, install.sh, README.md, MASTER.md, docs/map/ops-3.md); T-5060 home and slug helper (the hooks, fmguard and the native fast path find the home sampo first); T-5061 migrate home rewrites pointers; T-3957 the demo recorder (lane edits test_rename_scan.py); T-3854 step 4 runs the move on this machine at a quiet moment
- note: not in this milestone, for capture: names Sampo writes into a project or the machine outside its home: .claude/rules/foreman-lessons (recall.py 1120, 1211), .cursor/rules/foreman.mdc (cost.py 1789), the foreman-night and foreman-tick systemd unit names (night.py 199, doctor.py 886, foresight.py 227, serve.py 25), the foreman-home export file name (home.py 396), the state fallbacks under XDG state and the temp folder (core.py 422, fastbuild.py 264), the friction review prompt home path (friction.py 399)
## Assumptions (confidence)
## Acceptance criteria
- [ ] in a scratch HOME where ~/.claude/foreman is a link to ~/.claude/sampo, the session start link step repoints ~/.local/bin/fm, ~/.local/bin/sampo and the rules link to the sampo path and leaves a foreign or another checkout link alone; the rules link is ~/.claude/rules/sampo.md, an own foreman.md link is moved there (never both, never a foreign file), doctor and the session start notice accept either name, uninstall removes both; the CLAUDE.md block names the home core.foreman_home returns and the sampo.md rules link — verify with `python3 plugin/tests/run.py test_setup_home`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests on a scratch HOME  <- CURRENT
2. [ ] _link_one repoints an own link whose target runs through the old home link; ensure_fm_links also keeps the rules link; the block lines from the home helper; doctor.check_rules_symlink and the hooks.py session start check take either name
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:41Z created
- 2026-11-19T06:20:08Z set depends_on=['T-5048', 'T-4867', 'T-5060', 'T-5061', 'T-5232', 'T-5248', 'T-5291']
- 2026-11-26T01:51:21Z batched into T-6794
## Follow-ups captured
- [ ] FEATURE: Compact hook follow-ups from T-6149 review: a payload with no session_id shares the 'session' save folder; fetch ids match across sessions; short outputs are saved on disk for the delta (7-day expiry); a Bash command can forge its own delt… (f-387b2e08 discovered) — whole text: audits/T-5297.finding-387b2e08.md
- [ ] FEATURE: the hooks.py hot-path NUMBERS line should be measured before merge (f-1ee17414 discovered)
