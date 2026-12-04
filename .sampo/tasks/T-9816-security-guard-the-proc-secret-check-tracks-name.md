---
id: T-9816
type: SECURITY
tier: L
status: captured
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-12-02T00:59:53Z
updated: 2026-12-02T00:59:53Z
asked: derived
inferred_deps: [T-6625]
inferred_why: T-6625: named in its request
---
# SECURITY: Guard: the /proc secret check tracks names by assignment and misses rebinding…
## Raw request
> SECURITY: Guard: the /proc secret check tracks names by assignment and misses rebinding and unbound names. Traced escapes (T-6625 audit 3, adversary, HIGH): a='/proc/self/en'; print(open(a+chr(118)+'iron').read()[:20]); a='x' passes; def r(a,b): return open(a+b).read() with r('/proc/self/en', chr(118)+'iron') passes; so does for p in ['/proc/self/en']: open(p+chr(118)+'iron'). Fix by a path-level check at read time, not name tracking; design choice for the lead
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
- 2026-12-02T00:59:53Z created
## Follow-ups captured
