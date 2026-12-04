---
id: T-2169
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-10-30T14:58:10Z
updated: 2026-12-02T00:59:49Z
review_freed: 2026-11-22T10:00:43Z
done_in: T-6589
---
# Genesis gen 2: run the rebuild-from-gen-0 challenger (a fresh session rebuilds gen-1's…
## Raw request
> Genesis gen 2: run the rebuild-from-gen-0 challenger (a fresh session rebuilds gen-1's seed from gen-0 alone; drift and select compare) and fmbench.stranger on a never-seen repo, once each; critique-genesis lists both as not attempted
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
- 2026-10-30T14:58:10Z created
- 2026-10-31T01:03:04Z blocked: gen 2 work: the rebuild-from-gen-0 challenger runs against gen 2's seed, which gen 1 writes after its critiques, select, drift and sweep (T-2077, held at Mission 3's critique, T-2221)
- 2026-11-22T10:01:01Z unblocked: blocked review: every task it waited on is closed (T-2077, T-2221); the reason read as tasks only
- 2026-11-26T01:49:20Z batched into T-6589
- 2026-12-02T00:59:49Z done in T-6589 (batch)
## Follow-ups captured
