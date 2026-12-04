---
id: T-6587
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-26T01:40:14Z
updated: 2026-11-28T08:25:05Z
asked: derived
done_in: T-6842
---
# Sampo lane pilot takes many lane ids (or --all-held) and pilots them N at a time; a…
## Raw request
> PERF: sampo lane pilot takes many lane ids (or --all-held) and pilots them N at a time; a serial re-pilot of 43 held lanes at up to 25 min each was a 18 h wait. Also: a hand-worked lane (no builder return) pilots as 'exception: its builder has not returned' — accept a lead-worked lane's commit as its return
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
- 2026-11-26T01:40:14Z created
- 2026-11-26T01:51:47Z batched into T-6842
- 2026-11-28T08:25:05Z done in T-6842 (batch)
## Follow-ups captured
