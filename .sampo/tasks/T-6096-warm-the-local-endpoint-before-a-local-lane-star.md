---
id: T-6096
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T02:43:21Z
updated: 2026-11-28T08:25:05Z
asked: derived
done_in: T-6842
---
# Warm the local endpoint before a local lane starts: the first call takes 168-235 s while…
## Raw request
> PERF: warm the local endpoint before a local lane starts: the first call takes 168-235 s while the model loads cold (9-19% of a local builder's wall, T-6090 timing); a cheap warm-up request at brief time (or when a local lane is queued) hides it, skipped when a call in the last N minutes kept it warm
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
- 2026-11-23T02:43:21Z created
- 2026-11-26T01:51:47Z batched into T-6842
- 2026-11-28T08:25:05Z done in T-6842 (batch)
## Follow-ups captured
