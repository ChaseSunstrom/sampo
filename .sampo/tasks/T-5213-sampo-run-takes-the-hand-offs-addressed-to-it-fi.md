---
id: T-5213
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/serve.py, plugin/tests/test_handover_run.py]
depends_on: [T-5211]
source: user
created: 2026-11-19T06:12:03Z
updated: 2026-11-29T13:48:06Z
parent: T-4317
big_key: c6
big_sig: 9ff12584
harness_plan: big
batched_in: T-6772
---
# sampo run takes the hand-offs addressed to it first and reports back
## Raw request
> Child c6 of T-4317 (The council): sampo run takes the hand-offs addressed to it first and reports back
## Interpretation
T-4317's Design, the interfaces this child touches:
- decision: sampo run is an orchestrator: hand-offs addressed to run are taken before its queue order (serve.py _next_runnable sorts them first, as it already sorts a standing goal's tasks first) and the giver hears back the same way
- note: open: sampo run and the exam do not pass --planner to sampo code (serve.py names no planner), so unattended runs keep the council off until a runner passes two profiles; this milestone's criteria are about a sampo code run with two models, so that wiring is follow-up work
## Assumptions (confidence)
## Acceptance criteria
- [ ] a task handed to run is picked before the queue order, taken under the name run with its receipt read only once picked, and its giver hears when it is done — verify with `python3 plugin/tests/run.py test_handover_run`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test first with a stub runner and two queued tasks, one of them handed; then prefer handed tasks in _next_runnable, take them under the name run and move the seen-run mark when one is picked  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:12:03Z created
- 2026-11-26T01:51:09Z batched into T-6772
## Follow-ups captured
- [ ] FEATURE: spawn:fm-builder row is written when the argv is built (serve._claude_cmd), so a launch whose Popen fails (claude missing) still counts as a spawn; move the write after Popen at the serve.py session and run sites (T-5838 review, MEDIUM) (f-92dd45ce discovered)
- [ ] FIX: sampo run hands a headless worker a task the plan gate refuses at focus (no approach/interpretation/criteria), the worker exits 0 at once and serve.py:850 blocks it 'no progress in its lane': 15 runs so far (T-6925, T-6763, T-6764, T-6649 … (f-2ff3d1cf discovered) — whole text: audits/T-5213.finding-2ff3d1cf.md
- [ ] PERFORMANCE: the runner's pool loop starts each lane synchronously (serve.py lane start before the session, T-7244): a slow start under load holds every other free slot; start lanes in a worker so one slow start never stalls the loop (f-649a4a10 discovered)
- [ ] FEATURE: serve.py:1429 bare proc.communicate() after kill_group: a grandchild that left the process group and holds the pipes could hang the lane runner (unverified lead from T-6707 review) (f-1724919f discovered)
- [ ] FEATURE: serve.py:498 `_remove_run_units` removes a systemd `FragmentPath` without the `_run_unit_ours` check that `run_service_off` makes; pre-existing, outside this diff (f-1b972f25 discovered)
