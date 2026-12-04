---
id: T-5298
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/tests/test_old_names.py, mods/sampo-ui/tests, plugin/tests/test_settings.py, plugin/tests/test_rename_scan.py]
depends_on: [T-5294, T-5295, T-5059, T-5048, T-3957, T-4331, T-5272, T-5274]
source: user
created: 2026-11-19T06:13:41Z
updated: 2026-11-26T01:51:20Z
parent: T-4334
big_key: c2c
big_sig: ff3801ae
harness_plan: big
batched_in: T-6792
---
# Every tracked path naming foreman is a link to its Sampo twin or a listed reason, proved by an inventory
## Raw request
> Child c2c of T-4334 (Always current): Every tracked path naming foreman is a link to its Sampo twin or a listed reason, proved by an inventory
## Interpretation
T-4334's Design, the interfaces this child touches:
- note: in flight, relied on (slices of T-3854): T-5048 rules file sampo.md (lane edits setup.py, night.py, agents.py, hooks.py, doctor.py, test_docs.py, MASTER.md, docs/map/files-1.md, plugin/skills/improve/SKILL.md); T-5059 mods/sampo-ui (lane edits release.py, test_release.py, test_rename_scan.py, test_settings.py, test_docs.py, install.sh, README.md, MASTER.md, docs/map/ops-3.md); T-5060 home and slug helper (the hooks, fmguard and the native fast path find the home sampo first); T-5061 migrate home rewrites pointers; T-3957 the demo recorder (lane edits test_rename_scan.py); T-3854 step 4 runs the move on this machine at a quiet moment
- interface: plugin/tests/test_old_names.py holds KEPT, the inventory of every tracked path naming foreman outside history, each a symlink to its Sampo twin or a reason; a new one fails the test
- interface: plugin/tests/test_home_text.py counts the old home path on README.md, INSTALL.md, plugin/README.md, MASTER.md, docs/map/ops-3.md (c3b) and BUILD_PROMPT.md, plugin/rules, plugin/skills, plugin/commands, plugin/templates, plugin/lib/ui-demo.json, plugin/evals (c3c); its baseline only goes down and ends at the one INSTALL.md line
## Assumptions (confidence)
## Acceptance criteria
- [ ] git ls-files outside history (.sampo and CHANGELOG.md) names foreman only for KEPT entries, each a symlink whose target carries the Sampo name (mods/foreman-ui, plugins/foreman-design, plugin/rules/foreman.md) or site/assets/foreman.svg as the old-URL copy; the mod test file foreman-ui.test.tsx is sampo-ui.test.tsx; a planted foreman-named file, or a KEPT entry that stopped being a link, fails the test — verify with `python3 plugin/tests/run.py test_old_names`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] the inventory test, red on the mod test file name  <- CURRENT
2. [ ] git mv the mod test file and update its readers in test_settings and test_rename_scan; KEPT as the tree then reads
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:41Z created
- 2026-11-19T06:20:08Z set depends_on=['T-5294', 'T-5295', 'T-5059', 'T-5048', 'T-3957', 'T-4331', 'T-5272', 'T-5274']
- 2026-11-26T01:51:20Z batched into T-6792
## Follow-ups captured
