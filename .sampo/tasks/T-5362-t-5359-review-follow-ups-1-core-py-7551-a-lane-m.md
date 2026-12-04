---
id: T-5362
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-19T13:36:49Z
updated: 2026-11-29T17:05:54Z
done_in: T-6659
---
# T-5359 review follow-ups: (1) core.py ~7551: a lane missing from git worktree list gets…
## Raw request
> T-5359 review follow-ups: (1) core.py ~7551: a lane missing from git worktree list gets no sha, so reviewed_tip never counts for it; set f['sha'] from git -C path rev-parse HEAD there, with a test. (2) test_accept_check: add a refused-accept case that trips _accept_gaps (sensitive diff, no adversary lens), not only _audit_rows. (3) finished_lanes' 60 s cache key misses the tip, so a commit after an accept can look reviewed until the cache expires; key it on the tip or reviewed_tip. (4) The builder noticed a same-second accepted_at race. (5) train.py ~2282: the held lines print once per sort, so held workflow lanes repeat noise
> (a follow-up captured on T-4980)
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
- 2026-11-19T13:36:49Z created
- 2026-11-26T01:50:10Z batched into T-6659
- 2026-11-29T17:05:54Z done in T-6659 (batch)
## Follow-ups captured
