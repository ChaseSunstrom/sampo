---
id: T-6079
type: SECURITY
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T01:34:05Z
updated: 2026-11-29T22:09:45Z
asked: derived
done_in: T-6841
---
# core._git returns an empty string on failure, which fails open for any gate that reads…
## Raw request
> core._git returns an empty string on failure, which fails open for any gate that reads its output (seen by T-6061)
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
- 2026-11-23T01:34:05Z created
- 2026-11-26T01:51:47Z batched into T-6841
- 2026-11-29T22:09:45Z done in T-6841 (batch)
## Follow-ups captured
