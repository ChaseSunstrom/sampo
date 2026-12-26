---
id: T-7419
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/serve.py]
depends_on: []
source: user
created: 2026-11-27T18:22:33Z
updated: 2026-11-29T23:27:06Z
asked: verbatim
inferred_deps: [T-7044, T-7411]
batched_in: T-8379
---
# Stuck-lane classifier and action table: one pass in the runner sorts every returned,…
## Raw request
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
- 2026-11-27T18:22:33Z created
- 2026-11-27T18:31:49Z steer (T-7386 review F1, declined there): a returned lane with a dirty tree and no other cause is never taken back. Classify it here as 'dirty, no cause' with a git status cached per lane HEAD + builder_returned stamp (no git per lane per pass), skip lanes whose _stop(b)[0] == 'merged', and report 'occupied' (a cwd inside the lane, T-7386 F2) as its own cause with the holding pid's age
- 2026-11-29T23:27:06Z batched into T-8379
## Follow-ups captured
