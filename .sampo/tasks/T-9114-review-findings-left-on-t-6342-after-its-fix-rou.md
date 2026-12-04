---
id: T-9114
type: FIX
tier: M
status: captured
priority: normal
scope: [plugin/data/lead-context-budget.json, plugin/skills/design-extract/references/procedure.md, plugin/skills/problem-solving/references/procedure.md, plugin/skills/skill-writing/references/procedure.md, plugin/skills/readme-visuals/references/procedure.md, plugin/skills/coverage/references/procedure.md]
depends_on: []
source: discovered
created: 2026-11-30T22:32:08Z
updated: 2026-11-30T22:32:08Z
asked: derived
deferred_from: T-6342
---
# Review findings left on T-6342 after its fix rounds
## Raw request
> The lane pilot accepted T-6342 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - intent: MEDIUM CHANGELOG.md:13 The CHANGELOG entry credits this branch with splitting the nine skill bodies and lowering the budget to 2600, but neither change is in the diff: the 6 changed files include no SKILL.md, no plugin/data/lead-context-budget.json and no test_docs.py, so the SkillBody2600 c
> - intent: MEDIUM plugin/lib/sampo/hooks.py:1302 The diff makes several behaviour changes the request did not ask for: the Cards line becomes a budgeted SessionStart addon (cards_line joins pieces), the repo-config record is split into user_digest and repo_model_config (hooks.py:1175-1186), a request-n
> - intent: MEDIUM CHANGELOG.md:13 The request asked for the average lead context per turn to be measured before and after; only a baseline of 185k per turn is recorded in the task log, no after figure exists, and the CHANGELOG still states a cut with no number.
> - intent: LOW plugin/tests/test_cost.py:1496 The SessionStart budget assertion compares against hooks.CTX_BUDGET instead of the 1500 the request names, so raising the constant would keep the test green while the cap the user asked for grows.
> - operator: MEDIUM plugin/lib/sampo/hooks.py:1325 When the core's CORE_FLOOR (500) applies, the SessionStart context is not held to the 1500-byte CTX_BUDGET: a compaction with an active task, a standing mandate, a reboot line and a healed-files line can put about 1,500 to 1,700 bytes into additionalCo
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-30T22:32:08Z created
## Follow-ups captured
