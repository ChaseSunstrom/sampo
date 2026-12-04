---
id: T-4954
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-18T07:57:29Z
updated: 2026-12-02T06:08:21Z
done_in: T-6764
---
# Sampo check --affected ends with the same line red or green ('(the full gates still…
## Raw request
> sampo check --affected ends with the same line red or green ('(the full gates still decide…)' after the gate-skip lines), so a 'tail -3' of it read 4 red lane checks as green on 2026-11-17 (T-4735, T-4747, T-4147, T-4853) and the land then held them: print a one-line verdict last (green · red: CLASSES · cut off: N of M ran), as the last line of every check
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
- 2026-11-26T01:51:05Z batched into T-6764
- 2026-12-02T06:08:21Z done in T-6764 (batch)
## Follow-ups captured
