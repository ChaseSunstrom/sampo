---
id: T-9937
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T06:51:00Z
updated: 2026-12-03T17:44:14Z
asked: derived
---
# test_hooks ScopeCoversOwnTests red on main: its map.json has no head/root stamp, so…
## Raw request
> test_hooks ScopeCoversOwnTests red on main: its map.json has no head/root stamp, so T-6341's _map_links returns None and the map link is ignored; stamp head and root in the test (plugin/tests/test_hooks.py test_a_test_the_repo_map_links...)
> (a follow-up captured on T-6845)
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
- 2026-12-02T06:51:00Z created
- 2026-12-03T17:44:14Z dropped: done on trunk: test_hooks.ScopeCoversOwnTests stamps map.json with head and root (test_hooks.py ~3163); class passes alone, 2 tests OK
## Follow-ups captured
