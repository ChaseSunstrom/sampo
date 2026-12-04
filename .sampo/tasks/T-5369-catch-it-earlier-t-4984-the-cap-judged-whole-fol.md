---
id: T-5369
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-19T14:05:41Z
updated: 2026-11-30T02:25:27Z
done_in: T-6710
---
# Catch it earlier (T-4984): the cap judged whole folders and doctor named only the lanes'…
## Raw request
> T-4984 (Gate cargo builds stop growing the disk: CARGO_INCREMENTAL=0 for the gate's throwaway checkouts, and the gate folder's dead incremental and unread artifacts swept) wasn't caught before it shipped: the cap judged whole folders and doctor named only the lanes' bytecode as freeable, so nothing sized the gate folder's own incremental and artifacts until a train was refused at 4 GB free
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
- 2026-11-19T14:05:41Z created
- 2026-11-26T01:50:37Z batched into T-6710
- 2026-11-30T02:25:27Z done in T-6710 (batch)
## Follow-ups captured
