---
id: T-9576
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T16:17:37Z
updated: 2026-12-01T16:17:37Z
asked: derived
---
# fm lane resume prints a builder brief for a task whose dormant sampo lane…
## Raw request
> FIX: fm lane resume prints a builder brief for a task whose dormant sampo lane (foreman.lanes/T-N, clean, work on its kept branch) still holds it, so the builder's sampo focus is refused and the take-back is wasted (T-4845 on 2026-12-01, lane at 8ae9333ca6). Resume should remove a clean dormant lane whose commits are on its kept branch (or brief the builder into that lane) before it prints the launch line; test: resume of a task held by a clean dormant sampo lane leaves no holder and focus succeeds.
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
- 2026-12-01T16:17:37Z created
## Follow-ups captured
