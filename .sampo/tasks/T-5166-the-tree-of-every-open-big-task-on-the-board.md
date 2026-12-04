---
id: T-5166
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/panelfeed.py, plugin/tests/test_panel_feed.py, plugin/tests/test_boardspecs_work.py]
depends_on: [T-5164, T-5027]
source: user
created: 2026-11-19T06:11:25Z
updated: 2026-11-26T01:51:13Z
parent: T-4328
big_key: bigs
big_sig: f5e47dd3
harness_plan: big
batched_in: T-6780
---
# The tree of every open big task on the Board
## Raw request
> Child bigs of T-4328 (The live page and the Board): The tree of every open big task on the Board
## Interpretation
T-4328's Design, the interfaces this child touches:
- note: review 2026-11-18: the panel kit milestone T-4327 (which this one depends on) already maps the Board nine (its child k6: lanes, train, cpu, loop, library, models, sampo, state, tests) and Sessions, Asks, Ship and CI, Usage, Guard and the big-task tree (its child k7) to kit panels in plugin/lib/sampo/panelfeed.py, and says m2 mounts panelfeed.spec, never a copy; so this plan writes no specs of its own for those panels and takes the kinds T-4327 chose (the machine, flow and people children and the Lanes and Merge train half of work were dropped as duplicates of T-4327 k6 and k7)
## Assumptions (confidence)
## Acceptance criteria
- [ ] from empty, typical and oversized snapshots (14 big tasks, 40 children each) the Big tasks entry of boardkit.panels draws a lane per open XL, HUGE and GIANT task with done of total, its wave and a mark per child in its state, keeps the newest and counts the rest, tags each by project in All mode, and an empty snapshot draws its reason; the feed tests stay green — verify with `python3 plugin/tests/run.py test_boardspecs_work test_panel_feed`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests over board.bigs fixtures in the T-5027 shape; the panelfeed big-task mapping widened from one tree to every open big task, test_panel_feed updated to match  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:11:25Z created
- 2026-11-19T06:18:52Z set depends_on=['T-5164', 'T-5027']
- 2026-11-26T01:51:13Z batched into T-6780
## Follow-ups captured
