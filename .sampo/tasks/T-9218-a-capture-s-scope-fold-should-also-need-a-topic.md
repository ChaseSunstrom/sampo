---
id: T-9218
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T04:04:14Z
updated: 2026-12-03T17:38:25Z
asked: derived
---
# A capture's scope fold should also need a topic match with the host, not the scope alone…
## Raw request
> FIX: a capture's scope fold should also need a topic match with the host, not the scope alone (T-6991's second sentence; changes every non---new fold)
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
- 2026-12-01T04:04:14Z created
- 2026-12-03T17:38:25Z dropped: done on trunk: plugin/lib/sampo/triggers.py:583-587 (_place) needs a title-word topic match (recall._title_tokens) besides the scope match before an append, per T-6991 (adf54dc58c); test_discovered_fold.py:15 relies on it
## Follow-ups captured
