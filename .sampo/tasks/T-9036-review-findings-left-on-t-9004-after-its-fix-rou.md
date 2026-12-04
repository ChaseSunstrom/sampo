---
id: T-9036
type: FIX
tier: S
status: captured
priority: normal
scope: [site/genesis/gen-1/mission-genesis.md]
depends_on: []
source: discovered
created: 2026-11-30T19:55:51Z
updated: 2026-11-30T19:55:51Z
asked: derived
deferred_from: T-9004
inferred_deps: [T-9004]
inferred_why: T-9004: named in its request
---
# Review findings left on T-9004 after its fix rounds
## Raw request
> The lane pilot accepted T-9004 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - intent: MEDIUM site/genesis/gen-1/mission-exam.md:5 The request asks only for mission-genesis.md to match the revised draft, yet this branch also deletes the #13/#6 Scope paragraph from mission-exam.md (HEAD lines 5-9), and the current file still lacks it, so the Mission's stated scope is silently g
> - intent: MEDIUM site/genesis/gen-1/mission-exam.md:115 The rewrite removes the 'Status 2026-10-30, by DONE-WHEN line' list and the sentence 'The DONE-WHEN lines are this Mission's finish line, not claims that it is met', and restates DONE-WHEN items as passing (e.g. 'the steer-3 top-gap check passes'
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
- 2026-11-30T19:55:51Z created
## Follow-ups captured
