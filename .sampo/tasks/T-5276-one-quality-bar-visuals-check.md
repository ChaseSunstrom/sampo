---
id: T-5276
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/visuals.py, plugin/lib/fmvisuals.py, plugin/tests/test_visuals_check.py, docs/map/files-lib-4.md, MASTER.md]
depends_on: [T-4327, T-5271]
source: user
created: 2026-11-19T06:13:24Z
updated: 2026-11-26T01:51:20Z
parent: T-4330
big_key: gate
big_sig: c17d48e4
harness_plan: big
batched_in: T-6792
---
# One quality bar: visuals.check
## Raw request
> Child gate of T-4330 (Skills for any project): One quality bar: visuals.check
## Interpretation
T-4330's Design, the interfaces this child touches:
- interface: sampo visuals [make|check] [ROOT] [--cmd C | --url U] [--no-shots] [--into README.md] [--force] [--json], in plugin/lib/sampo/visuals.py with its shim plugin/lib/fmvisuals.py; make is the default action, read from one words positional (a first word that is not make or check is ROOT), since two optional positionals would read sampo visuals ROOT as an unknown action
## Assumptions (confidence)
## Acceptance criteria
- [ ] visuals.check(root) runs the one GATES tuple (readme check files, alt text, pairs, budgets and walls; works figure gates; panelkit.check_svg; private text and foreign names; panels qa on each spec in docs/assets/panels) over docs/assets and the README of any project; a seeded fault per gate fails naming file and gate, a figure naming Sampo or a task id in a fixture fails foreign names, a clean set passes, and the gate names are the same for this repo and a fixture — verify with `python3 plugin/tests/run.py test_visuals_check`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests with one seeded fault per gate in a temp project, then check() in visuals.py calling the existing checks plus the foreign-names scan, its shim, MASTER bullet and map line  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:24Z created
- 2026-11-19T06:19:56Z set depends_on=['T-4327', 'T-5271']
- 2026-11-26T01:51:20Z batched into T-6792
## Follow-ups captured
