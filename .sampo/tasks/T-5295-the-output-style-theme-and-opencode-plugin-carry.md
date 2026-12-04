---
id: T-5295
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/output-styles, plugin/themes, plugin/integrations/opencode, plugin/lib/sampo/agents.py, plugin/tests/test_agents.py, plugin/tests/test_docs.py, MASTER.md, docs/map/files-1.md]
depends_on: [T-5048, T-5059, T-3881, T-5233, T-5276]
source: user
created: 2026-11-19T06:13:41Z
updated: 2026-11-26T01:51:20Z
parent: T-4334
big_key: c2b
big_sig: 035f1039
harness_plan: big
batched_in: T-6792
---
# The output style, theme and opencode plugin carry the Sampo name
## Raw request
> Child c2b of T-4334 (Always current): The output style, theme and opencode plugin carry the Sampo name
## Interpretation
T-4334's Design, the interfaces this child touches:
- note: in flight, relied on: T-4867 marketplace cache links (lane edits setup.py, hooks.py, doctor.py); T-3881 sampo update (lane edits INSTALL.md, MASTER.md, README.md)
- note: in flight, relied on (slices of T-3854): T-5048 rules file sampo.md (lane edits setup.py, night.py, agents.py, hooks.py, doctor.py, test_docs.py, MASTER.md, docs/map/files-1.md, plugin/skills/improve/SKILL.md); T-5059 mods/sampo-ui (lane edits release.py, test_release.py, test_rename_scan.py, test_settings.py, test_docs.py, install.sh, README.md, MASTER.md, docs/map/ops-3.md); T-5060 home and slug helper (the hooks, fmguard and the native fast path find the home sampo first); T-5061 migrate home rewrites pointers; T-3957 the demo recorder (lane edits test_rename_scan.py); T-3854 step 4 runs the move on this machine at a quiet moment
- note: dedupe checked 2026-11-19 over every task file and sampo lane list: no open task outside this plan restores a pin after a downgrade, refreshes models daily, renames plugins/foreman-design (T-3707 named it a non-goal), the output style, theme or opencode plugin, changes the install default home, or repoints the PATH and rules links through a moved home
- interface: plugin/tests/test_home_text.py counts the old home path on README.md, INSTALL.md, plugin/README.md, MASTER.md, docs/map/ops-3.md (c3b) and BUILD_PROMPT.md, plugin/rules, plugin/skills, plugin/commands, plugin/templates, plugin/lib/ui-demo.json, plugin/evals (c3c); its baseline only goes down and ends at the one INSTALL.md line
## Assumptions (confidence)
## Acceptance criteria
- [ ] plugin/output-styles/sampo.md, plugin/themes/sampo.json (shown name Sampo) and plugin/integrations/opencode/sampo.ts are the files and no foreman-named copy is left; in a scratch HOME sampo agents install opencode writes plugins/sampo.ts and removes a plugins/foreman.ts only when its text is the Sampo plugin (a foreign one stays), the agent listing counts either name as installed, and uninstall removes both — verify with `python3 plugin/tests/run.py test_agents test_docs`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing cases in test_agents (a scratch HOME holding an own old foreman.ts, and a foreign one) and test_docs (the theme and the style read by their new names)  <- CURRENT
2. [ ] git mv the three files; agents._files and _opencode_plugin read sampo.ts and move an own old foreman.ts; the MASTER and docs map lines
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:41Z created
- 2026-11-19T06:20:08Z set depends_on=['T-5048', 'T-5059', 'T-3881', 'T-5233', 'T-5276']
- 2026-11-26T01:51:20Z batched into T-6792
## Follow-ups captured
