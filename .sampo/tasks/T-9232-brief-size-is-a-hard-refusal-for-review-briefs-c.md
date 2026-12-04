---
id: T-9232
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T04:14:15Z
updated: 2026-12-03T17:58:21Z
asked: derived
---
# - Brief size is a hard refusal for review briefs (`cli.py:9735`) but only a warning for…
## Raw request
> - Brief size is a hard refusal for review briefs (`cli.py:9735`) but only a warning for builder briefs (`lanes.py:5372`). Mismatch worth a task
> (a follow-up captured on T-3330)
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
- 2026-12-01T04:14:15Z created
- 2026-12-03T17:58:21Z dropped: stale: review briefs no longer hard-refuse (cli.py BRIEF_MAX spills parts to a context file and only warns, T-6005); builder briefs past OWN_CAP are refused at plan time (lanes.py:8267, T-6047); the cited mismatch no longer exists
## Follow-ups captured
