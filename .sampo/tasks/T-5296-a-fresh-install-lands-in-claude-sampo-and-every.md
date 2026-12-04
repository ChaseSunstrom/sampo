---
id: T-5296
type: FEATURE
tier: M
status: planned
priority: normal
scope: [install.sh, plugin/settings.json, plugin/lib/sampo/bus.py, reset-claude.sh, plugin/tests/test_home_text.py]
depends_on: [T-5060, T-5061, T-5059, T-3881, T-5212]
source: user
created: 2026-11-19T06:13:41Z
updated: 2026-12-02T18:05:45Z
parent: T-4334
big_key: c3a
big_sig: ac748ad3
harness_plan: big
batched_in: T-6794
---
# A fresh install lands in ~/.claude/sampo and every fallback finds either home
## Raw request
> Child c3a of T-4334 (Always current): A fresh install lands in ~/.claude/sampo and every fallback finds either home
## Interpretation
T-4334's Design, the interfaces this child touches:
- note: done, relied on: T-1333 and T-4841 PATH links (setup.ensure_fm_links plugin/lib/sampo/setup.py line 82, SessionStart hooks.py 874, doctor.check_fm_link and check_sampo_link doctor.py 1249 and 1275, install.sh 203)
- note: on trunk already (their lanes hold nothing past it): T-3506 sampo link and the CLAUDE.md block refresh; T-3369 install.sh reads SAMPO_HOME first (install.sh line 27)
- note: in flight, relied on (slices of T-3854): T-5048 rules file sampo.md (lane edits setup.py, night.py, agents.py, hooks.py, doctor.py, test_docs.py, MASTER.md, docs/map/files-1.md, plugin/skills/improve/SKILL.md); T-5059 mods/sampo-ui (lane edits release.py, test_release.py, test_rename_scan.py, test_settings.py, test_docs.py, install.sh, README.md, MASTER.md, docs/map/ops-3.md); T-5060 home and slug helper (the hooks, fmguard and the native fast path find the home sampo first); T-5061 migrate home rewrites pointers; T-3957 the demo recorder (lane edits test_rename_scan.py); T-3854 step 4 runs the move on this machine at a quiet moment
- note: captured, adopt rather than copy: T-3883 install.sh cleanup (runs the foreman migration from install); T-3741 the user request for models, answered by T-3742 plus c1
- decision: code finds the home through core.foreman_home (T-5060); a fallback that cannot ask it (plugin/settings.json when CLAUDE_PLUGIN_ROOT is unset, bus.REMOTE_FM on another machine, reset-claude.sh) tries the sampo home first and the foreman home second, since a fresh install has no old path and an unmoved install has no new one; docs, prompts and templates name ~/.claude/sampo and INSTALL.md says the old home once
- interface: plugin/tests/test_home_text.py counts the old home path on README.md, INSTALL.md, plugin/README.md, MASTER.md, docs/map/ops-3.md (c3b) and BUILD_PROMPT.md, plugin/rules, plugin/skills, plugin/commands, plugin/templates, plugin/lib/ui-demo.json, plugin/evals (c3c); its baseline only goes down and ends at the one INSTALL.md line
## Assumptions (confidence)
## Acceptance criteria
- [ ] install.sh in a scratch HOME with no SAMPO_HOME, no FOREMAN_HOME and no old home chooses ~/.claude/sampo; with an old ~/.claude/foreman checkout it updates that one in place and names sampo migrate home; with a moved home (the old path a link) it updates ~/.claude/sampo; the subagent status line command with CLAUDE_PLUGIN_ROOT unset and the bus remote fm command each reach their target in a scratch HOME holding only the sampo home and in one holding only the foreman home — verify with `python3 plugin/tests/run.py test_home_text`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests in a scratch HOME with a stub git and claude: the three install cases and the two fallbacks  <- CURRENT
2. [ ] the install.sh default home; the settings.json and bus.REMOTE_FM fallbacks sampo first then foreman; the reset-claude.sh next line
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:41Z created
- 2026-11-19T06:20:08Z set depends_on=['T-5060', 'T-5061', 'T-5059', 'T-3881', 'T-5212']
- 2026-11-26T01:51:21Z batched into T-6794
## Follow-ups captured
- [ ] FEATURE: T-5543: the old home ~/.claude/foreman still named in bus.py REMOTE_FM and setup.py's CLAUDE.md block; re-point to ~/.claude/sampo once the home move lands on each machine (f-251c81e9 discovered)
