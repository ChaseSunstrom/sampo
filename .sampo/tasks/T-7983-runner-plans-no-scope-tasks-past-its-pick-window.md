---
id: T-7983
type: FIX
tier: S
status: dropped
priority: normal
scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-11-29T09:59:31Z
updated: 2026-11-29T10:00:33Z
asked: derived
builder_model: local
builder_local: jarvis
---
# Runner plans no-scope tasks past its pick window: 100 ready no-scope tasks deep in the queue are never planned, so 4 of 6 slots sit idle
## Raw request
> Runner plans no-scope tasks past its pick window: 100 ready no-scope tasks deep in the queue are never planned, so 4 of 6 slots sit idle
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a pool whose first PICK_SCAN_MAX heads can't start plans the queued no-scope tasks past them (deps closed, not planned yet) in one call of at most PLAN_MANY_MAX, and starts those it scoped in the free slots — verify with `python3 plugin/tests/run.py test_serve -k PlanAhead`
- [ ] a task the pass could not scope waits PLAN_RETRY as the head group's do; no pass runs when every such task is planned already (no call per loop) — verify with `python3 plugin/tests/run.py test_serve -k PlanAhead`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing test in plugin/tests/test_serve.py (class PlanAhead): 33+ heads that can't start, two no-scope ready tasks past them, fake planner; assert both planned and started  <- CURRENT
2. [ ] serve.py _run_pool: after the T-7702 past fill finds nothing, plan the next unplanned no-scope tasks from anywhere in the queue (reuse _plan_group's predicate), then retry the past fill
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_serve -k PlanAhead` → ✗ exit 1 · run.py: no test matches test_serve with -k PlanAhead [ran] [world c30dcdb9a4] (2026-11-29T09:59:52Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k PlanAhead` → ✗ exit 1 · run.py: no test matches test_serve with -k PlanAhead [ran] [world c30dcdb9a4] (2026-11-29T09:59:52Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k PlanAhead` → ✗ exit 1 · run.py: no test matches test_serve with -k PlanAhead [ran] [world c30dcdb9a4] (2026-11-29T10:00:04Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k PlanAhead` → ✗ exit 1 · run.py: no test matches test_serve with -k PlanAhead [ran] [world c30dcdb9a4] (2026-11-29T10:00:04Z)
## Log
- 2026-11-29T09:59:31Z created
- 2026-11-29T09:59:43Z set scope=['plugin/lib/sampo/serve.py', 'plugin/tests/test_serve.py', 'CHANGELOG.md']
- 2026-11-29T10:00:13Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-7983.builder.md
- 2026-11-29T10:00:32Z builder slot freed
- 2026-11-29T10:00:33Z dropped: duplicate of T-7119 (its _plan_backlog plans the unscoped backlog when no head fills a free slot), in land train 3 now
## Follow-ups captured
