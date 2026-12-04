---
id: T-9828
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-12-02T01:26:59Z
updated: 2026-12-02T01:26:59Z
asked: derived
inferred_deps: [T-9121]
inferred_why: T-9121: named in its request
---
# Killsafe orphan sweep (T-9121): a tool call that runs setsid sh -c 'daemon & exit 0'…
## Raw request
> killsafe orphan sweep (T-9121): a tool call that runs setsid sh -c 'daemon & exit 0' leaves a daemon whose session has no leader; the sweep and launch-end reap read it as dead and end it by token. Record each tool shell's session at its start and spare sessions not started by a dead launch
> (a follow-up captured on T-9121)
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
- 2026-12-02T01:26:59Z created
## Follow-ups captured
