---
id: T-5993
type: FEATURE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-22T21:28:20Z
updated: 2026-11-22T23:46:14Z
asked: derived
done_in: T-5985
---
# Two ships deadlock: a hand ship waits on the claim marker's living standing-ship loop…
## Raw request
> Two ships deadlock: a hand ship waits on the claim marker's living standing-ship loop while that loop's child waits on the hand ship (2026-11-22 15:20-16:26, 66 min, no push). A waiter must detect a wait cycle and the older head defers or exits superseded; one atomic claim decides who tests (folds into T-5985's ship-wait class)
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
- 2026-11-22T21:28:20Z created
- 2026-11-22T21:28:56Z folded into T-5985's fix round; close when T-5985 lands
- 2026-11-22T21:38:49Z correction: the deadlock ran 15:08-15:28 (20 min), not 15:20-16:26; the land's ship waited on the hand ship from 15:08 until it was stopped
- 2026-11-22T23:46:14Z done in T-5985
## Follow-ups captured
