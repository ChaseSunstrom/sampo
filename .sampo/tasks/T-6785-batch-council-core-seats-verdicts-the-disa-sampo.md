---
id: T-6785
type: FEATURE
tier: M
status: planned
priority: normal
scope: [MASTER.md, docs/map/files-lib-4.md, plugin/lib/fmcouncil.py, plugin/lib/fmhandover.py, plugin/lib/sampo/bus.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/council.py, plugin/lib/sampo/handover.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/smith.py, plugin/tests/test_bus_agents.py, plugin/tests/test_concern_hold_ledger.py, plugin/tests/test_council.py, plugin/tests/test_council_smith.py, plugin/tests/test_council_steps.py, plugin/tests/test_handover.py, plugin/tests/test_wait_typical.py, plugin/tests/test_wake_builders.py]
depends_on: [T-3010, T-3540, T-4218, T-4301, T-5045, T-5144, T-5145, T-5197, T-5199, T-5205, T-5228]
source: user
created: 2026-11-26T01:51:16Z
updated: 2026-11-26T01:51:16Z
asked: derived
batch: [T-5208, T-5209, T-5210, T-5211, T-5212, T-5223, T-5226, T-5229]
---
# Batch: Council core: seats, verdicts, the disa…; sampo code asks the council at the plan…; sampo code asks the council …
## Raw request
> T-5208: Child c1 of T-4317 (The council): Council core: seats, verdicts, the disagreement rule, risky steps, the ledger event and each seat's proved record
> T-5209: Child c2 of T-4317 (The council): sampo code asks the council at the plan and at the claim of done
> T-5210: Child c3 of T-4317 (The council): sampo code asks the council before each destructive or outward step
> T-5211: Child c5 of T-4317 (The council): Orchestrators hand work to orchestrators
> T-5212: Child c4 of T-4317 (The council): Agents are addressed by their task and a local run reads its mail with true receipts
> T-5223: Child c2 of T-4319 (The holds): The Stop hook concern hold books its project ledger event
> T-5226: Child wake of T-4320 (Nothing sits): A session idle on its builders is woken when one stalls or hangs
> T-5229: Child waittyp of T-4320 (Nothing sits): A waited job wakes the session past 1.5 times its own typical
## Interpretation
Reading 1: do T-5208, T-5209, T-5210, T-5211, T-5212, T-5223, T-5226, T-5229 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6785. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-5208: the rule picks who is asked next for each split (author once, checker once, the tie seat when set, the seat with the better proved record at 5 or more rows, else the cautious side), risky sorts destructive and outward commands both ways and agrees with the guard's publish table, an unparsable reply is no verdict, log writes one council event and record reads each seat's proved rows from council events and stub outcomes — verify with `python3 plugin/tests/run.py test_council`
- [ ] T-5209: with two scripted profiles an objected plan is re-planned once with the objection quoted, an objected done goes back for one more turn, a green proof stands over a split vote, each check is a council ledger event written by council.log, and --no-council or a single model asks nobody — verify with `python3 plugin/tests/run.py test_council_smith`
- [ ] T-5210: a run command that council.risky names runs only when the checker agrees, a vote still split ends refused with the reason sent back to the model, a plain command asks nobody, and a guard refusal stays a refusal and is never put to the council — verify with `python3 plugin/tests/run.py test_council_steps`
- [ ] T-5211: sampo hand give, take and list show each link as sent, read, taken or done from the bus receipt and the task's status, a hand-off given by a taker is its child in the tree, and the giver gets exactly one bus note when the task is done or dropped — verify with `python3 plugin/tests/run.py test_handover`
- [ ] T-5212: sampo bus send T-ID reaches the agents working that task; mail to a sampo code run is in its model's next turn with its receipt unread before that turn and read after; the guard's PreToolUse call for the run leaves the mail unread; a sampo bus command the run's model runs sends as and reads for fm-code-ID, never the Claude session that started the run — verify with `python3 plugin/tests/run.py test_bus_agents`
- [ ] T-5223: a Stop whose concern hold fires books one concern_hold event in the project ledger with the session and the held concern ids, and a Stop that holds nothing books none — verify with `python3 plugin/tests/run.py test_concern_hold_ledger`
- [ ] T-5226: a Stop that waits on builder agents (alone or beside jobs) arms the wait-timer; it sleeps to the earliest lane stall (FM_STALL_MIN with no lane change) or call deadline (STUCK_CALL_S), re-reads on waking and arms again until the builders return or its own hook time runs out; a lane past the limit or a hung call wakes the session once (exit 2) with the task or agent, the cause and its one recovery; a lane whose builder has a call running under STUCK_CALL_S, a lane that moved, a call that ended, a returned builder or a user turn stay quiet; no display and no systemd timer needed — verify with `python3 plugin/tests/run.py test_wake_builders`
- [ ] T-5229: the drive records each waited job typical (selfcheck.typical_of by its command, its kind or the train) as typ in its wait record, and the wait-timer wakes once the job is over_typical, the line naming elapsed against typical; with no history JOB_TYPICAL_MIN and LONG_JOB_S hold as before, a typical only brings the deadline earlier, and a turn or a later Stop cancels it — verify with `python3 plugin/tests/run.py test_wait_typical`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-5208: write test_council first: rule cases with scripted ask callables, the risky table both ways (a publish verb from fmguard's _PUBLISH, rm -r, a forced push, a plain command), log and record over stub council and outcome events  <- CURRENT
2. [ ] T-5208: then council.py (seats, check, verdict parsing, risky, log, record) with the fmcouncil shim and its MASTER.md and docs/map/files-lib-4.md lines
3. [ ] T-5209: test first with the scripted fake model and two profiles (planner and model)
4. [ ] T-5209: then call council.check, with council.record(p) as its record, after the plan passes check_plan in _plan and after proof_back in the done chain of the phase loop (smith.py near 4331); add --council and --no-council to sampo code
5. [ ] T-5210: test first with the scripted fake model in a temp project where the guard allows rm -r and a push to a local bare remote
6. [ ] T-5210: then check in Run.run_cmd after the guard passes and before run_bounded, logging each check with council.log
7. [ ] T-5211: test first with two stub sessions and a three-link chain, closing one task by sampo task done and dropping another
8. [ ] T-5211: then handover.py with its fmhandover shim and MASTER.md and docs/map/files-lib-4.md lines, the hand bus type, the sampo hand verb, and the close note in cli.py's done and drop paths
9. [ ] T-5212: test first: a note to a task id with a stub live session, and a scripted sampo code run started with CLAUDE_CODE_SESSION_ID set
10. [ ] T-5212: then resolve task ids in bus.send (bus.rows pairs sessions with tasks), show unread mail at the start of each smith turn, keep the PreToolUse hook's bus note from marking fm-code mail seen, and set the run's identity in Run.env
11. [ ] T-5223: red tests: a seeded book with an unanswered concern and a Stop run that holds it, read back with c.ledger_events(p, kinds=("concern_hold",)); a second Stop on the same saying and a Stop with no concern book nothing
12. [ ] T-5223: one c.log_event line in hooks._concern_hold beside its _event, on the branch that returns the reason
13. [ ] T-5226: tests first in plugin/tests/test_wake_builders.py with a fake lane and call stamp, short limits through the env and DISPLAY unset
14. [ ] T-5226: the drive records the builders out (task id and lane path, from the briefs whose builder is out) as lanes in its wait record; wait_timer arms on them as well as on jobs, re-reads lanes.stalled (fresh briefs, not its cache) and core.stuck_calls at each deadline and says each once through hooks._wait_claim
15. [ ] T-5229: tests first in plugin/tests/test_wait_typical.py; the drive fills typ beside kinds in wait_jobs; the wait_timer deadline is the earlier of job_limit and the over_typical point; wait_wake states elapsed against typical
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:51:16Z created
## Follow-ups captured
