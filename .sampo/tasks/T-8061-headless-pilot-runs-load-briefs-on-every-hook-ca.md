---
id: T-8061
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-29T15:54:16Z
updated: 2026-11-29T16:00:55Z
asked: derived
inferred_deps: [T-5860]
inferred_why: T-5860: named in its request
---
# headless_pilot runs load_briefs on every hook call in an interactive Linux session…
## Raw request
> headless_pilot runs load_briefs on every hook call in an interactive Linux session (marker unset): measure on a large project and read only the open-brief index
> (a follow-up captured on T-5860)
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
- 2026-11-29T15:54:16Z created
- 2026-11-29T16:00:55Z review (operator, T-5860): load_briefs writes BRIEF_INDEX/OPEN/ACTIVE/CLOSED in other projects' state folders on a stale read, without a lock; the pid check reads other projects now (T-5860 round 3), so a read-only reader for the pid match is the fix
## Follow-ups captured
