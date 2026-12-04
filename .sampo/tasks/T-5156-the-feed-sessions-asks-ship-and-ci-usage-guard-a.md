---
id: T-5156
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/panelfeed.py, plugin/tests/test_panel_feed.py]
depends_on: [T-5154, T-3731, T-5027]
source: user
created: 2026-11-19T06:11:12Z
updated: 2026-11-26T01:51:13Z
parent: T-4327
big_key: k7
big_sig: 639bc4d0
harness_plan: big
batched_in: T-6780
---
# The feed: sessions, asks, ship and CI, usage, guard and the big-task tree
## Raw request
> Child k7 of T-4327 (The panel kit): The feed: sessions, asks, ship and CI, usage, guard and the big-task tree
## Interpretation
T-4327's Design, the interfaces this child touches:
- interface: real data: plugin/lib/sampo/panelfeed.py spec(snapshot) maps the live snapshot (board.collect parts and live.py parts) to a kit spec, one panel per mechanism, every string through the redaction board.py uses, each item keeping its project tag for m2 All mode
## Assumptions (confidence)
## Acceptance criteria
- [ ] the SESSIONS, ASKS, SHIP and CI, USAGE and GUARD parts (T-3731) and the big-task tree (board.bigs, T-5027) map to orbit, river, lanes, tanks, gate and lanes panels that pass check_spec when present, empty and over-long — verify with `python3 plugin/tests/run.py test_panel_feed`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests with the T-3731 and T-5027 part shapes, then their mapping functions in panelfeed.py  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:11:12Z created
- 2026-11-19T06:18:45Z set depends_on=['T-5154', 'T-3731', 'T-5027']
- 2026-11-26T01:51:13Z batched into T-6780
## Follow-ups captured
