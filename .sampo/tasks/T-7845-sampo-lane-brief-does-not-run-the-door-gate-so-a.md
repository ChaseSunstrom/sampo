---
id: T-7845
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-29T03:12:21Z
updated: 2026-12-03T18:37:05Z
asked: derived
---
# Sampo lane brief does not run the door gate, so a builder is launched into a lane start…
## Raw request
> FIX: sampo lane brief does not run the door gate, so a builder is launched into a lane start refusal and returns with no work
## Interpretation
Reading 1 (chosen): sampo lane brief already reads the door gaps (doors.brief_gaps via lanes._door_gaps, T-4821) but only for a step that names the repo itself or a folder above it (d["root"]); every other local one-way step passes the brief and is left to doors.gate at the builder's first sampo focus, which snapshots it or PARKS the task (snapshot over the FM_DOOR_CAP size or file count, a FIFO or device, a path that is not a plain path, or an unnamed step in an ambiguous brief). A parked task is a builder launched into a lane start refusal that returns with no work; the brief must predict that park with a read-only dry run of the same snapshot checks and refuse first, naming the step and the reason. Reading 2 (ruled out): brief never calls the door gate at all - false, brief_gaps runs on every brief and tests/test_lanes.py already pins the root door (T-4821); and the plan-text half (missing Undo line, cold rival read) is T-7001 / T-8371, a different member. The home-config misclassification is T-7844, also separate.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A lane brief for a task with a one-way step whose paths exceed the snapshot cap (or hold a FIFO) and that the request does not name is refused with the step number and the reason before any builder brief is written, and focus refuses the same task — verify with `python3 plugin/tests/run.py test_lanes -k BriefRefusesUnsnapshottableDoor`
- [ ] A lane brief for a one-way step the gate can snapshot (small, plain path) still passes, writes no snapshot and leaves the task file byte identical until focus — verify with `python3 plugin/tests/run.py test_lanes -k BriefPassesSnapshottableDoor`
- [ ] The T-4821 door tests (root step door, root verify door, refused brief writes nothing) stay green — verify with `python3 plugin/tests/run.py test_lanes -k one_way_door`
## Non-goals
## Approach (options → choice → why)
Option 1: split doors._snapshot into a read-only pre-check (plain path, no FIFO or device, size under the cap, count under FILES) and the copy; brief_gaps calls the pre-check for each non-root local door that has no real Undo yet and adds door_gap for a step the gate would park (pre-check fails and the request does not name every path with one reading, the same _named/_ambiguous test gate uses); likely outcome: brief and focus agree on every local door, no snapshot written at brief time, one shared rule so they cannot drift. Option 2: use-what-exists: call doors.gate on a scratch copy of the brief inside brief and read its park result; likely outcome: exact agreement but gate writes snapshots, decisions and door_park events, so a refused brief would leave side effects (T-4821 pinned no writes at brief), and it costs a copy per brief. Option 3: do-less: leave brief as is and have the runner read the park from the builder's return; fails if the point is not launching a builder that cannot start, which is the whole request. Option 4: have brief simply refuse every local door without an Undo line; fails if it refuses steps focus snapshots fine (the common case), blocking briefs that would have worked. Choice 1 (80%): the shared pre-check gives brief the gate's exact answer with no write, and the T-4821 no-write test stays green.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write the failing tests first in plugin/tests/test_lanes.py: BriefRefusesUnsnapshottableDoor (set FM_DOOR_CAP small or make a FIFO under a temp path, step names it with `rm -rf PATH`, request does not name it; assert brief refuses naming the step, no audits/ID.builder.md written, and focus on the same task parks) and BriefPassesSnapshottableDoor (small path; brief passes, no door-snapshots folder, task file bytes unchanged); run both with -k and see the first red for the stated reason  <- CURRENT
2. [ ] In plugin/lib/sampo/doors.py factor the checks in _snapshot (plain path, _size special, cap and FILES) into a read-only function that returns the why-not or None, used by _snapshot itself and by brief_gaps; in brief_gaps add, for a non-root local door with no undo_ok, a door_gap when the pre-check fails and gate would park (not all _named in the raw request, or _ambiguous); keep classify local_only and the no-write rule
3. [ ] Make the lane brief refusal (lanes.py _plan_refusal path, line ~8212) print the reason next to the gap, so the lead sees why (over the cap, FIFO) and not only 'an Undo: line on step N'; check autofill (_autofill) cannot loop on the new gap
4. [ ] Run the three -k tests, then sampo check --affected; capture anything found beside it as its own task with sampo capture --source discovered
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes -k BriefRefusesUnsnapshottableDoor` → ✗ exit 1 · run.py: no test matches test_lanes with -k BriefRefusesUnsnapshottableDoor [ran] [world c30dcdb9a4] (2026-12-03T18:37:05Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k BriefPassesSnapshottableDoor` → ✗ exit 1 · run.py: no test matches test_lanes with -k BriefPassesSnapshottableDoor [ran] [world c30dcdb9a4] (2026-12-03T18:37:05Z)
## Log
- 2026-11-29T03:12:21Z created
## Follow-ups captured
