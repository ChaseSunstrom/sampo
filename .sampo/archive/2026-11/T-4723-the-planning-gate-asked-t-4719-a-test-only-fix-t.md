---
id: T-4723
type: FIX
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-15T15:36:39Z
updated: 2026-11-15T15:37:15Z
---
# The planning gate asked T-4719 (a test-only fix to a test's hook) for a cold rival read…
## Raw request
> The planning gate asked T-4719 (a test-only fix to a test's hook) for a cold rival read as 'a one-way step (release)': its title held the words push and ship. The one-way read must come from what the plan's steps do (a publish, a delete, a migration named in a step or its commands), judged by the model reading the plan where a model is at hand, not from words in the title; a FIX whose scope is test files only is never one-way. Measure: replay the last 200 tasks' gate verdicts and list the one-way calls a reader disagrees with.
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
- 2026-11-15T15:36:39Z created
- 2026-11-15T15:37:15Z dropped: folded into T-4712 (same gate, same kind of misread)
## Follow-ups captured
