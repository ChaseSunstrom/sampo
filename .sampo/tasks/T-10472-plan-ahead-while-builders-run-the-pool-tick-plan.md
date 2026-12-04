---
id: T-10472
type: PERFORMANCE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T16:59:31Z
updated: 2026-12-03T16:59:55Z
asked: derived
---
# Plan ahead while builders run: the pool tick plans the next queued tasks when every slot is busy, stamped with the trunk tip
## Raw request
> Plan ahead while builders run: the pool tick plans the next queued tasks when every slot is busy, stamped with the trunk tip
## Interpretation
Reading 1 (chosen): when every runner slot is busy, a pool tick plans the next two queued unplanned tasks ahead (capped per tick and per run), stamps each plan with the trunk tip it read, and later marks a plan for refresh only when trunk moved over files in its scope. Reading 2 (ruled out): lift the room > 0 gate on _plan_backlog wholesale, because that plans up to PLAN_MANY_MAX tasks on every busy tick with no budget and no tip key, and T-9204 (planning workers in idle slots) already covers the idle-slot case, so this task is only the busy-slot path.
## Assumptions (confidence)
## Acceptance criteria
- [ ] With every slot busy and three queued unplanned tasks, one tick fills two plans, stamps plan_main_tip on each, fills none past the call cap, and a scope-touching trunk move marks plan_refresh while a scope-missing one only restamps — verify with `python3 plugin/tests/run.py test_serve -k PlanAheadTick`
## Non-goals
## Approach (options → choice → why)
Option 1: new _plan_ahead in serve.py that reuses _plan_group and plan_heads with a small cap (PLAN_AHEAD_MAX 2 per tick, PLAN_AHEAD_CALLS per run), stamps plan_main_tip through _mutate_waiting, called from the pool tick when room is 0; likely outcome: a freed slot starts on an already planned task, the cost is one bounded Haiku call per tick at most. Option 2: use-what-exists: call _plan_backlog unchanged when room is 0; likely outcome: works but plans up to 8 tasks per tick with no cap and no tip, so repeated ticks spend calls on plans a trunk move voids. Option 3: do-less: only stamp the tip in the existing idle-slot path; fails if a busy pool never has an idle slot, so nothing is planned ahead and the wait on a plan stays. Option 4: reuse tidy.stale_plans mtimes instead of a tip stamp; fails if a trunk move changes scope files without moving mtimes in the main checkout (fast-forward timing), the exact case the stamp must catch. Choice 1 (80%): bounded, reuses the tested group and plan code, and the tip diff against scope avoids refreshing plans trunk did not touch.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write red tests PlanAheadTick in plugin/tests/test_serve.py: busy slots plan two of three queued tasks and stamp plan_main_tip; the per-run call cap stops a further fill; a trunk move touching scope marks plan_refresh, one missing scope only restamps  <- CURRENT
2. [ ] Add _plan_ahead in plugin/lib/sampo/serve.py with PLAN_AHEAD_MAX and PLAN_AHEAD_CALLS, reusing _plan_group and plan_heads, stamping plan_main_tip; call it from the pool tick when room is 0, never while draining and never ahead of a resume
3. [ ] Add the refresh check (git diff --name-only from the stamped tip to the current trunk tip against the plan scope, restamp when disjoint) and run test_serve, test_run_slots and sampo check --affected
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_serve -k PlanAheadTick` → ✗ exit 1 · run.py: no test matches test_serve with -k PlanAheadTick [ran] [world c30dcdb9a4] (2026-12-03T16:59:55Z)
## Log
- 2026-12-03T16:59:31Z created
## Follow-ups captured
