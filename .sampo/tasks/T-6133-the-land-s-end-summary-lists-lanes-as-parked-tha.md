---
id: T-6133
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T03:33:57Z
updated: 2026-11-23T03:33:58Z
asked: derived
batched_in: T-6136
---
# The land's end summary lists lanes as parked that landed later in the same land…
## Raw request
> the land's end summary lists lanes as parked that landed later in the same land (21:25:58: 'parked T-6090 / T-5707 / T-6048' after 'closed T-6090' at 21:14:38, 'closed T-6048' at 21:14:35, and T-5707's merge 81dca8842 on trunk), so watchers and the lead act on stale parks; the summary must list only a lane's final outcome in that land. DONE-WHEN: a stub land where a lane parks in train 1 and lands in train 2 summarises it as landed only :: python3 plugin/tests/run.py test_lane_train -k SummaryFinalOutcome
> (a follow-up captured on T-5093)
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
- 2026-11-23T03:33:57Z created
- 2026-11-23T03:33:58Z batched into T-6136
## Follow-ups captured
