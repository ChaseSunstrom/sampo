---
id: T-4749
type: RESEARCH
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-15T20:42:30Z
updated: 2026-11-15T20:42:30Z
---
# Most of the other project's risk points come from guard refusals that mean 'the guard…
## Raw request
> Most of the other project's risk points come from guard refusals that mean 'the guard could not read this', not a destructive attempt: in 7 days 10x credentials:written-from-interpreter-code, 7x system:text-becomes-command, 7x system:script-nests-too-deep, 5x rm-outside:unresolvable-target, 2x credentials:not-known-before-runs (sampo risk -p). T-4742's strict excuse rule excuses none of them in replay. Options for the user to choose between: (a) the guard reads more of these shapes so they pass (precision work, T-4740 family); (b) refusals for unreadability spend a fraction of a point; (c) leave as is and the user sets the cap per project. Do (a) unasked; (b) changes the brake and needs the user's yes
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
- 2026-11-15T20:42:30Z created
## Follow-ups captured
