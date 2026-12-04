---
id: T-4448
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-12T08:21:46Z
updated: 2026-12-02T06:01:39Z
done_in: T-6673
---
# FIX: a land's affected gate passed T-4388's merge while test_smith_cards.Harness was red…
## Raw request
> FIX: a land's affected gate passed T-4388's merge while test_smith_cards.Harness was red on it: the train ran 133 affected modules without test_smith_cards although the merge changed smith.py; the full suite found it 37 minutes later and reverted the merge, by which time two other lanes had merged that trunk. Find why the affected set left the module out (or served it from a stale green) and make a smith.py change always run the test_smith_* modules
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
- 2026-11-12T08:21:46Z created
- 2026-11-26T01:50:18Z batched into T-6673
- 2026-12-02T06:01:39Z done in T-6673 (batch)
## Follow-ups captured
