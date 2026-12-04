---
id: T-3723
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-07T20:40:15Z
updated: 2026-11-30T12:20:32Z
done_in: T-6668
---
# Python3 -I -c 'sys.path.insert(…); from sampo import X; print(X.read…())' is refused as…
## Raw request
> FIX: python3 -I -c 'sys.path.insert(…); from sampo import X; print(X.read…())' is refused as driving Sampo's modules for read-only calls (_FM_MUTATORS matches any module.fn( call, fmguard.py ~1772; ~2295 refuses any from sampo import); accept calls to non-mutating names or point the hint at sampo verbs / plugin/tests/run.py (4 stops today)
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
- 2026-11-07T20:40:15Z created
- 2026-11-26T01:50:15Z batched into T-6668
- 2026-11-30T12:20:32Z done in T-6668 (batch)
## Follow-ups captured
