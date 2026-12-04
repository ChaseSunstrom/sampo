---
id: T-7976
type: FIX
tier: S
status: captured
priority: normal
scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
depends_on: []
source: discovered
created: 2026-11-29T09:34:16Z
updated: 2026-11-29T23:27:41Z
asked: derived
batched_in: T-8408
---
# Idle-pool tally (_held_back) counts as free the tasks _batch passes over through its…
## Raw request
> Idle-pool tally (_held_back) counts as free the tasks _batch passes over through its transitive passed chain, plus wide-deferred and yielded heads: it showed T-6702 and T-6843 as 2 free while head T-5723 was file-blocked and the past fill returned none. Add the reasons 'waits behind a passed-over task', 'wide: waits for an empty pool' and 'yielded this pass' so an idle pool says truly why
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
- 2026-11-29T09:34:16Z created
- 2026-11-29T23:27:41Z batched into T-8408
## Follow-ups captured
