---
id: T-9161
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T00:26:11Z
updated: 2026-12-03T17:41:41Z
asked: derived
inferred_deps: [T-9049]
inferred_why: T-9049: named in its request
---
# FIX: pipeline ratchet noise band: one fast outlier lowers a stage's record and an honest…
## Raw request
> FIX: pipeline ratchet noise band: one fast outlier lowers a stage's record and an honest run inside the margin is refused (selfgate.pipeline_ratchet; kept as min per the T-9049 title).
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
- 2026-12-01T00:26:11Z created
- 2026-12-03T17:41:41Z dropped: duplicate of T-9172: both ask that one fast outlier must not lower the pipeline ratchet record and refuse honest runs; T-9172 covers it with a rolling median or re-record verb
## Follow-ups captured
