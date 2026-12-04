---
id: T-10045
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T13:45:53Z
updated: 2026-12-03T18:00:13Z
asked: derived
inferred_deps: [T-7665]
inferred_why: T-7665: named in its request
---
# The edit guard refuses .fm-scratch/plans/T-ID.PLANS.json with no active task, although…
## Raw request
> the edit guard refuses .fm-scratch/plans/T-ID.PLANS.json with no active task, although sampo lane brief's plan-gate refusal writes that file and says to fill it: the lead must write the plan elsewhere and pass --file. Plan files under .fm-scratch/plans are Sampo input, not project code: the guard should allow them (or the refusal should name a path the guard allows). Seen 2026-11-28 on T-7502, T-7665, T-7667.
> (a follow-up captured on T-7357)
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
- 2026-12-02T13:45:53Z created
- 2026-12-03T18:00:13Z dropped: duplicate of T-7671: same request (edit guard refuses .fm-scratch/plans/*.PLANS.json with no active task); T-7671 is planned, batched in T-8277
## Follow-ups captured
