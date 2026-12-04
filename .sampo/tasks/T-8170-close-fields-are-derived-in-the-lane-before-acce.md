---
id: T-8170
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-29T18:56:32Z
updated: 2026-12-01T03:52:06Z
asked: verbatim
batched_in: T-8456
---
# Close fields are derived in the lane before accept, so the land closes every merged task…
## Raw request
> FIX: close fields are derived in the lane before accept, so the land closes every merged task itself and the hand close at train.py:5686-5711 has nothing left to do
> CONTEXT: from research brainstorm-20261129 (five recon reports, 2026-11-29); file:line cites in the note. Already tracked and skipped: Rust fast path T-8065, oversize briefs T-8158, speculative trains T-5934, large-file sharing T-8029, stacked lanes T-4460, one reviewer child T-6045, verified findings T-7491, fix-round reconcile T-7087, untrusted resolver text T-5724.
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
- 2026-11-29T18:56:32Z created
- 2026-11-29T23:28:35Z batched into T-8456
- 2026-12-01T03:52:06Z dropped: No defect: the close fields already come from the lane's trailers at land (_close_record, T-5496/T-6524); the cited train.py:5686-5711 is the land's sort, not a hand close (review). Decided 2026-11-30; reopen if the land should stop closing merged tasks.
## Follow-ups captured
