---
id: T-9796
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T00:37:01Z
updated: 2026-12-03T18:00:59Z
asked: derived
dropped_as: mistake
---
# core.py:305-306 now() appends Z to clock() without UTC conversion; pre-existing,…
## Raw request
> core.py:305-306 now() appends Z to clock() without UTC conversion; pre-existing, unverified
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
- 2026-12-02T00:37:01Z created
- 2026-12-03T18:00:59Z dropped: false alarm: core.clock() returns an aware UTC datetime (datetime.now(timezone.utc), or astimezone(utc) for FOREMAN_NOW; core.py:294-304) so now() appending Z is correct (core.py:307-308)
## Follow-ups captured
