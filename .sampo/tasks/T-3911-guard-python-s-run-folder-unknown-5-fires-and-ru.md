---
id: T-3911
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-08T12:45:20Z
updated: 2026-11-30T12:20:32Z
done_in: T-6668
---
# Guard: python's 'run folder unknown' (5 fires) and 'run folder holds a file named like…
## Raw request
> Guard: python's 'run folder unknown' (5 fires) and 'run folder holds a file named like its import' (3) refuse read-only python after a cd the guard can resolve, or cd plugin/lib; skip the folder check when the cd target resolves and the code calls no _FM_MUTATORS, else point the hint at python3 -I (fmguard.py:2302-2326)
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
- 2026-11-08T12:45:20Z created
- 2026-11-26T01:50:15Z batched into T-6668
- 2026-11-30T12:20:32Z done in T-6668 (batch)
## Follow-ups captured
