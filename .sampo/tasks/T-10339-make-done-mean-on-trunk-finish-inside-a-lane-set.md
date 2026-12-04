---
id: T-10339
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T12:43:09Z
updated: 2026-12-03T15:37:42Z
asked: derived
---
# Make 'done' mean on trunk: finish inside a lane sets a built status, the land sets done, and sampo next shows N done but not on trunk (builds on T-9670, T-9678, T-9679)
## Raw request
> Make 'done' mean on trunk: finish inside a lane sets a built status, the land sets done, and sampo next shows N done but not on trunk (builds on T-9670, T-9678, T-9679)
## Interpretation
Reading 1 (chosen): a lane close (task finish inside a lane) should leave the task in a new built status; only the land that merges the lane to the trunk sets done; sampo next shows a count of done tasks not on the trunk plus a weekly done_not_landed counter. Reading 2 (ruled out): only fix lanes.remove and the sweep for done tasks, because T-9670, T-9678 and T-9679 already cover that and the board would still say done for unmerged work.
## Assumptions (confidence)
## Acceptance criteria
- [ ] finish run inside a lane leaves the task status built and the land of that lane sets it done — verify with `python3 plugin/tests/run.py test_task_verbs_in_lane -k BuiltThenDone`
- [ ] sampo next shows 'N done but not on trunk' counting done tasks whose branch adds content the trunk lacks, with a weekly done_not_landed counter — verify with `python3 plugin/tests/run.py test_task_verbs_in_lane -k DoneNotLandedMetric`
## Non-goals
## Approach (options → choice → why)
Option 1: add a built status to the lifecycle table in core.py, finish in a lane sets built, the land sets done, next counts done tasks whose branch is not an ancestor of the trunk; likely outcome: the board stops saying fixed for unmerged code. Option 2: use-what-exists: keep status done and add a landed flag set by the land, count done without the flag; likely outcome: smaller change but every reader of status done still treats unmerged work as finished. Option 3: do-less: only add the next line counting done tasks with unmerged branches via git, no status change; fails if: it reports the gap but does not prevent done from meaning not landed. Option 4: make finish refuse inside a lane until the land runs; fails if: the lane worker cannot close its own task, blocking the close-in-lane flow and the evidence gates. Choice 1 (70%): the built status makes done mean on trunk by construction, and the metric makes any leak visible; keep the status additive so non-lane closes still go straight to done.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Failing tests BuiltThenDone and DoneNotLandedMetric on a fixture lane (finish in lane reads built, land reads done, next line counts the gap)  <- CURRENT
2. [ ] Add the built status to core.py (OPEN, TRANSITIONS), make task finish in a lane set built, make the land set done (cli.py, lanes.py)
3. [ ] Add the weekly done_not_landed counter and the 'N done but not on trunk' line to sampo next, then run the affected gates
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_task_verbs_in_lane -k BuiltThenDone` → ✗ exit 1 · run.py: no test matches test_task_verbs_in_lane with -k BuiltThenDone [ran] [world c30dcdb9a4] (2026-12-03T15:37:42Z)
- (ac 2) `python3 plugin/tests/run.py test_task_verbs_in_lane -k DoneNotLandedMetric` → ✗ exit 1 · run.py: no test matches test_task_verbs_in_lane with -k DoneNotLandedMetric [ran] [world c30dcdb9a4] (2026-12-03T15:37:42Z)
## Log
- 2026-12-03T12:43:09Z created
## Follow-ups captured
