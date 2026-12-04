---
id: T-6209
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T06:06:19Z
updated: 2026-11-28T14:59:56Z
asked: derived
inferred_deps: [T-5789]
inferred_why: T-5789: named in its request
done_in: T-6825
---
# core._NUM_RE eats the separator the next option marker needs: 'at load 35. 2) do less'…
## Raw request
> core._NUM_RE eats the separator the next option marker needs: 'at load 35. 2) do less' reads as a marker '35.' that swallows the space, so '2)' is missed and the plan gate says 'Approach names 1 option' for a plan with three (T-5789's plan, night 2026-11-22). Make the trailing [ \t]* a lookahead (or require the delimiter to be followed by a space for '.'), test with a decimal or a sentence-ending number right before the next marker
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
- 2026-11-23T06:06:19Z created
- 2026-11-26T01:51:39Z batched into T-6825
- 2026-11-28T14:59:56Z done in T-6825 (batch)
## Follow-ups captured
