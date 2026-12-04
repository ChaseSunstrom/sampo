---
id: T-6428
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-25T15:36:47Z
updated: 2026-12-03T17:57:17Z
asked: derived
---
# Stale CLEAN route test: confirm which commit made references/clean/INDEX.md the route…
## Raw request
> Stale CLEAN route test: confirm which commit made references/clean/INDEX.md the route answer and whether the skill docs say INDEX-first; fix the docs or the test's intent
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
- 2026-11-25T15:36:47Z created
- 2026-12-03T17:57:17Z dropped: done on trunk: plugin/tests/test_playbook_machinery.py:262-263 now expects references/clean/INDEX.md (since T-6310) and passes (26 OK); plugin/skills/playbooks/SKILL.md:11,20 says INDEX-first
## Follow-ups captured
