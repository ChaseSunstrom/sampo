---
id: T-10427
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T15:38:42Z
updated: 2026-12-03T16:59:39Z
asked: derived
---
# Cumulative per-task spend cap on the runner route: block at about 8 USD or 2 launches with a diagnosis, and gate L and SECURITY/PERFORMANCE M off the haiku route
## Raw request
> Cumulative per-task spend cap on the runner route: block at about 8 USD or 2 launches with a diagnosis, and gate L and SECURITY/PERFORMANCE M off the haiku route
## Interpretation
Reading 1 (chosen): one per-task cumulative spend cap built in two layers. budget.py gets a task field on each ledger row, a task_spend(tid) sum next to ledger(), a task cap key beside the day and run caps, and a raise-by-decision path; serve.py checks it before each launch or resume, blocks with a diagnosis naming the task and total, shows the total on the Next line, and keeps L and SECURITY or PERFORMANCE M tasks off the haiku route. Reading 2 (ruled out): a cap only on the runner route in serve.py with no ledger task field, because a stuck lane under any other route could still burn the whole day's budget and the sum would parse the free-text detail.
## Assumptions (confidence)
## Acceptance criteria
- [ ] budget.py rows carry a task field; a run whose task's summed spend passes the task cap is refused naming the task; a raise by decision lifts it; day and run caps unchanged — verify with `python3 plugin/tests/run.py test_budget -k TaskCap`
- [ ] A task whose summed spend rows reach the cap is blocked with a diagnosis naming the total, and the Next line shows its running total — verify with `python3 plugin/tests/run.py test_serve -k CumulativeSpendCap`
- [ ] An L task or a SECURITY or PERFORMANCE M task is not routed to the haiku route — verify with `python3 plugin/tests/run.py test_serve -k CumulativeSpendCap`
## Non-goals
## Approach (options → choice → why)
Option 1: task field in budget._record, task_spend(tid) beside ledger(), a task key in the caps with a raise by decision, serve.py checks before each launch and gates the route; likely outcome: a stuck task stops at the cap, global caps unchanged, small diff in two modules. Option 2: use-what-exists: reuse the lane recovery counter RESUME_CAP as the launch limit; likely outcome: no new counter but no dollar bound, so one expensive launch passes. Option 3: do-less: lower RESUME_CAP only; fails if: a single launch alone passes the cap. Option 4: put the cap in the per-launch max-usd default; fails if: it resets on every launch so the sum never builds. Choice 1 (80%): it is the only option that bounds dollars across launches and keeps global caps untouched.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test first: CumulativeSpendCap cases in plugin/tests/test_serve.py (over the cap blocks with a diagnosis, under it runs, L and SECURITY M never get haiku)  <- CURRENT
2. [ ] budget.py task_spend(tid) sums the ledger rows by task id; serve.py checks it before each launch or resume, blocks with the diagnosis, and adds the total to the Next line
3. [ ] serve.py route gate: L and SECURITY or PERFORMANCE M go to plan-split instead of the haiku route; run test_serve and test_budget green
4. [ ] Test first: TaskCap cases in plugin/tests/test_budget.py (record writes a task field, task_spend sums by task, a task past its cap key is refused naming the task, a raise by decision lifts it, day and run caps unchanged); then budget.py: task field in _record, task_spend next to ledger(), task cap key beside DEFAULTS, raise path
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_serve -k CumulativeSpendCap` → ✗ exit 1 · run.py: no test matches test_serve with -k CumulativeSpendCap [ran] [world c30dcdb9a4] (2026-12-03T15:39:12Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k CumulativeSpendCap` → ✗ exit 1 · run.py: no test matches test_serve with -k CumulativeSpendCap [ran] [world c30dcdb9a4] (2026-12-03T15:39:12Z)
- (ac 1) `python3 plugin/tests/run.py test_budget -k TaskCap` → ✗ exit 1 · run.py: no test matches test_budget with -k TaskCap [ran] [world c30dcdb9a4] (2026-12-03T16:59:39Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k CumulativeSpendCap` → ✗ exit 1 · run.py: no test matches test_serve with -k CumulativeSpendCap [ran] [world c30dcdb9a4] (2026-12-03T16:59:39Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k CumulativeSpendCap` → ✗ exit 1 · run.py: no test matches test_serve with -k CumulativeSpendCap [ran] [world c30dcdb9a4] (2026-12-03T16:59:39Z)
## Log
- 2026-12-03T15:38:42Z created
## Follow-ups captured
