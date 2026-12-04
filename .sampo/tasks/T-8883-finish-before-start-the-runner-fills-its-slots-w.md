---
id: T-8883
type: FIX
tier: M
status: planned
priority: urgent
scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
depends_on: []
source: user
created: 2026-11-30T16:16:45Z
updated: 2026-12-01T17:37:35Z
asked: verbatim
batched_in: T-9032
builder: 2026-12-01T17:37:35Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# Runner slots idle because the queue isn't runnable: loud fill failures, fill ahead, skip plan-gap tasks in the scope group, finish work first
## Raw request
> FIX!: Finish before start: the runner fills its slots with finish work (review, fix, re-queue of returned lanes) before any new task, and usage pacing never holds finish work
> CONTEXT: The user, 2026-11-30: "you've said probably 30x the fixes that are landing are going to solve the throughput problem, but they never do". Measured over 7 days for T-8877: returned lanes that land take a median 1.2 h from builder done to trunk; the land is busy only 39% of the time with a median of 1 lane per train, so the land is not the constraint. 69 of 108 returned lanes have not landed, and most have no owner. Earlier fixes sped up the land, which was already idle.
> CONTEXT: The runner runs with 6 slots but only 1 worker was busy while about 70 returned lanes waited; the pacing note "weekly usage on pace to run out 24 h before reset, optional work waits" holds slots. Finishing a returned lane costs a fraction of starting a new one and is the only work that lands.
> DONE-WHEN: with returned lanes waiting and pacing on, the runner's next pick is finish work, not a new task :: python3 plugin/tests/run.py test_serve -k finish_first
## Interpretation
Reading 1 (chosen, from the probe): the runner's free slots stay empty because the queue in front of them is not runnable, and the passes meant to make it runnable fail without saying so. The runner logged 'running 1 at once' 215 times and '2 at once' 356 times against '6 at once' 250; its hold line reads '1 slot free, none filled; queue: 111 no scope, 77 deps open, 51 plan gap, 48 waits behind the queue's head'. The planning pass scoped 0 tasks in about 233 of 351 calls; 314 of 372 'plan gap: Approach' holds carry no fill-refused reason; about 250 queued planned tasks have gaps that _fill_entry says it can fill. So the fix is: make the fill and scope passes work ahead of the slots and say why when they don't, and give returned lanes' finish work first claim on a free slot. Reading 2 (ruled out by the probe): usage pacing or the UNMERGED_MAX merge back-pressure idles the slots. Pacing only reorders the queue, and back-pressure never fired in the log.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A fill pass that can't run says why: when _fill_ask returns None, the run log and each head's story name the reason — verify with `python3 plugin/tests/run.py test_serve -k fill_loud`
- [ ] Fill ahead: queued heads with fillable gaps are filled before a slot frees, and _plan_group skips tasks held only by a plan gap — verify with `python3 plugin/tests/run.py test_serve -k fill_ahead`
- [ ] Finish first: with returned lanes waiting for review, a fixer or a re-queue, a free slot goes to that work before a new task, and finish work takes at most half the slots — verify with `python3 plugin/tests/run.py test_serve -k finish_first`
## Non-goals
## Approach (options → choice → why)
1) use what exists: call _fill_plans and the scope pass on the next queued heads every tick, not only when a slot frees, so a free slot finds a runnable task. Fails if: the fill call still returns None silently and nothing gets filled, so the loud failure has to come first. 2) do less: only log why _fill_ask returned None and skip plan-gap tasks in _plan_group. Likely outcome: the cause becomes visible and the scope calls stop being wasted, but slots still idle until the next fix. 3) all of it in one pass over serve.py: _fill_plans logs the reason when _fill_ask gives None, on the run log and on each head; each tick fills up to PLAN_MANY_MAX queued heads with fillable gaps under the PLAN_RETRY back-off; _plan_group skips tasks whose only hold is a plan gap; the fill prompt asks for a dissent line on rival-only gaps and for run.py verify commands where the repo uses run.py; a planned task that was started once (base set, T-3300 refused 19 times) is left out of the fill; and returned lanes waiting for review, a fixer or a re-queue claim free slots before _next_runnable, capped at half the slots. Likely outcome: slots filled most of the time, about 150 lines plus tests. Choice 3 (70%): the probe shows several small causes together; any one alone leaves the slots idle.
## Risks and rollback
Fill-ahead spends a model call per tick when nothing changes: guarded by PLAN_RETRY per task and a cap of PLAN_MANY_MAX heads per call. Finish-first could starve new work if returned lanes never clear: finish work takes at most half the slots. The fill writes plans for tasks the user never looked at: the planning gate still checks every filled plan, as today.
## Execution prompt
## Steps
1. [ ] Probe done 2026-11-30 (logged on the task): the holds are unrunnable queue heads and silent fill failures, not pacing or back-pressure  <- CURRENT
2. [ ] Red: test_serve fill_loud, fill_ahead and finish_first; sampo task prove each red
3. [ ] serve.py: loud _fill_plans failure; fill ahead of the next heads; _plan_group skips plan-gap tasks; the three refusal causes (dissent asked for, started tasks left out, run.py verify commands)
4. [ ] serve.py _run_pool: finish work for returned lanes claims free slots first, capped at half
5. [ ] Green: the three tests, then test_serve whole
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-30T16:16:45Z created
- 2026-11-30T16:28:04Z probe 2026-11-30 from run.log (5005 lines) and the ledger: running 1 at once 215 times, 2 at once 356, 6 at once 250; hold line '1 slot free, none filled; queue: 111 no scope, 77 deps open, 51 plan gap, 48 waits behind the queue head'; planning pass scoped 0 tasks in about 233 of 351 calls; 314 of 372 plan-gap Approach holds carry no fill-refused reason (silent _fill_ask None or fill never reached); 119 fill refusals: 35 no usable dissent, 19 T-3300 started-once refused every 30 min, 11 no entry, 7 pytest verify commands that cannot run; about 250 queued planned tasks fillable per _fill_entry. Pacing only reorders, UNMERGED_MAX never fired: the plan's premise is replaced.
- 2026-11-30T16:28:46Z set scope=['plugin/lib/sampo/serve.py', 'plugin/tests/test_serve.py']
- 2026-11-30T16:28:57Z set title=Runner slots idle because the queue isn't runnable: loud fill failures, fill ahead, skip plan-gap tasks in the scope group, finish work first
- 2026-11-30T18:54:24Z steer: also (1) _held_back (serve.py:1518) counts 'no scope' before 'deps open', so the tally said 101 no scope / 77 deps open while _plan_group never takes a deps-open task: count deps open first; (2) the fill pass re-asks a head it can never write: T-3300 (L, 5 open deps) was refused 23 times in run.log ('is planned, not captured or planned and never started: nothing written'), a Haiku call every 30 min: skip a head with open deps and remember a refusal that cannot change until the task does; (3) 35 refusals 'the reply has no usable dissent' leave the whole entry unwritten: write the fields the reply filled and leave only the dissent gap. Evidence: ~/.cache/claude-ops/run.log at 12:50, 28 of 32 slots free
- 2026-11-30T19:45:13Z batched into T-9032
- 2026-12-01T17:37:35Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8883.builder.md
## Follow-ups captured
