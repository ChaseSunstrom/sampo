---
id: T-3941
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-08T16:48:39Z
updated: 2026-12-02T02:52:56Z
done_in: T-6620
---
# A whole-file lease on cli.py (641 KB, every verb's registration) makes other lanes take…
## Raw request
> A whole-file lease on cli.py (641 KB, every verb's registration) makes other lanes take it with --warn and an ANDON (T-3931 vs T-3921, 2026-11-08); lease the touched function or hunk range for hub files, so a 3-line add_argument next to another lane's change isn't a standoff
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
- 2026-11-08T16:48:39Z created
- 2026-11-25T16:09:24Z steer 2026-11-25: now a measured lane bottleneck (see T-6433); pull into T-6433's batch.
- 2026-11-26T01:49:41Z batched into T-6620
- 2026-12-02T02:52:56Z done in T-6620 (batch)
## Follow-ups captured
