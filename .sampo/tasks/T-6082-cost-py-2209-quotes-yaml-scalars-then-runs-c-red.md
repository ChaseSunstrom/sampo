---
id: T-6082
type: SECURITY
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T01:44:36Z
updated: 2026-11-23T01:44:36Z
asked: derived
---
# cost.py ~2209 quotes YAML scalars then runs c.redact over the whole file: the…
## Raw request
> cost.py ~2209 quotes YAML scalars then runs c.redact over the whole file: the redact-after-quote shape T-6074 removed from the split script (a secret beside a quote survives the pattern); redact each value before quoting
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
- 2026-11-23T01:44:36Z created
## Follow-ups captured
