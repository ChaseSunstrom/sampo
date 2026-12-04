---
id: T-7994
type: SECURITY
tier: L
status: captured
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-29T10:34:28Z
updated: 2026-11-29T10:34:28Z
asked: derived
inferred_deps: [T-3538]
inferred_why: T-3538: named in its request
---
# SECURITY: pre-existing guard fail-open, also on trunk d22abdf4c4 (not from T-3538): a…
## Raw request
> SECURITY: pre-existing guard fail-open, also on trunk d22abdf4c4 (not from T-3538): a python heredoc whose cd word is quoted (cd 'clean'; python3 -), globbed (c[d] lib; python3 -) or preceded by CDPATH= on the same line (CDPATH=X; cd clean; python3 -) passes while it imports the Sampo tree from an unjudged folder. Fix test-first: judge the cd word after shell quote removal and glob matching, and refuse CDPATH set on the lead. Adversary findings from the T-3538 pilot (adversary lens, 2026-11-29).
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
- 2026-11-29T10:34:28Z created
## Follow-ups captured
