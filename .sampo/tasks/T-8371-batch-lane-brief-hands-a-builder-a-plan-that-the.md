---
id: T-8371
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/doors.py, plugin/lib/fmguard.py, plugin/tests/test_lanes.py, plugin/tests/test_lane_guard_agent.py, plugin/tests/test_planning.py]
depends_on: []
source: discovered
created: 2026-11-29T23:26:56Z
updated: 2026-12-01T03:27:56Z
asked: derived
batch: [T-7001, T-7118, T-7844, T-7876, T-8105, T-8106, T-8138, T-8190]
inferred_deps: [T-6357, T-6707]
inferred_why: T-6357: named in its request; T-6707: named in its request
---
# Batch: Lane brief hands a builder a plan that …; The Edit hook finds a lane's task by br…; The door classifier marks a …
## Raw request
> T-7001: lane brief hands a builder a plan that focus then refuses: T-6707 was briefed (sampo lane brief passed) but the builder's sampo focus refused it for a one-way door on step 5 (missing cold rival read + Undo line), wasting a builder launch. lane brief must run the same plan_gaps focus runs (cli._focus_refusal) and refuse first
> T-7118: FIX: the Edit hook finds a lane's task by branch name, so an fm-resolver in its own worktree branch (resolve/T-ID) is refused every edit ('no active task in lane'); a resolver branch should map to the lane's task, or resolvers can never resolve a conflict (seen on T-7053, 2026-11-26)
> T-7844: FIX: the door classifier marks a plan step one-way when its text only names a home config path (a step that writes to a temp dir was refused at lane start for a missing Undo line)
> T-7876: FIX: lane resume and lane recover refuse runner-started lanes with no builder meta, and lane brief refuses L tasks, so a stuck L lane has no verb that restarts it. Allow L in brief/resume and rebuild the meta from the task.
> T-8105: FIX: lane brief, resume and recover refuse in a circle for a blocked lane with no recorded builder process (T-6357: brief says resume first, resume says builder not known stopped (no process recorded), recover says no lane to recover, brief starts a builder); a lane whose worktree no process uses and whose builder has no recorded process should resume without --force
> T-8106: FIX: a lane whose worktree vanished (Claude Code deletes an Agent builder's clean worktree when it stops, e.g. after git merge --abort) shows [missing] while its task stays active; recover refuses (no lane to recover (active)) and only lane rm + lane brief works: recover should rebuild the brief from the kept branch
> T-8138: FIX: fm lane fixes ID refuses a lane with no builder agent on record and points at fm lane resume, which refuses a capped lane too: a dead-end loop. fixes should print the findings brief for a new fm-fixer (adopt branch foreman/ID) when no builder is on record
> T-8190: FIX: a fixer or resolver launched in a fresh worktree on a lane-held task fails at its first edit (no active task; focus refused because the builder's lane holds it). The agent should see that at its first step and return the fm lane recover / fm lane fixes line in one call, instead of reading for 20 calls (70k tokens, no edit, 2026-11-29); the launch line should also refuse while a lane pilot holds the lane
## Interpretation
Reading 1: do T-7001, T-7118, T-7844, T-7876, T-8105, T-8106, T-8138, T-8190 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8371. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-7001: a plan that sampo lane brief passes is one that focus accepts: a step with a cold rival read and Undo line is not refused by focus after brief — verify with `python3 plugin/tests/run.py test_lanes -k BriefPlanPassesFocus`
- [ ] T-7118: an fm-resolver branch resolve/T-ID maps to the lane's task, so its first edit is not refused with no active task — verify with `python3 plugin/tests/run.py test_lane_guard_agent -k ResolverBranchMapsToTask`
- [ ] T-7844: a plan step that names only a home config path, and writes a temp dir, is not classified one-way and needs no Undo line — verify with `python3 plugin/tests/run.py test_planning -k DoorTempDirNotHome`
- [ ] T-7876: lane resume and lane brief accept an L-tier task and rebuild the builder meta from the task for a runner-started lane — verify with `python3 plugin/tests/run.py test_lanes -k ResumeAllowsL`
- [ ] T-8105: lane brief, resume and recover do not refuse in a circle for a blocked lane with no recorded builder process: one of them restarts it — verify with `python3 plugin/tests/run.py test_lanes -k BlockedLaneNoProcessCircle`
- [ ] T-8106: a lane whose worktree vanished is recoverable by lane recover while its task stays active — verify with `python3 plugin/tests/run.py test_lanes -k VanishedWorktreeRecover`
- [ ] T-8138: fm lane fixes on a lane with no builder agent prints the findings brief for a new fm-fixer instead of pointing at resume — verify with `python3 plugin/tests/run.py test_lanes -k FixesLaneNoBuilder`
- [ ] T-8190: a fixer or resolver in a fresh worktree on a lane-held task sees at its first step that the lane holds it, and is told to return the fm lane command — verify with `python3 plugin/tests/run.py test_lane_guard_agent -k FreshWorktreeFixerSeesLaneHeld`
## Non-goals
## Approach (options → choice → why)
Batch of eight FIX members on the lane verbs and guards (brief, resume, recover, fixes), the door classifier and the Edit hook. Members: T-7001, T-7118, T-7844, T-7876, T-8105, T-8106, T-8138, T-8190. The brief names a lane's task and its branch, so the code path is the lane state, not one verb. One plan, one commit; each member keeps its own criterion and its own failing test first. 1. Fix each member where it sits: the door classifier in plugin/lib/sampo/doors.py (classify, line 205: a step that only names a home config path is not one-way); the lane brief's plan check against focus's door check (lanes.py brief_ready, line 6346); resume's L-tier and no-builder-meta path (lanes.py resume, line 3481) and the recover refusal (lanes.py:2571, 'has no lane to recover'); the fixes verb (lanes.py fixes, line 2764) so a lane with no builder agent prints the findings brief instead of pointing at resume; the Edit hook's no-active-task refusal (plugin/lib/fmguard.py:541, with its ctx.lane set at fmguard.py:205) so a resolver or fixer branch maps to the lane's task. fails if: a fix changes which plans focus accepts without the brief and focus agreeing. 2. One shared lane lookup for the brief, resume, recover and fixes verbs. fails if: the shared lookup turns a refused lane into an accepted one for a lane whose builder is still alive. 3. Reuse the existing checks: extend resume_cause and the stopped-lane logic in lanes.py rather than adding a second recovery path; keep the door rule in doors.py and fix its one line. Add one -k test per member. Likely outcome: each member is 5 to 30 lines. fails if: a stopped lane's fix rebuilds the builder meta from the task while a real builder still holds the lane. 4. Do less: fix only the loops that leave a lane with no verb to restart it (T-7876, T-8105, T-8106) and defer the door, branch-map and fixes-wording findings to follow-up tasks. Likely outcome: a smaller diff, but five members stay open and the batch no longer closes its own raw request. Choice 3 (66%): each fix sits at its named line and reuses the one resume and stopped-lane logic, so no second recovery path appears, and one plan read and one gate run cover the batch. Option 2 is ruled out because a shared lookup could accept a live builder's lane; option 4 leaves real findings open.
## Risks and rollback
Blast radius: lanes.py is the lane core (resume, recover and fixes run for every lane and every builder return); a wrong refusal or acceptance can strand a live builder or let a second builder take its lane. doors.py decides one-way steps for every focus call, so a looser rule lets a risky step pass without its Undo line. fmguard.py is the edit guard: a wrong branch map can let a builder edit a task it does not hold. Rollback: revert the batch merge commit; no state migration.
## Execution prompt
## Steps
1. [ ] For each of the eight members, read the cited code and say live or stale in the brief; for each live finding, write its failing test first in its -k test module and run it; all must fail for the stated reason.  <- CURRENT
2. [ ] T-7844: fix the one-way rule in plugin/lib/sampo/doors.py (classify, line 205) so a home config path alone does not make a step one-way; run its -k test in plugin/tests/test_planning.py.
3. [ ] T-7001: make lanes.py brief_ready (line 6346) apply the same door check as focus; run its -k test in plugin/tests/test_lanes.py.
4. [ ] T-7876, T-8105, T-8106, T-8138: fix resume (lanes.py:3481), the recover refusal (lanes.py:2571) and the fixes verb (lanes.py:2764) so each lane has a verb that restarts it; run each -k test in plugin/tests/test_lanes.py.
5. [ ] T-7118 and T-8190: map a resolver branch to its lane's task in the Edit hook (plugin/lib/fmguard.py:541, ctx.lane at 205) and show the lane-held message at the first step; run each -k test in plugin/tests/test_lane_guard_agent.py.
6. [ ] Full gates and one review run once at close, not per step.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:26:56Z created
- 2026-12-01T03:27:56Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/doors.py', 'plugin/lib/fmguard.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_lane_guard_agent.py', 'plugin/tests/test_planning.py']
## Follow-ups captured
