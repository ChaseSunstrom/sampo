---
id: T-9670
type: FIX
tier: L
status: blocked
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/serve.py, plugin/lib/sampo/train.py, plugin/tests/test_lanes.py, plugin/tests/test_train.py]
depends_on: [T-9678, T-9679]
source: discovered
created: 2026-12-01T20:54:37Z
updated: 2026-12-03T12:52:19Z
asked: derived
---
# Done is not landed: 45 tasks are status done while their kept branch adds code that never reached foreman/build (T-5148 panelmotion, T-5331 kalevala setups, T-6596 cards, T-8275 and T-7051 fix rounds), 33 more conflict
## Raw request
> Done is not landed: 45 tasks are status done while their kept branch adds code that never reached foreman/build (T-5148 panelmotion, T-5331 kalevala setups, T-6596 cards, T-8275 and T-7051 fix rounds), 33 more conflict
## Interpretation
A task is done only when its work is on the trunk. A run worker finishes T-N inside its lane (task finish commits on foreman/T-N), the task reads done, and a later sweep removes the lane keeping the branch 'not merged': no land ever takes a done task's lane, so the code is lost while the board says fixed. Found 2026-12-01: 80 done tasks have unmerged branches; git merge-tree against foreman/build shows 45 add content, 33 conflict, 1 no-op.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A done task's lane whose branch adds content to the trunk is never removed; the task returns to a landable state — verify with `python3 plugin/tests/run.py test_lanes -k DoneUnlanded`
- [ ] The repair sweep classifies kept branches of done tasks as no-op, adds or conflict and re-attaches the adds ones for the land — verify with `python3 plugin/tests/run.py test_lanes -k DoneUnlandedSweep`
- [ ] Run on the real project, the sweep lists T-5148 as adds and re-attaches it — verify with `./plugin/bin/sampo lane recover --all --dry`
## Non-goals
## Approach (options → choice → why)
Two parts. Stop it: lanes.remove (and every sweep that calls it) refuses to drop the lane of a done task whose branch adds content to the trunk; instead the task goes back to a landable state (lane kept, marked built) so the next land merges it through the gates. Repair it: one sweep (a lane recover or land --merged option) finds every done task whose kept foreman/T-N branch is not an ancestor of the trunk, classifies it with git merge-tree --write-tree (no-op: delete the branch and say so; adds: reopen, re-attach the branch as its lane, mark built for the land; conflict: reopen and recover with a resolver brief), and prints one line per task.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Failing tests for both parts on a fixture repo: a done task with a kept unmerged branch that adds a file  <- CURRENT
2. [ ] Guard lanes.remove and its sweep callers; reopen to a landable state
3. [ ] The repair sweep with the three classes, one line per task
4. [ ] Run the sweep on the real project and hand the re-attached lanes to the land
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-01T20:54:37Z created
- 2026-12-01T20:58:39Z set depends_on=['T-9678', 'T-9679']
- 2026-12-03T12:52:19Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
