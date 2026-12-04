---
id: T-5924
type: SECURITY
tier: L
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T18:26:16Z
updated: 2026-11-22T18:35:07Z
asked: derived
inferred_deps: [T-5909]
inferred_why: T-5909: named in its request
---
# Landlock: workers write nothing shared; the parent applies lane ref and state updates…
## Raw request
> Landlock: workers write nothing shared; the parent applies lane ref and state updates after checking lane ownership and fast-forward (rival approach from T-5909)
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
- 2026-11-22T18:26:16Z created
- 2026-11-22T18:35:07Z from T-5909's builder: objects/ is still writable by a confined worker, and projects/ stays writable whole because fm task evidence writes there; mediated writes would close both
## Follow-ups captured
