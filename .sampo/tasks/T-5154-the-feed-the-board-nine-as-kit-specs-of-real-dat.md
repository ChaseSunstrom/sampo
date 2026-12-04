---
id: T-5154
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/panelfeed.py, plugin/lib/fmpanelfeed.py, plugin/tests/test_panel_feed.py]
depends_on: [T-5152]
source: user
created: 2026-11-19T06:11:12Z
updated: 2026-11-26T01:51:13Z
parent: T-4327
big_key: k6
big_sig: 3676c2d7
harness_plan: big
batched_in: T-6780
---
# The feed: the Board nine as kit specs of real data
## Raw request
> Child k6 of T-4327 (The panel kit): The feed: the Board nine as kit specs of real data
## Interpretation
T-4327's Design, the interfaces this child touches:
- interface: real data: plugin/lib/sampo/panelfeed.py spec(snapshot) maps the live snapshot (board.collect parts and live.py parts) to a kit spec, one panel per mechanism, every string through the redaction board.py uses, each item keeping its project tag for m2 All mode
## Assumptions (confidence)
## Acceptance criteria
- [ ] panelfeed.spec(snapshot) maps lanes, train, cpu, loop, library, models, sampo, state and tests to cluster, funnel, load, brief, globe, arch, terminal, filetree and tiles panels that pass check_spec for an empty, a typical and a huge snapshot; an empty part is a panel with empty words saying what it waits for, an over-long part keeps the newest and says how many more in its foot, no home path or private term survives, and each item keeps its project tag — verify with `python3 plugin/tests/run.py test_panel_feed`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests over three fixture snapshots, then one mapping function per part in panelfeed.py through the board.py redaction  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:11:12Z created
- 2026-11-26T01:51:13Z batched into T-6780
## Follow-ups captured
