---
id: T-6341
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: [T-6299]
source: discovered
created: 2026-11-25T09:03:10Z
updated: 2026-11-28T06:55:30Z
asked: derived
done_in: T-6686
---
# Scope map reads on the hook path: core._map_links json.loads map.json with no size cap, and in_scope cannot tell a map from another HEAD after a branch switch (a stale map allows or refuses a test edit until the map is rebuilt)
## Raw request
> Scope map reads on the hook path: core._map_links json.loads map.json with no size cap, and in_scope cannot tell a map from another HEAD after a branch switch (a stale map allows or refuses a test edit until the map is rebuilt)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] an oversized map.json yields no links (scope globs decide), and a map stamped with another HEAD is not used for links — verify with `python3 plugin/tests/run.py test_core -k MapLinksBounded`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test-first: MapLinksBounded red on trunk  <- CURRENT
2. [ ] size cap before json.load; compare the map's recorded HEAD with .git/HEAD read as a file (no git subprocess on the hook path)
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-25T09:03:10Z created
- 2026-11-25T09:03:14Z set depends_on=['T-6299']
- 2026-11-25T09:12:50Z also from T-6299's last review (LOW): _map_links says a stale or other-VERSION map is rebuilt but never calls map.load, so map links vanish after a VERSION bump until another command rebuilds it; it derives map.json from b.path, wrong for an archived brief; catches no RecursionError; its per-process cache never hits across hook processes
- 2026-11-26T01:50:25Z batched into T-6686
- 2026-11-28T06:55:30Z done in T-6686 (batch)
## Follow-ups captured
