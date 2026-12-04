---
id: T-5308
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-19T06:13:44Z
updated: 2026-12-02T06:08:21Z
inferred_deps: [T-4993]
inferred_why: T-4993: named in its request
done_in: T-6764
---
# FIX: a land's final ship spent T-4993's publish grant while a hand ship on that grant…
## Raw request
> FIX: a land's final ship spent T-4993's publish grant while a hand ship on that grant was testing: the land's ship pushed nothing (exit 0 in 1 s, its post-merge-verified commit was behind HEAD, origin main still lacked 17 commits) and spent the grant as 'nothing left to push'; the hand ship then refused at push time ('the publish grant was already spent; nothing was pushed') after 3 min of tests (2026-11-19 03:36Z, ledger grant_spent by sampo lane land). train._ship's _ship_alive sees only detached land ships, not a hand ship's ship_testing marker; and 'nothing to ship' up to the verified commit is not 'nothing left to push'.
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
- 2026-11-19T06:13:44Z created
- 2026-11-26T01:51:05Z batched into T-6764
- 2026-12-02T06:08:21Z done in T-6764 (batch)
## Follow-ups captured
