---
id: T-5307
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-19T06:13:44Z
updated: 2026-12-02T02:52:56Z
done_in: T-6620
---
# A commit to trunk while a merge train's gate runs voids hours of gate: on 2026-11-18 a…
## Raw request
> A commit to trunk while a merge train's gate runs voids hours of gate: on 2026-11-18 a subagent committed 'Review fixes (T-4670)' onto foreman/build at 15:40 and train 4's 3 h 13 min gate (38 lanes) was thrown away (trunk moved). The guard should refuse (or hold) git commit/merge/cherry-pick on the trunk in the main checkout while the train lock is held, naming the train and how long its gate has run, with the train's own land exempt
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
- 2026-11-19T06:13:44Z created
- 2026-11-26T01:49:41Z batched into T-6620
- 2026-12-02T02:52:56Z done in T-6620 (batch)
## Follow-ups captured
