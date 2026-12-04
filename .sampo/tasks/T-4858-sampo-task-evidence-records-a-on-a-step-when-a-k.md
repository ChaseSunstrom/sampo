---
id: T-4858
type: FIX
tier: S
status: dropped
priority: normal
scope: [plugin/lib/sampo/evidence.py]
depends_on: []
source: discovered
created: 2026-11-17T02:23:23Z
updated: 2026-11-17T02:24:10Z
---
# Sampo task evidence records a ✗ on a step when a -k slice matches nothing in one of…
## Raw request
> sampo task evidence records a ✗ on a step when a -k slice matches nothing in one of several named modules, so a run that passed in the module that has the tests shows red; count a module with no match as skipped, and fail only when no module matches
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
- 2026-11-17T02:23:23Z created
- 2026-11-17T02:24:10Z dropped: by design: run.py fails a named module that -k matches nothing in (T-1287, plugin/tests/run.py:3029), so a criterion naming two modules proves each has its tests; the builder's stray red was a slice run before its tests existed
## Follow-ups captured
