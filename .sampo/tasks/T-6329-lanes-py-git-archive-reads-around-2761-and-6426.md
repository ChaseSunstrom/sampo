---
id: T-6329
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-25T08:41:43Z
updated: 2026-11-28T14:51:02Z
asked: derived
done_in: T-6832
---
# lanes.py git archive reads (around 2761 and 6426) have no size cap: stream with a cap and kill git past it
## Raw request
> lanes.py git archive reads (around 2761 and 6426) have no size cap: stream with a cap and kill git past it
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a git archive past the cap is cut and git killed, never read whole — verify with `python3 plugin/tests/run.py test_lanes -k ArchiveCapped`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test-first: ArchiveCapped red on trunk  <- CURRENT
2. [ ] reuse redfirst._archive's capped stream for both call sites
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-25T08:41:43Z created
- 2026-11-26T01:51:42Z batched into T-6832
- 2026-11-28T14:51:02Z done in T-6832 (batch)
## Follow-ups captured
