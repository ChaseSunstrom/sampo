---
id: T-5299
type: FEATURE
tier: M
status: planned
priority: normal
scope: [INSTALL.md, README.md, plugin/README.md, MASTER.md, docs/map/ops-3.md, plugin/tests/test_home_text.py]
depends_on: [T-5294, T-5295, T-5296, T-5059, T-3881]
source: user
created: 2026-11-19T06:13:41Z
updated: 2026-11-26T01:51:20Z
parent: T-4334
big_key: c3b
big_sig: 27b9f397
harness_plan: big
batched_in: T-6792
---
# The user docs name ~/.claude/sampo and the old home once
## Raw request
> Child c3b of T-4334 (Always current): The user docs name ~/.claude/sampo and the old home once
## Interpretation
T-4334's Design, the interfaces this child touches:
- note: in flight, relied on: T-4867 marketplace cache links (lane edits setup.py, hooks.py, doctor.py); T-3881 sampo update (lane edits INSTALL.md, MASTER.md, README.md)
- note: in flight, relied on (slices of T-3854): T-5048 rules file sampo.md (lane edits setup.py, night.py, agents.py, hooks.py, doctor.py, test_docs.py, MASTER.md, docs/map/files-1.md, plugin/skills/improve/SKILL.md); T-5059 mods/sampo-ui (lane edits release.py, test_release.py, test_rename_scan.py, test_settings.py, test_docs.py, install.sh, README.md, MASTER.md, docs/map/ops-3.md); T-5060 home and slug helper (the hooks, fmguard and the native fast path find the home sampo first); T-5061 migrate home rewrites pointers; T-3957 the demo recorder (lane edits test_rename_scan.py); T-3854 step 4 runs the move on this machine at a quiet moment
- decision: code finds the home through core.foreman_home (T-5060); a fallback that cannot ask it (plugin/settings.json when CLAUDE_PLUGIN_ROOT is unset, bus.REMOTE_FM on another machine, reset-claude.sh) tries the sampo home first and the foreman home second, since a fresh install has no old path and an unmoved install has no new one; docs, prompts and templates name ~/.claude/sampo and INSTALL.md says the old home once
- interface: plugin/tests/test_home_text.py counts the old home path on README.md, INSTALL.md, plugin/README.md, MASTER.md, docs/map/ops-3.md (c3b) and BUILD_PROMPT.md, plugin/rules, plugin/skills, plugin/commands, plugin/templates, plugin/lib/ui-demo.json, plugin/evals (c3c); its baseline only goes down and ends at the one INSTALL.md line
## Assumptions (confidence)
## Acceptance criteria
- [ ] the old home path is on none of README.md, INSTALL.md, plugin/README.md, MASTER.md and docs/map/ops-3.md except the one INSTALL.md line that names it as the old home and says sampo migrate home moves it; the scan baseline only goes down — verify with `python3 plugin/tests/run.py test_home_text`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] the docs scan in test_home_text with its baseline at the count it finds, red against the target for these files  <- CURRENT
2. [ ] the docs sweep and the one INSTALL.md old-home line
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:41Z created
- 2026-11-19T06:20:09Z set depends_on=['T-5294', 'T-5295', 'T-5296', 'T-5059', 'T-3881']
- 2026-11-26T01:51:20Z batched into T-6792
## Follow-ups captured
