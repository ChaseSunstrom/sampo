---
id: T-10320
type: FIX
tier: L
status: captured
priority: normal
scope: [plugin/lib/fmguard.py]
depends_on: []
source: discovered
created: 2026-12-03T06:59:10Z
updated: 2026-12-03T06:59:10Z
asked: derived
---
# FIX: the guard's IFS-split check models names only partly (T-6627 review residuals,…
## Raw request
> FIX: the guard's IFS-split check models names only partly (T-6627 review residuals, T-8488 rounds 2-3): a name set by arithmetic (( Z=… )), let, declare or a nameref, and _literal_blank's escape and unbalanced-quote handling, are read as unset; make every name the line sets or expands unknown and fail closed (test-first, fixtures in guard_evasions.jsonl)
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
- 2026-12-03T06:59:10Z created
## Follow-ups captured
