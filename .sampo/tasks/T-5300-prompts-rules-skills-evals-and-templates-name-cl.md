---
id: T-5300
type: FEATURE
tier: M
status: planned
priority: normal
scope: [BUILD_PROMPT.md, plugin/rules/sampo.md, plugin/skills/improve/SKILL.md, plugin/commands/build.md, plugin/templates/tui, plugin/lib/ui-demo.json, plugin/evals, plugin/tests/test_home_text.py]
depends_on: [T-5299, T-5048]
source: user
created: 2026-11-19T06:13:41Z
updated: 2026-11-30T10:55:46Z
parent: T-4334
big_key: c3c
big_sig: ccc4223c
harness_plan: big
batched_in: T-6792
---
# Prompts, rules, skills, evals and templates name ~/.claude/sampo
## Raw request
> Child c3c of T-4334 (Always current): Prompts, rules, skills, evals and templates name ~/.claude/sampo
## Interpretation
T-4334's Design, the interfaces this child touches:
- note: in flight, relied on (slices of T-3854): T-5048 rules file sampo.md (lane edits setup.py, night.py, agents.py, hooks.py, doctor.py, test_docs.py, MASTER.md, docs/map/files-1.md, plugin/skills/improve/SKILL.md); T-5059 mods/sampo-ui (lane edits release.py, test_release.py, test_rename_scan.py, test_settings.py, test_docs.py, install.sh, README.md, MASTER.md, docs/map/ops-3.md); T-5060 home and slug helper (the hooks, fmguard and the native fast path find the home sampo first); T-5061 migrate home rewrites pointers; T-3957 the demo recorder (lane edits test_rename_scan.py); T-3854 step 4 runs the move on this machine at a quiet moment
- note: T-3854 leftover text sweep of plugin/evals is done here by c3c; T-3854 keeps only its step 4
- note: core: c3c edits plugin/rules/sampo.md, BUILD_PROMPT.md and plugin/evals, which the Ward holds as core; the rules file keeps its character cap
- decision: the user rules link is ~/.claude/rules/sampo.md: session start moves an own foreman.md link there (c4), replacing the keep-the-name step of T-5048; never both links, so Claude Code loads the rules once
- interface: plugin/tests/test_home_text.py counts the old home path on README.md, INSTALL.md, plugin/README.md, MASTER.md, docs/map/ops-3.md (c3b) and BUILD_PROMPT.md, plugin/rules, plugin/skills, plugin/commands, plugin/templates, plugin/lib/ui-demo.json, plugin/evals (c3c); its baseline only goes down and ends at the one INSTALL.md line
## Assumptions (confidence)
## Acceptance criteria
- [ ] the old home path is on none of BUILD_PROMPT.md, plugin/rules, plugin/skills, plugin/commands, plugin/templates, plugin/lib/ui-demo.json and plugin/evals, the rules file stays under its character cap, and the test_home_text baseline reaches the one INSTALL.md line — verify with `python3 plugin/tests/run.py test_home_text`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] widen the scan to these surfaces, red  <- CURRENT
2. [ ] the sweep (core files: one Ward ask covers the rules, BUILD_PROMPT and the evals)
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:41Z created
- 2026-11-19T06:20:09Z set depends_on=['T-5299', 'T-5048']
- 2026-11-26T01:51:20Z batched into T-6792
## Follow-ups captured
- [ ] FEATURE: FEATURE: enforce the live-Sampo gate and the local-AI 100% cap in code: today they are rule text only (sampo.md Standing work rules), so nothing refuses an edit to the live checkout or a 100%-load run (f-edf3b3f4 discovered)
