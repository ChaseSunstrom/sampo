---
id: T-5294
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugins/foreman-design, plugins/sampo-design, .claude-plugin/marketplace.json, plugin/lib/sampo/release.py, plugin/tests/test_release.py, plugin/tests/test_rename_scan.py, README.md, docs/map/files-lib-5.md]
depends_on: [T-5059, T-3957, T-5048, T-3881, T-5099, T-5266]
source: user
created: 2026-11-19T06:13:41Z
updated: 2026-11-26T01:51:20Z
parent: T-4334
big_key: c2a
big_sig: ebfa01cf
harness_plan: big
batched_in: T-6792
---
# The design plugin folder is plugins/sampo-design and the old folder a link to it
## Raw request
> Child c2a of T-4334 (Always current): The design plugin folder is plugins/sampo-design and the old folder a link to it
## Interpretation
T-4334's Design, the interfaces this child touches:
- note: in flight, relied on: T-4867 marketplace cache links (lane edits setup.py, hooks.py, doctor.py); T-3881 sampo update (lane edits INSTALL.md, MASTER.md, README.md)
- note: in flight, relied on (slices of T-3854): T-5048 rules file sampo.md (lane edits setup.py, night.py, agents.py, hooks.py, doctor.py, test_docs.py, MASTER.md, docs/map/files-1.md, plugin/skills/improve/SKILL.md); T-5059 mods/sampo-ui (lane edits release.py, test_release.py, test_rename_scan.py, test_settings.py, test_docs.py, install.sh, README.md, MASTER.md, docs/map/ops-3.md); T-5060 home and slug helper (the hooks, fmguard and the native fast path find the home sampo first); T-5061 migrate home rewrites pointers; T-3957 the demo recorder (lane edits test_rename_scan.py); T-3854 step 4 runs the move on this machine at a quiet moment
- note: dedupe checked 2026-11-19 over every task file and sampo lane list: no open task outside this plan restores a pin after a downgrade, refreshes models daily, renames plugins/foreman-design (T-3707 named it a non-goal), the output style, theme or opencode plugin, changes the install default home, or repoints the PATH and rules links through a moved home
- decision: a renamed path keeps its old name as a symlink only where an install or a link may point at it (mods/foreman-ui, plugins/foreman-design, plugin/rules/foreman.md); a file only Sampo reads moves outright; site/assets/foreman.svg stays as the old-URL copy
- interface: plugin/tests/test_home_text.py counts the old home path on README.md, INSTALL.md, plugin/README.md, MASTER.md, docs/map/ops-3.md (c3b) and BUILD_PROMPT.md, plugin/rules, plugin/skills, plugin/commands, plugin/templates, plugin/lib/ui-demo.json, plugin/evals (c3c); its baseline only goes down and ends at the one INSTALL.md line
## Assumptions (confidence)
## Acceptance criteria
- [ ] plugins/sampo-design is the real folder holding plugin.json and the skill links (which still resolve), plugins/foreman-design is a symlink to it, the marketplace source and the design manifest path release bumps name sampo-design, and a release bump writes the design version through the new path — verify with `python3 plugin/tests/run.py test_rename_scan test_release`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing cases: the marketplace sources assertion and a release bump of the design plugin at plugins/sampo-design  <- CURRENT
2. [ ] git mv the folder, link the old path back, then marketplace.json, release.DESIGN_PJ, the README tree line and the docs map line
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:41Z created
- 2026-11-19T06:20:05Z set depends_on=['T-5059', 'T-3957', 'T-5048', 'T-3881', 'T-5099', 'T-5266']
- 2026-11-26T01:51:20Z batched into T-6792
## Follow-ups captured
