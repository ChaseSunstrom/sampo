---
id: T-5761
type: PERFORMANCE
tier: L
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T08:14:59Z
updated: 2026-12-03T07:06:48Z
---
# Gate ledger auto-skip (T-5704 follow-up, after T-5716 has two weeks of records): a gate…
## Raw request
> Gate ledger auto-skip (T-5704 follow-up, after T-5716 has two weeks of records): a gate with no catches on a risk class over 14 days is skipped for that class with a sampo decide record, and turns back on when a miss traces to its absence; sensitive paths, SECURITY and L stay in the full flow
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
- 2026-11-22T08:14:59Z created
- 2026-12-03T07:06:48Z dropped: duplicate of T-8803: both ask for the gate ledger's automatic skip of no-catch gates (the T-5704 follow-up); T-8803 is the open one with the same text
## Follow-ups captured
