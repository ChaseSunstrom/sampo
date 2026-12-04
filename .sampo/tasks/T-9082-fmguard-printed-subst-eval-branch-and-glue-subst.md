---
id: T-9082
type: CLEAN
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T21:35:50Z
updated: 2026-11-30T21:35:50Z
asked: derived
inferred_deps: [T-8359]
inferred_why: T-8359: named in its request
---
# Fmguard _PRINTED_SUBST (eval branch) and _GLUE_SUBST both parse $(echo|printf …) with…
## Raw request
> CLEAN: fmguard _PRINTED_SUBST (eval branch) and _GLUE_SUBST both parse $(echo|printf …) with different word rules (quote-split echo, path prefix); fold the eval branch onto _GLUE_SUBST/_glue_printed so they cannot drift (T-8359 maintainer LOW)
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
- 2026-11-30T21:35:50Z created
## Follow-ups captured
