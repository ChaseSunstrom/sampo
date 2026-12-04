---
id: T-5798
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T09:52:32Z
updated: 2026-11-28T14:59:56Z
done_in: T-6825
---
# Plan gate miscounts options: core._NUM_RE's trailing [ \t]* eats the space the next marker needs, so 'at load 35. 2) do less' reads '35.' as a marker and misses '2)'
## Raw request
> Plan gate miscounts options: core._NUM_RE's trailing [ \t]* eats the space the next marker needs, so 'at load 35. 2) do less' reads '35.' as a marker and misses '2)'
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] an Approach with a decimal or a sentence-ending number right before the next option marker counts all its options — verify with `python3 plugin/tests/run.py test_plan_gate_reads -k number_before_marker`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test-first with T-5789's real text ('… 57 s wall at load 35. 2) do less: …' and '3.4 s CPU'), then make the marker's trailing whitespace a lookahead so it consumes nothing the next marker needs  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T09:52:32Z created
- 2026-11-26T01:51:39Z batched into T-6825
- 2026-11-28T14:59:56Z done in T-6825 (batch)
## Follow-ups captured
