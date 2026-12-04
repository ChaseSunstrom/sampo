---
id: T-4779
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-16T03:20:11Z
updated: 2026-11-26T01:50:13Z
batched_in: T-6664
---
# A builder that leaves background sleeps or wait loops behind notifies the main session…
## Raw request
> FIX: a builder that leaves background sleeps or wait loops behind notifies the main session once per timer (T-2564's builder: six 'that is my sleep finishing' turns, about 3,000 tokens read for nothing): the builder brief says to end only when its own jobs have exited, and the harness-side note for such an interim stop is not treated as a report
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
- 2026-11-16T03:20:11Z created
- 2026-11-26T01:50:13Z batched into T-6664
## Follow-ups captured
