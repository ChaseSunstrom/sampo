---
id: T-7472
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T21:02:47Z
updated: 2026-11-30T03:17:49Z
asked: derived
done_in: T-8276
---
# A task closed done inside its lane whose branch never merged has its lane removed and is…
## Raw request
> FIX: a task closed done inside its lane whose branch never merged has its lane removed and is lost: T-6570 closed done in-lane 2026-11-26 02:40Z, lane_rm 08:45Z kept foreman/T-6570 (2 unmerged commits, 640 behind trunk) and nothing re-queued it for a day. Done with a lane branch not reachable from trunk should stay unlanded (land queue) or reopen, and lane rm should refuse or re-queue it.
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
- 2026-11-27T21:02:47Z created
- 2026-11-29T23:25:04Z batched into T-8276
- 2026-11-30T03:17:49Z done in T-8276 (batch)
## Follow-ups captured
