---
id: T-3728
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T21:52:09Z
updated: 2026-11-26T01:50:23Z
batched_in: T-6682
---
# A command that starts with 'sampo focus ID &&' (or 'sampo task new … --focus &&') and…
## Raw request
> FIX: a command that starts with 'sampo focus ID &&' (or 'sampo task new … --focus &&') and then writes in the project is refused for having no task, because the guard reads the line before the focus runs (T-0404 only adds a hint); a yeerr session hit it twice on 2026-11-07. When the focus heads an && chain and ID is an open task in this project (or task new … --focus creates one), let the writes after it count as briefed: && means they run only if the focus succeeded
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
- 2026-11-07T21:52:09Z created
- 2026-11-26T01:50:23Z batched into T-6682
## Follow-ups captured
