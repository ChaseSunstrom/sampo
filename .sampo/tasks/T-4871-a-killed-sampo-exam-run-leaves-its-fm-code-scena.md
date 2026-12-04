---
id: T-4871
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/louhi.py]
depends_on: []
source: discovered
created: 2026-11-17T05:29:06Z
updated: 2026-12-01T04:17:15Z
done_in: T-6649
---
# A killed sampo exam run leaves its fm code scenario child running until that child's own…
## Raw request
> A killed sampo exam run leaves its fm code scenario child running until that child's own deadline (pid survived the parent's kill, T-3010 builder): the exam run should kill its process group on SIGTERM/SIGINT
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
- 2026-11-17T05:29:06Z created
- 2026-11-26T01:50:04Z batched into T-6649
- 2026-12-01T04:17:15Z done in T-6649 (batch)
## Follow-ups captured
