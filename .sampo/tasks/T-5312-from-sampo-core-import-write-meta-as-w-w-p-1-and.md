---
id: T-5312
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-19T06:13:45Z
updated: 2026-11-30T02:10:32Z
done_in: T-6601
---
# From sampo.core import(write_meta as w); w(p,1)` and `from sampo.core import set_panic`…
## Raw request
> from sampo.core import(write_meta as w); w(p,1)` and `from sampo.core import set_panic` already passed before this change (the `import\s+` requirement and the bare-`sampo` lookahead), so the guard ha…
> (noticed by an agent; research T-4893-review)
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
- 2026-11-19T06:13:45Z created
- 2026-11-26T01:49:26Z batched into T-6601
- 2026-11-30T02:10:32Z done in T-6601 (batch)
## Follow-ups captured
