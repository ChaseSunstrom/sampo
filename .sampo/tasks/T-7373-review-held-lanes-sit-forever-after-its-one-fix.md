---
id: T-7373
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot.py]
depends_on: []
source: discovered
created: 2026-11-27T14:23:48Z
updated: 2026-12-02T00:49:21Z
asked: derived
done_in: T-7466
---
# Review-held lanes sit forever: after its one fix round a changes-asked lane 'waits for the builder's next commit' and the lead takes it, but no lead does (40 held at 08:15)
## Raw request
> Review-held lanes sit forever: after its one fix round a changes-asked lane 'waits for the builder's next commit' and the lead takes it, but no lead does (40 held at 08:15)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a lane past its fix rounds with blocking findings is re-queued as a fresh build carrying the findings (or settled when none block), never left waiting; no lane stays changes_asked past one pilot pass — verify with `python3 plugin/tests/run.py test_lanepilot -k Exhausted`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test first: a lane at MAX_FIX_ROUNDS with blocking findings ends re-queued with its findings in the brief; one with only non-blocking findings settles (defer + accept)  <- CURRENT
2. [ ] pilot: replace the lead hand-off (lanepilot.py:409, 2114) with that; the pilot --all pass picks changes_asked lanes too
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-27T14:23:48Z created
- 2026-11-27T20:50:21Z batched into T-7466
- 2026-11-28T03:47:51Z set priority=urgent
- 2026-12-02T00:49:21Z done in T-7466 (batch)
## Follow-ups captured
