---
id: T-7217
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-27T07:16:03Z
updated: 2026-12-02T18:36:53Z
asked: derived
inferred_deps: [T-6617]
inferred_why: T-6617: named in its request
done_in: T-8370
---
# T-5691 cause unpinned: T-6617's StaleRetryAfterCap red passes on base, so the cap-held…
## Raw request
> T-5691 cause unpinned: T-6617's StaleRetryAfterCap red passes on base, so the cap-held lane re-poll bug is not reproduced; write a reproduction with a live count that drops after STALE_WAIT_S through the real _land_trains callers, then fix
> (a follow-up captured on T-6617)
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
- 2026-11-27T07:16:03Z created
- 2026-11-29T23:26:54Z batched into T-8370
- 2026-12-02T18:36:53Z done in T-8370 (batch)
## Follow-ups captured
