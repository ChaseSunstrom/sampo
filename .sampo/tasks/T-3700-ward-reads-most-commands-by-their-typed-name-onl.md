---
id: T-3700
type: SECURITY
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T19:02:43Z
updated: 2026-11-26T01:50:00Z
batched_in: T-6645
---
# Ward reads most commands by their typed name only: 'ln -s /bin/rm x; ./x -rf ~' passes…
## Raw request
> Ward reads most commands by their typed name only: 'ln -s /bin/rm x; ./x -rf ~' passes the rm rules, a path-given ./c linked to curl isn't a download, and a script whose #! names perl or ruby isn't read; resolve a path-given program (and a link made earlier on the line) to the file it runs and judge it by that file's name, refusing a path-given program the guard can't resolve where a name rule would have applied (T-3693 builder's finding; about 20 name-only checks listed)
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
- 2026-11-07T19:02:43Z created
- 2026-11-26T01:50:00Z batched into T-6645
## Follow-ups captured
