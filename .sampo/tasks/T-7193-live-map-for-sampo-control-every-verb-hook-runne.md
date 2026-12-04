---
id: T-7193
type: FEATURE
tier: L
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T06:21:48Z
updated: 2026-12-02T15:26:31Z
asked: derived
done_in: T-8398
---
# Live map for Sampo Control: every verb, hook, runner slot, pilot review, train, gate and…
## Raw request
> Live map for Sampo Control: every verb, hook, runner slot, pilot review, train, gate and model call emits one typed event (who, what, task, lane, cost, duration, outcome) to an append-only log; the map is a projection of that log with zoom levels fleet > project > pipeline stage > lane > step > tool call, a time scrubber and replay; a coverage test fails when a CLI verb or hook has no emitter or no map node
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
- 2026-11-27T06:21:48Z created
- 2026-11-29T23:27:29Z batched into T-8398
- 2026-12-02T15:26:31Z done in T-8398 (batch)
## Follow-ups captured
