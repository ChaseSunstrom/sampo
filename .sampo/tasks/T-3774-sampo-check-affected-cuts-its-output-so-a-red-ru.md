---
id: T-3774
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T23:53:18Z
updated: 2026-12-02T06:01:39Z
done_in: T-6673
---
# Sampo check --affected cuts its output so a red run's failing class names can't be read…
## Raw request
> FIX: sampo check --affected cuts its output so a red run's failing class names can't be read (T-3746's builder saw '1057 failing classes' and no names, 2026-11-07); end the output with the 'failed class:' list (run.py prints it last for this reason, T-2319) and say when a run stopped at its deadline (NOT_STARTED) rather than counting those as failures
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
- 2026-11-07T23:53:18Z created
- 2026-11-26T01:50:18Z batched into T-6673
- 2026-12-02T06:01:39Z done in T-6673 (batch)
## Follow-ups captured
