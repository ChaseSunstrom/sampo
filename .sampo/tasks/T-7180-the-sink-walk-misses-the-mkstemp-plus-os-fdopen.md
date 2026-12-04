---
id: T-7180
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T06:11:07Z
updated: 2026-11-29T23:27:27Z
batched_in: T-8397
---
# The sink walk misses the mkstemp plus os.fdopen write idiom (T-5033 adversary,…
## Raw request
> FIX: the sink walk misses the mkstemp plus os.fdopen write idiom (T-5033 adversary, verified): tempfile.mkstemp(dir=root) then os.fdopen(fd,'w').write(body) is never a sink. Add the branch, then review the eight fdopen sites it flags (edit, new, release, smith, core, cli, py)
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
- 2026-11-27T06:11:07Z created
- 2026-11-29T23:27:27Z batched into T-8397
## Follow-ups captured
