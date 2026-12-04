---
id: T-5531
type: FIX
tier: M
status: captured
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-22T03:10:11Z
updated: 2026-11-22T03:10:11Z
---
# The night's model bench re-cuts a backend that alone overruns the 2.5 h deadline every…
## Raw request
> FIX: the night's model bench re-cuts a backend that alone overruns the 2.5 h deadline every night with no progress: bench_due stays true while _cut_pending names it (louhi.py:1277, 1819-1825). Cap retries per backend or run the owed backend with a smaller slice, and record the stall; also a night where every decision backend is trained-on writes no non-baseline row, so the job repeats nightly (louhi.py:1286-1290) (open from T-5377's review, re-checked 2026-11-21)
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
- 2026-11-22T03:10:11Z created
## Follow-ups captured
