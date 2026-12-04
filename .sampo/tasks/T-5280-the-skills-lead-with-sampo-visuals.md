---
id: T-5280
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/skills/readme-visuals/SKILL.md, plugin/skills/board-panels/SKILL.md, plugin/tests/test_visuals_skills.py]
depends_on: [T-5279, T-3733]
source: user
created: 2026-11-19T06:13:24Z
updated: 2026-11-26T01:51:13Z
parent: T-4330
big_key: skills
big_sig: 3f41102d
harness_plan: big
batched_in: T-6779
---
# The skills lead with sampo visuals
## Raw request
> Child skills of T-4330 (Skills for any project): The skills lead with sampo visuals
## Interpretation
T-4330's Design, the interfaces this child touches:
- none names its files: read T-4330's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] readme-visuals and board-panels name sampo visuals as their first step and the single verbs (sampo readme draft, diagram, shots, sampo panels plan, render) as the way to redo one figure, stay under 6000 characters with the core in the first 3000, and every sampo command they name parses, held by test_docexamples.examples and check — verify with `python3 plugin/tests/run.py test_visuals_skills`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing test_visuals_skills.py, then the first step of both skills rewritten around sampo visuals  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:24Z created
- 2026-11-19T06:19:57Z set depends_on=['T-5279', 'T-3733']
- 2026-11-26T01:51:13Z batched into T-6779
## Follow-ups captured
- [ ] RESEARCH: Split the playbooks SKILL.md index (9.5 KB) into a stub plus references/procedure.md, only once every stage INDEX.md holds its rows: sampo check playbooks and test_docs.py:321 read that index (T-5601 left it whole) (f-358f3eea followup)
