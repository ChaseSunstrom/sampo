---
id: T-5570
type: PERFORMANCE
tier: L
status: captured
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T05:50:01Z
updated: 2026-11-26T01:50:52Z
batched_in: T-6739
---
# Tests in seconds (the user, same ask): a builder's or a land's test run starts from a…
## Raw request
> Tests in seconds (the user, same ask): a builder's or a land's test run starts from a warm pre-imported worker pool and runs only the affected classes with cached results reused, so a typical S lane's criteria run in seconds even at load 40 (today an affected check stopped at 1020 s with 100 of 658 classes run, T-5017); measured per run in the run cache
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
- 2026-11-22T05:50:01Z created
- 2026-11-26T01:50:52Z batched into T-6739
## Follow-ups captured
