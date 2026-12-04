---
id: T-9706
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T22:17:13Z
updated: 2026-12-03T18:44:11Z
asked: derived
---
# The train's merge lease check honours a lease held by a task that is already done: 16:40…
## Raw request
> the train's merge lease check honours a lease held by a task that is already done: 16:40 2026-11-29 a whole land stopped with 0 of 37 lanes landed because one lane touched train.py::_run under T-5934's lease (session 8278119b) though T-5934 was done; train merge1 should ignore leases whose task is done or whose session has ended, as the Edit hook does after T-7912
> (a follow-up captured on T-5955)
## Interpretation
Reading 1 (chosen): lanes._lease_clashes, the one test both lanes.merge and train._lease_clashed make, counts a lease held by a task whose brief is already done or dropped, so one stale lease (T-5934's on train.py::_run) left a lane out and, at 16:40 2026-11-29, stopped a whole land with 0 of 37 landed; it must skip leases whose task is finished. Reading 2 (ruled out): also skip any lease whose session has ended (bus._gone / not in bus.live()): lanes of one lead share its session id and a builder lane's process record is not the lease's liveness, so an active task's lease with no live session record would be dropped while its lane is still being built; the done-task test is exact and safe, so session end stays as is because a lease also expires on its own until time. Reading 3 (ruled out): change the Edit hook (bus.conflict): it is a different path and the request names the train's merge check.
## Assumptions (confidence)
## Acceptance criteria
- [ ] lanes._lease_clashes ignores a lease held by a done or dropped task, still returns one held by an active task, and lanes._lease_held reads the same answer — verify with `python3 -I -m pytest plugin/tests/test_lanes.py -q -k done_task_lease`
## Non-goals
## Approach (options → choice → why)
Option 1: in lanes._lease_clashes, build the set of finished task ids once per call from bus._briefs_now(p) (status done or dropped) and skip a lease whose task is in it; likely outcome: both the merge and the train check ignore a done task's lease, one memoised brief read per call, no new state. Option 2: use-what-exists: drop done tasks' leases when a task is finished (a release in task finish / done): likely outcome: fixes new finishes only, leaves existing stale leases and any path that sets done without that call, so the train still stops; fails if a lease outlives its task by any other route. Option 3: do-less: only lower LEASE_S so stale leases expire sooner: fails if a lease is renewed or an hour long, the land still stops on it, and a live builder loses protection. Option 4: add a gate in train._lease_clashed only, not lanes: fails if lanes.merge and _lease_held (T-10000) keep honouring the done lease, so the train and the merge disagree. Choice 1 (80%): one place, the shared test, reads the brief status that is the truth for done, safe, fails closed to the current behaviour when a brief cannot be read.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write the failing test in plugin/tests/test_lanes.py beside T-10000's lease test: a lease taken for a task whose brief is done does not clash a lane changing that file or symbol, a lease for an active task still does, and an unknown or unreadable task id still clashes (fail closed)  <- CURRENT
2. [ ] In plugin/lib/sampo/lanes.py _lease_clashes skip a lease whose task id is a finished brief (done or dropped) via bus._briefs_now(p), built once per call, with a comment citing T-9706
3. [ ] Run test_lanes -k lease, test_lane_train LeaseClashSkip and the shape-trunk lease tests, plus test_leases, and note the one-line changelog entry
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 -I -m pytest plugin/tests/test_lanes.py -q -k done_task_lease` → ✗ exit 1 · /usr/bin/python3: No module named pytest [ran] [world c30dcdb9a4] (2026-12-03T18:44:11Z)
## Log
- 2026-12-01T22:17:13Z created
## Follow-ups captured
