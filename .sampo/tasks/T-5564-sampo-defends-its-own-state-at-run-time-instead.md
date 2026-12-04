---
id: T-5564
type: SECURITY
tier: L
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T05:24:38Z
updated: 2026-11-26T01:49:58Z
batched_in: T-6642
---
# Sampo defends its own state at run time instead of the guard parsing shell text (T-5547…
## Raw request
> Sampo defends its own state at run time instead of the guard parsing shell text (T-5547 decision): the CLI resolves home from the passwd entry, not $HOME, and inside a Claude Code session refuses a state override (FOREMAN_HOME, FOREMAN_STATE, SAMPO_HOME) that the test runner did not mark, so no shell indirection can point a gated command at forged state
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
- 2026-11-22T05:24:38Z created
- 2026-11-26T01:49:58Z batched into T-6642
## Follow-ups captured
