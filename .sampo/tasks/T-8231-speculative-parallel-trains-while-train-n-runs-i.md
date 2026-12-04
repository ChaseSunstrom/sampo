---
id: T-8231
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-29T21:11:54Z
updated: 2026-11-29T23:25:21Z
asked: derived
batched_in: T-8292
---
# Speculative parallel trains: while train N runs its gate, train N+1 runs its gate on N's…
## Raw request
> PERF: speculative parallel trains: while train N runs its gate, train N+1 runs its gate on N's merged tip (a merge queue in the Zuul style); N green lands both, N red drops N+1's run and reruns it on main. NUMBERS: train 13:54-14:51 took 57 min for 5 lanes, about 50 min of it in two gate runs; git merge-tree takes 2 ms and status 25 ms, so the gate, not git, sets the landing rate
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
- 2026-11-29T21:11:54Z created
- 2026-11-29T23:25:21Z batched into T-8292
## Follow-ups captured
