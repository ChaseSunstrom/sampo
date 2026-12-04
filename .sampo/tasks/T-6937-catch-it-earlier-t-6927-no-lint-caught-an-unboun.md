---
id: T-6937
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-26T18:31:51Z
updated: 2026-11-29T23:26:34Z
asked: derived
batched_in: T-8354
---
# Catch it earlier (T-6927): no lint caught an unbound global: the NameError sat inside a…
## Raw request
> T-6927 (Trunk red at ee46bf982 on a clean HEAD worktree: 12 classes fail — test_train…) wasn't caught before it shipped: no lint caught an unbound global: the NameError sat inside a try that fell back to the full suite, so every gate stayed green and only slower; UndefinedNames now fails on it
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
- 2026-11-26T18:31:51Z created
- 2026-11-29T23:26:34Z batched into T-8354
## Follow-ups captured
