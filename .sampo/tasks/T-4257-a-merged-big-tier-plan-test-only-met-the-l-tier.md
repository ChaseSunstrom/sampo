---
id: T-4257
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T11:57:09Z
updated: 2026-12-02T06:01:39Z
done_in: T-6673
---
# A merged big-tier plan test only met the L-tier plan rules after part A landed (T-4221…
## Raw request
> FIX: a merged big-tier plan test only met the L-tier plan rules after part A landed (T-4221 was green in its lane, red in the train): a lane whose base is behind a just-landed lane that touches the same module should re-run its affected tests on the trial merge before it is accepted, not find out in the train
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
- 2026-11-11T11:57:09Z created
- 2026-11-26T01:50:18Z batched into T-6673
- 2026-12-02T06:01:39Z done in T-6673 (batch)
## Follow-ups captured
