---
id: T-8990
type: FIX
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T18:32:58Z
updated: 2026-12-03T17:30:36Z
asked: derived
---
# A batch host's finish marks its dropped members done: _settle_batch skips only done…
## Raw request
> A batch host's finish marks its dropped members done: _settle_batch skips only done members, so a member dropped while still batched_in the host flips to done (T-8118, T-8184, T-8187 in T-8440); and no verb removes a member from a batch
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
- 2026-11-30T18:32:58Z created
- 2026-12-03T17:30:36Z dropped: done on trunk: cli.py:5498 _settle_batch keeps a closed member closed (commit 036aadb02c, test_batch), cli.py:5425-5440 removes a member from a batch
## Follow-ups captured
