---
id: T-5440
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-21T18:40:50Z
updated: 2026-11-30T02:25:27Z
done_in: T-6710
---
# Lane cargo folders and the train gate live under Sampo's state cache on the root disk…
## Raw request
> Lane cargo folders and the train gate live under Sampo's state cache on the root disk (kith: gate 36 GB plus lanes 38 GB on a 912 GB root at 100%, 0 bytes free mid-task, T-1247) while the user's second disk /models has 134 GB free; give the cargo-lanes root a setting (one path per project or host) so builds can go to another disk, since a symlinked folder is refused (lanes.py:4879)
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
- 2026-11-21T18:40:50Z created
- 2026-11-26T01:50:37Z batched into T-6710
- 2026-11-30T02:25:27Z done in T-6710 (batch)
## Follow-ups captured
