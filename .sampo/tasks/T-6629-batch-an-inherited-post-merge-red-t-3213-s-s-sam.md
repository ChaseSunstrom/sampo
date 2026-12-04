---
id: T-6629
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/tests/test_drive_during_train.py, plugin/tests/test_lanes.py]
depends_on: []
source: discovered
created: 2026-11-26T01:49:48Z
updated: 2026-12-02T18:54:08Z
asked: derived
batch: [T-3221, T-3641, T-3797, T-3798, T-4481, T-6435]
inferred_deps: [T-5501]
inferred_why: T-5501: named in its request
---
# Batch: An inherited post-merge red (T-3213's s…; Sampo task finish closed-path doesn't c…; Drive keeps naming the next …
## Raw request
> T-3221: an inherited post-merge red (T-3213's state) shows nowhere: sampo next and the board should name it with its classes until the merge that owns the red is reverted or fixed
> T-3641: FIX: sampo task finish closed-path doesn't check the post-merge verify: a lane whose merge the verify reverted (T-3577, 2026-11-07 03:46, postmerge state reverted) was being closed as done by the merge runner's close step (stopped by hand). task finish (and lane land/close paths) should refuse while the task's latest merge record is reverted, naming the revert sha
> T-3797: FIX: drive keeps naming the next task to start while the load gate refuses every new lane (2026-11-07 18:40, load 30-58 from a merge batch): each push either blocks a task that isn't blocked or sends the session round in circles. When lane new would refuse on load, drive should say so once with the load and the bar, offer the work that needs no lane (sharpen queued plans, ground research, review finished lanes' screenshots), and resume pushing starts when load falls under the bar
> T-3798: Capability miss can't be closed when the probe itself was the point: a command that checked a sibling project's venv for a module (and ended in a failing ls) logged capability_miss 'cryptography'; the fix was a new venv for this project, but miss.py's fix_paired only counts when the module is importable in Sampo's own python3, and the exact probe can never pass, so finish refuses a done task. Check presence with the project's interpreter (or the fixing command's), and let a passing run that imports the module close it
> T-4481: sampo code near its clock: the model is told to finish and answers each remaining step with done 'not done, time ran out'; the harness accepts each as 'step finished' with no file changed for that step, runs the keep check per step and then three fix rounds on a verify that cannot pass. It should stop at the first such step as out of time, with the steps left named (exam cascade3 file-sharing: steps 4-10 'finished' in 30 seconds)
> T-6435: FIX: Haiku run workers exit 0 with the task still active (T-5105, T-5501): the lane is kept for hand recovery. The runner should resume that worker once on Sonnet with the lane's own state, and file the stop reason (turn cap, context, gave up) on the task. Done when: an unfinished exit-0 lane is retried once on Sonnet automatically and its stop reason is logged.
## Interpretation
Reading 1: do T-3221, T-3641, T-3797, T-3798, T-4481, T-6435 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6629. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3221: An inherited post-merge red (T-3213's state) shows nowhere: sampo next and the board… works
- [ ] T-3641: Sampo task finish closed-path doesn't check the post-merge verify: a lane whose merge… works
- [ ] T-3797: Drive keeps naming the next task to start while the load gate refuses every new lane… works
- [ ] T-3798: Capability miss can't be closed when the probe itself was the point: a command that… works
- [ ] T-4481: Sampo code near its clock: the model is told to finish and answers each remaining step… works
- [ ] T-6435: Haiku run workers exit 0 with the task still active (T-5105, T-5501): the lane is kept… works
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-3221: An inherited post-merge red (T-3213's state) shows nowhere: sampo next and the board…  <- CURRENT
2. [ ] T-3641: Sampo task finish closed-path doesn't check the post-merge verify: a lane whose merge…
3. [ ] T-3797: Drive keeps naming the next task to start while the load gate refuses every new lane…
4. [ ] T-3798: Capability miss can't be closed when the probe itself was the point: a command that…
5. [ ] T-4481: Sampo code near its clock: the model is told to finish and answers each remaining step…
6. [ ] T-6435: Haiku run workers exit 0 with the task still active (T-5105, T-5501): the lane is kept…
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:49:48Z created
- 2026-12-01T03:23:48Z set scope=['plugin/lib/sampo/core.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_drive_during_train.py', 'plugin/tests/test_lanes.py']
## Follow-ups captured
- [ ] FIX: pause off under a moved state (core.py pause off path, ~line 1984) swallows the missing real-state PANIC and logs pause_off while the real pause still holds: say your pause still holds, or refuse (f-3066fa36 discovered)
- [ ] FIX: FIX: fm next's 'N commit(s) main lacks' (ship_waiting, core.py) counts ship's first-parent steps (111 in the T-6948 fixture) while ship --check lists every lacking commit (161): count the same set (cache its per-merge rev-list on the hook … (f-fc9f9340 discovered) — whole text: audits/T-6629.finding-fc9f9340.md
