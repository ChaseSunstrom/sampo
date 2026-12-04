---
id: T-5340
type: FIX
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-19T06:33:23Z
updated: 2026-11-26T01:49:39Z
inferred_deps: [T-3935]
inferred_why: T-3935: named in its request
review_freed: 2026-11-22T19:00:38Z
batched_in: T-6618
---
# The accept check's repo-shape classes miss three whole-repo scans a lane's own change breaks with no linked test naming them (test_core.LazyPatterns, test_hooks.StageClock, test_playbook_check.Repo): train 5 left out T-4951, T-3935 and T-4914 for them, a round each
## Raw request
> The accept check's repo-shape classes miss three whole-repo scans a lane's own change breaks with no linked test naming them (test_core.LazyPatterns, test_hooks.StageClock, test_playbook_check.Repo): train 5 left out T-4951, T-3935 and T-4914 for them, a round each
## Interpretation
Reading 1 (taken): the three classes scan every lib module, every note builder or every playbook, so no change-linked selection names them for a lane that adds one; REPO_SHAPE's dotted classes exist for exactly this (T-4563). Reading 2 (ruled out): make the train's base check smarter; the lane should be red before it is ever queued.
## Assumptions (confidence)
## Acceptance criteria
- [ ] core.REPO_SHAPE names test_core.LazyPatterns, test_hooks.StageClock and test_playbook_check.Repo, so the hold check runs them on every lane; a lane that adds a module-level re.compile to hooks.py, a note builder, or a playbook with no Use-when line is red at accept — verify with `python3 plugin/tests/run.py test_accept_shape test_core`
## Non-goals
## Approach (options → choice → why)
1) Add the three to REPO_SHAPE; likely outcome: each accept runs ~3 more classes (seconds); fails if: StageClock's hook run is slow under load. 2) Use what exists: the affected map could link hooks.py to test_core and test_hooks; likely outcome: they run whenever hooks.py changes; fails if: a playbook or another module adds the pattern. 3) Do less: a lint in the builder's report; fails if: builders skip it, as here. Choice: 1 (85%).
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing test: a lane fixture adding a module-level pattern to hooks.py is red at its hold run (the class is in the held set)  <- CURRENT
2. [ ] add the three classes to REPO_SHAPE; check the hold run's time stays bounded (LazyPatterns spawns one interpreter, StageClock one hook run, Repo one playbook scan)
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:33:23Z created
- 2026-11-19T06:33:38Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_accept_shape test_core`
- 2026-11-19T06:54:39Z blocked: lane brief refused: 23 finished lanes wait unmerged (cap 20); plan is ready (S, second plan skips S); it moves when train 7 lands
- 2026-11-22T19:00:50Z unblocked: blocked review: capacity is never a block (the reason read as capacity only, 100%)
- 2026-11-26T01:49:39Z batched into T-6618
## Follow-ups captured
