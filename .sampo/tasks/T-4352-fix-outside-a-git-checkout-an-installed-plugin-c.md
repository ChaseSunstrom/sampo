---
id: T-4352
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T17:58:36Z
updated: 2026-12-02T02:37:22Z
done_in: T-6705
---
# FIX: outside a git checkout (an installed plugin copy, an unpacked tree)…
## Raw request
> FIX: outside a git checkout (an installed plugin copy, an unpacked tree) train._code_id() is '' and a land's remembered refusal no longer notices that the brief changed: test_lane_land.Land.test_a_refused_close_is_remembered fails on an unpacked copy of main (2026-11-11: 'no retry' although the brief's Approach changed) and passes in a checkout. The record line 'land: close refused: WHY @ HASH TIP CODE' with an empty CODE is read back with its fields shifted (train._refused_before's pattern). Write the three fields so an empty one cannot shift the others, and run that test once outside git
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
- 2026-11-11T17:58:36Z created
- 2026-11-26T01:50:35Z batched into T-6705
- 2026-12-02T02:37:22Z done in T-6705 (batch)
## Follow-ups captured
