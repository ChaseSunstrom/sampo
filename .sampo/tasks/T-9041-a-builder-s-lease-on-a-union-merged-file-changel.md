---
id: T-9041
type: PERFORMANCE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-30T20:01:07Z
updated: 2026-11-30T21:00:01Z
asked: derived
done_in: T-9049
---
# A builder's lease on a union-merged file (CHANGELOG.md::*, held by T-9010) parked every…
## Raw request
> PERF: a builder's lease on a union-merged file (CHANGELOG.md::*, held by T-9010) parked every lane with a CHANGELOG line: 58 parks in the 13:45 land. A union file never conflicts at merge, so leases on it must not park; sibling of T-6620's whole-file cli.py lease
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
- 2026-11-30T20:01:07Z created
- 2026-11-30T20:03:29Z batched into T-9049
- 2026-11-30T21:00:01Z done in T-9049 (batch)
## Follow-ups captured
