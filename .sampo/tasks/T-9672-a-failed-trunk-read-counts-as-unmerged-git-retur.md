---
id: T-9672
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T20:56:35Z
updated: 2026-12-03T18:00:49Z
asked: derived
---
# A failed trunk read counts as unmerged: _git returns empty on timeout (core.py:10834),…
## Raw request
> A failed trunk read counts as unmerged: _git returns empty on timeout (core.py:10834), so lanes.remove leaves a merged task planned and the runner heads it (edge review, T-9304)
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
- 2026-12-01T20:56:35Z created
- 2026-12-03T18:00:49Z dropped: done on trunk: _trunk_merges raises PolicyError when git cannot read trunk (lanes.py:6478-6491), lanes.remove reads trunk before changing anything (lanes.py:11995); test_recover.py:1052 covers the unreadable-trunk refusal; Merge T-9304 (c1f26bf52c)
## Follow-ups captured
