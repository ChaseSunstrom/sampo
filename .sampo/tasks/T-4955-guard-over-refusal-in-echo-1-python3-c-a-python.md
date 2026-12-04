---
id: T-4955
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-18T07:57:29Z
updated: 2026-11-30T12:20:32Z
done_in: T-6668
---
# Guard over-refusal: in 'echo $(( 1 )) $(python3 -c ...)' a python from-import of the…
## Raw request
> Guard over-refusal: in 'echo $(( 1 )) $(python3 -c ...)' a python from-import of the bare package reads the word sampo as a sampo command the shell fills in ('$ in a sampo command…', system), while the plain dotted import passes; the computed-name check (fmguard ~6505, _fm_by_subst) should not read a word inside python -c code as a command. Seen while testing T-4893.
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
- 2026-11-18T07:57:29Z created
- 2026-11-26T01:50:15Z batched into T-6668
- 2026-11-30T12:20:32Z done in T-6668 (batch)
## Follow-ups captured
