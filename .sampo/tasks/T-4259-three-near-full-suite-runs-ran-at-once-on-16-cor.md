---
id: T-4259
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T11:59:36Z
updated: 2026-11-26T01:50:34Z
batched_in: T-6703
---
# Three near-full suite runs ran at once on 16 cores (a train gate, a lane's affected…
## Raw request
> PERF: three near-full suite runs ran at once on 16 cores (a train gate, a lane's affected check after a core.py change, the ambient run), load 31, each several times slower and the ambient run timing out (exit 124): a run whose selection is most of the suite should reuse another live run's results for the same tree-and-test content hash and wait for classes already running elsewhere instead of running them again (programme 1, milestone 3)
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
- 2026-11-11T11:59:36Z created
- 2026-11-11T12:02:53Z seen 2026-11-11 06:02: 'fm check ambient run' (nice 0) started the same 200-class selection in the T-4221 lane 9 minutes after 'sampo check --affected --evidence' (nice 15) began it on the same tree; both waited on slots class by class. The ambient runner must skip (or join) when a live check already runs its selection on the same tree, and must run niced.
- 2026-11-26T01:50:34Z batched into T-6703
## Follow-ups captured
