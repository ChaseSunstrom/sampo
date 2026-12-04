---
id: T-10234
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T22:31:10Z
updated: 2026-12-03T18:34:36Z
asked: derived
trigger: discovered
group: recurring user feedback, no cause linked
---
# Faster completion (K-AE5BEC, said 3x)
## Raw request
> faster completion (K-AE5BEC, said 3x)
> CONTEXT: K-AE5BEC reported again on 2026-11-26T22:36:04Z: said again and again within 7 days with no task linked; the earlier cause was wrong or incomplete
## Interpretation
Reading 1 (chosen): the user asked 'why is it taking so long' about running work 3 times in 2 days (2026-11-25 15:59, 2026-11-26 01:39, 2026-11-26 22:36); the steer meter's missed thought each time is 'give the specific reason for the delay or an ETA without being asked'. Today the flow report (sampo digest) and the throughput watchdog only give pipeline-wide medians (review stage median 26 h, p90 7 days, against build 11 min), and nothing answers it per task: which stage is it in, how long, against what is typical, what blocks it, when does it land. Add a read-only verb `sampo slow [ID]` that answers exactly that from the ledger and the brief, so the lead and the user get the answer in one call. Reading 2 (ruled out): make every pipeline stage faster in this one task; that is a dozen separate perf tasks already filed (T-8696, T-9032 and others) and has no single criterion that can pass here.
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo slow T-N prints the task's stage, its age against the stage median and p90 of the last 30 days, its blocker and an ETA, and --json carries the same keys; with no id it lists open tasks past their stage median, worst first — verify with `python3 plugin/tests/run.py test_slow`
- [ ] the verb is registered, listed by sampo help --all and the command inventory and doc gates are green — verify with `sampo check --affected`
## Non-goals
## Approach (options → choice → why)
Option 1: new module slow.py plus verb `sampo slow [ID] [--json]`: for each open task (or the one named) read the ledger marks (task_new, focus, builder_mark returned, accepted, lane_landed) to find its stage and when it entered, take the stage's median and p90 from flowreport.compute, read the blocker from the brief meta (lane_stop kind and arg, parked_for, changes_asked, pilot_reason, blocked_on), and print stage, age, x median, verdict (normal, past median, past p90) and an ETA of the remaining stages' medians. likely outcome: one call answers why and when; unlike a watchdog tick it is per task. Option 2: use-what-exists: reuse flowreport._stages marks and compute() medians, lanes._stop and parked() for the blocker, and the digest/watchdog stage names; no new ledger events. likely outcome: about 150 lines, no new state. Option 3: do-less: add a Flow line to the digest naming the slowest stage. fails if: the user asks about one task and the answer is still pipeline-wide. Option 4: have the Stop hook print an ETA each turn. fails if: it costs tokens on every turn for every session (multiplied out) and repeats the same line; a verb called on demand costs nothing. Choice 2 under Option 1 (80%): per-task, read-only, built from readers that exist.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test-first in plugin/tests/test_slow.py on a scratch project with hand-written ledger events at pinned times (as test_flow_report does): a task in build 3 x its median is past median, a returned lane parked by lane_stop names that stop as blocker, a task past p90 in review says so, a task with no marks says unknown not a guess, --json keys, no id lists worst first  <- CURRENT
2. [ ] Add plugin/lib/sampo/slow.py (stage_of(marks), typical(flow), blocker(brief), eta(stage, flow), report(p, ids)) reading flowreport._stages marks and flowreport.compute medians, and register the verb in cli.py under Reports; read-only, never raises on a missing brief or ledger
3. [ ] Document the verb where the repo's inventory gates name (MASTER.md, docs/map, CHANGELOG as the doc gate asks); run test_slow, then sampo check --affected, recording sampo task evidence --step N --run for each
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-02T22:31:10Z created
## Follow-ups captured
