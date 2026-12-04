---
id: T-9671
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T20:56:23Z
updated: 2026-12-03T18:00:45Z
asked: derived
---
# Runner's merged check reads only trunk's last 2000 subjects: a merge older than that…
## Raw request
> Runner's merged check reads only trunk's last 2000 subjects: a merge older than that window reads as unmerged and the runner heads the task again (edge review, T-9304)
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
- 2026-12-01T20:56:23Z created
- 2026-12-03T18:00:45Z dropped: done on trunk: lanes.py _merged_among(strict=True) reads the whole history via _trunk_merges (lanes.py:6509-6511), used by the runner/serve queue check (serve.py:574) and lanes.remove (lanes.py:11995); landed by Merge T-9304 (c1f26bf52c)
## Follow-ups captured
