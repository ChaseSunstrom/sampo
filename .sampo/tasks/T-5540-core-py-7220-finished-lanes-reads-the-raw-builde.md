---
id: T-5540
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T03:27:53Z
updated: 2026-11-29T16:37:48Z
done_in: T-6807
---
# core.py:7220` — `finished_lanes` reads the raw `builder_returned`, while…
## Raw request
> core.py:7220` — `finished_lanes` reads the raw `builder_returned`, while `lanes._builder_returned` (`lanes.py:4448`) handles a relaunch's stale mark. A relaunched lane can read as finished until the …
> (a follow-up captured on T-3268)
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
- 2026-11-22T03:27:53Z created
- 2026-11-26T01:51:29Z batched into T-6807
- 2026-11-29T16:37:48Z done in T-6807 (batch)
## Follow-ups captured
