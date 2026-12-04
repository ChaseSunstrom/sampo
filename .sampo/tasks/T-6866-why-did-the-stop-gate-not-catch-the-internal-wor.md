---
id: T-6866
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: steer-recur
created: 2026-11-26T02:16:35Z
updated: 2026-12-03T07:36:42Z
asked: derived
trigger: steer-recur
trigger_key: c923ec1bf3780045
---
# Why did the stop gate not catch the 'internal work first' root? (3 steers in 7 days)
## Raw request
> Why did the stop gate not catch the 'internal work first' root? (3 steers in 7 days)
> CONTEXT: steer-recur R6 2026-W48: 3 avoidable steers of the 'internal work first' root between 2026-11-22T00:01:14Z and 2026-11-26T01:58:42Z; the mechanism that should have caught it is the stop gate that holds a turn while a complaint or question of the user is waiting.
> CONTEXT: its last 3 firings in the ledger (kinds stop_gate, ask_queued): 2026-11-25T20:11:28Z stop_gate T-6521 {"step": 2}; 2026-11-25T20:11:55Z stop_gate T-6521 {"step": 3}; 2026-11-25T20:26:01Z stop_gate T-6521 {"step": 3}
> CONTEXT: the thoughts the agent skipped, as the meter read them: the standing instruction is to continue working unattended, not to stop and wait for a prompt | proactively fix the crashing automated reviewer or provide a status since it is blocking the merge | The issues were visible in the logs and task states before the user asked, so they should have been diagnosed and fixed proactively.
> CONTEXT: the fix is to that mechanism (why it did not act, or acted on the wrong thing), never a new one beside it.
## Interpretation
Reading 1 (chosen): the R6 row of plugin/data/steer-mechanisms.json names the wrong mechanism evidence: it reads ledger kinds stop_gate and ask_queued, which are the evidence/clause/goal gates and the ask queue, so the task shows unrelated T-6521 evidence firings. The gate that really holds a turn while a user concern waits is hooks._concern_hold (T-4202), and it writes its firing only to events.jsonl (hooks._event kind concern_hold), never to the ledger the recurrence pass reads. So the meter cannot tell whether it acted. Fix: make _concern_hold write a ledger event and point R6 at it. Reading 2 (ruled out): redesign when the concern hold fires (why it missed the 3 steers); no firing data exists to say, and that is a new design question, so it is captured after the data is honest.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a concern hold writes a ledger event concern_hold naming the held concern ids — verify with `python3 plugin/tests/run.py test_concerns_hold -k Hold`
- [ ] an R6 recurrence task lists concern_hold firings and not stop_gate or ask_queued ones, and says no firing when there is none — verify with `python3 plugin/tests/run.py test_steer_recur -k Root`
## Non-goals
## Approach (options → choice → why)
Option 1: log a ledger event concern_hold in hooks._concern_hold (log_event with wait=False, data = concern ids) and set R6 kinds to [concern_hold] with the right mechanism text; likely outcome: the next recurrence task lists real concern-hold firings or says it never fired. Option 2: use-what-exists: keep _event only and have steerrecur.firings also read events.jsonl; likely outcome: a second reader for one mechanism and the ledger-only design of T-4191 broken. Option 3: do-less: only reword the R6 mechanism text; fails if: kinds stop_gate still return evidence-gate firings, so the task stays misleading. Option 4: also add a new Stop gate for waiting questions; fails if: it is a new mechanism beside the old one, which the task text forbids. Choice 1 (80%): smallest change that makes the firings truthful, uses the existing gate and ledger, and costs one rare ledger line per hold.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test first: in plugin/tests/test_concerns_hold.py class Hold add a test that after a held concern the ledger (c.ledger_events(p, kinds=('concern_hold',))) has one event with the concern id, and a second stop adds none; in plugin/tests/test_steer_recur.py class Root add a test that logs stop_gate and ask_queued events plus concern_hold events, books three R6 steers, and asserts the filed task names the concern_hold lines and not the stop_gate ones; both red today  <- CURRENT
2. [ ] In plugin/lib/sampo/hooks.py _concern_hold, beside the _event call, add c.log_event(p, 'concern_hold', data={'concerns': [x['id'] for x in rows]}, session=sid, wait=False) inside try/except that calls log_error('Stop', _tb()), so a busy ledger never holds the hook
3. [ ] In plugin/data/steer-mechanisms.json set R6 kinds to [concern_hold] and its mechanism to the concern hold that stops a turn while a concern the user raised has no task, proof or answer; keep short as stop gate only if the test titles need it, else rename short to concern hold; fix the recall.py kind label table (recall.py near line 1387) if it lists kinds by name
4. [ ] Run python3 plugin/tests/run.py test_concerns_hold test_steer_recur test_hooks, check the Cost class bytes-per-call budget in test_concerns_hold still passes, then sampo check --affected
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T02:16:35Z created
## Follow-ups captured
