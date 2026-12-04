---
id: T-6453
type: FEATURE
tier: M
status: captured
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-25T17:03:47Z
updated: 2026-11-26T01:49:51Z
asked: derived
inferred_deps: [T-6184]
inferred_why: T-6184: named in its request
batched_in: T-6633
---
# Sampo lane land --dry is not dry: run as 'sampo lane land --dry --json' it ran 'sampo…
## Raw request
> sampo lane land --dry is not dry: run as 'sampo lane land --dry --json' it ran 'sampo task finish T-6184 --audit "sampo lane land: ..."' as its child (pid tree 3501887 -> 82759, 2026-11-25 11:03). A dry land must never close, merge or write state; test that a dry land leaves tasks and branches untouched.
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
- 2026-11-25T17:03:47Z created
- 2026-11-26T01:49:51Z batched into T-6633
## Follow-ups captured
