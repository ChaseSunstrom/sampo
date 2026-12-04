---
id: T-10575
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T19:10:23Z
updated: 2026-12-03T19:10:54Z
asked: derived
---
# Surface gate reads the task's own diff, not scope and attributed edits (T-8614 part 3)
## Raw request
> Surface gate reads the task's own diff, not scope and attributed edits (T-8614 part 3)
## Interpretation
Reading 1 (chosen): the surface gate (concerns._paths_gap) takes the user-facing files from the task's own diff when it has a lane, so a lane that touches no user-facing path is not asked for a surface run. Reading 2 (ruled out): remove the gate for lanes, because a lane that does change user-facing paths must still show a real surface run.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a lane whose own diff touches no user-facing path is not refused by the surface gate, and one whose diff touches one with no surface run still is — verify with `python3 plugin/tests/run.py test_concerns -k t8614_surface`
## Non-goals
## Approach (options → choice → why)
Option 1: user_facing(p, b) reads the lane's diff against its base when a lane exists, scope and attributed edits otherwise; likely outcome: 124 refusals on 29 tasks drop to the real ones. Option 2: use-what-exists: reuse the lane diff helper lanes.py already has for review depth; likely outcome: folded into option 1. Option 3: do-less: widen the waiver text; fails if every task still needs a hand waiver. Option 4: narrow the user-visible path regex only; fails if scope still names paths the diff never touched. Choice 1 (80%).
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write failing test t8614_surface and a negative test  <- CURRENT
2. [ ] concerns.py _paths_gap and user_facing: take files from the task's own diff when a lane exists
3. [ ] Run test_concerns and test_cli
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:10:23Z created
## Follow-ups captured
