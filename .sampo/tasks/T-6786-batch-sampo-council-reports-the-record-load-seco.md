---
id: T-6786
type: FEATURE
tier: M
status: planned
priority: normal
scope: [docs/map/files-lib-3.md, docs/map/files-lib-4.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/council.py, plugin/lib/sampo/measure.py, plugin/lib/sampo/smaller.py, plugin/tests/test_council.py, plugin/tests/test_holds_measure.py, plugin/tests/test_measure_steers.py, plugin/tests/test_smaller.py, plugin/tests/test_smaller_pick.py, plugin/tests/test_smaller_serve.py, plugin/tests/test_smaller_squeeze.py, plugin/tests/test_task_wait_typical.py]
depends_on: [T-5005, T-5145, T-5208, T-5211, T-5216, T-5217, T-5223, T-5224, T-5228]
source: user
created: 2026-11-26T01:51:17Z
updated: 2026-11-26T01:51:17Z
asked: derived
batch: [T-5214, T-5218, T-5219, T-5220, T-5221, T-5222, T-5225, T-5230]
---
# Batch: sampo council reports the record; Load seconds and tokens per second from…; The best model this machine can serv…
## Raw request
> T-5214: Child c7 of T-4317 (The council): sampo council reports the record
> T-5218: Child speed of T-4318 (Smaller and as able): Load seconds and tokens per second from the server own counters, under the GPU lease
> T-5219: Child pick of T-4318 (Smaller and as able): The best model this machine can serve
> T-5220: Child squeeze of T-4318 (Smaller and as able): Compression experiments held to a held-out stop rule
> T-5221: Child report of T-4318 (Smaller and as able): The time-boxed report: the actor lift, the pick and the compression table
> T-5222: Child c1 of T-4319 (The holds): sampo measure reads the steer meter: avoidable steers per day
> T-5225: Child c4 of T-4319 (The holds): The hold gauge is read in sampo measure and sampo status
> T-5230: Child taskwait of T-4320 (Nothing sits): sampo task wait states elapsed against typical
## Interpretation
Reading 1: do T-5214, T-5218, T-5219, T-5220, T-5221, T-5222, T-5225, T-5230 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6786. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-5214: sampo council, and sampo council --json, shows checks per point, objections, split votes, decisions and who was right where proof decided, from events written by council.log and stub outcomes; with no council events it says so in one line — verify with `python3 plugin/tests/run.py test_council`
- [ ] T-5218: each serve row carries load seconds and prompt and generation tokens per second from the server counters (Ollama load_duration, prompt_eval and eval counts over their durations, llama.cpp timings), else the wall clock marked wall, measured only while the GPU lease is held, and a lease held elsewhere waits or skips with its reason instead of probing — verify with `python3 plugin/tests/run.py test_smaller_serve`
- [ ] T-5219: sampo smaller pick ranks served profiles by held-out pass rate from exam gap rows among those that fit and reach the floor, names the best with its Wilson bound, says unpaired with both runs when the leader and runner-up rows come from different runs, and lists each unscored profile with the exam command that scores it — verify with `python3 plugin/tests/run.py test_smaller_pick`
- [ ] T-5220: sampo smaller squeeze BASE descends the quantisation levels through models.quant_variant, probes each with the serve probe, answers the base held-out scenarios on the base gap row run through an injected exam runner, measures named variant profiles beside them, refuses a larger base before a smaller one has rows, and stops at the first variant whose paired pass rate falls more than the margin under its base — verify with `python3 plugin/tests/run.py test_smaller_squeeze`
- [ ] T-5221: sampo smaller report files the research note smaller-report with the distilled actor paired held-out lift over its base (wins, losses, sign test p), the pick and the squeeze table, each part numbers or not-yet with its command, final after the box ends; --check exits 1 inside the box while a part lacks numbers and after it while a part has neither numbers nor a named blocker — verify with `python3 plugin/tests/run.py test_smaller`
- [ ] T-5222: sampo measure avoidable-steers --window 7 gives avoidable rows per day from a seeded book and exits 1 past --max; avoidable-steers-change is below 0 when the week fell; the lane measures still read minutes — verify with `python3 plugin/tests/run.py test_measure_steers test_measure`
- [ ] T-5225: sampo measure false-holds and ignored-holds answer from holdscore.score and exit 1 past --max; a hold a Stop run booked is scored by them an hour on; sampo status prints one Holds line for the week once a hold was booked, and none before — verify with `python3 plugin/tests/run.py test_holds_measure`
- [ ] T-5230: a still-running evidence run prints its elapsed and its command typical from selfcheck.typical_of; once over_typical it adds that it runs past its usual time, with its log and how to stop it; with no history it prints elapsed alone — verify with `python3 plugin/tests/run.py test_task_wait_typical`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-5214: extend test_council first with events written through council.log and a reopened task; then the report in council.py and the sampo council verb registered in cli.py  <- CURRENT
2. [ ] T-5218: failing tests on the fake server api/chat counters, a fake llama.cpp timings reply, a reply with no counters (wall) and a lease held by another call; then the probe in smaller.py wrapped in models._gpu_take and models._gpu_give
3. [ ] T-5219: failing tests on fixture serve and gap rows (a fast weak model, a strong one under the floor, an unscored one, a tie, a leader and runner-up from different runs); then smaller.pick writing research/models/serve-pick.json and the pick action
4. [ ] T-5220: failing tests with a faked quant_variant, a fake runner and fixture gap rows: a q4 that holds, a q3 that drops past the margin and ends the descent, a quantised source refused, a named draft-server profile measured beside them, a larger base refused first
5. [ ] T-5220: smaller.squeeze and its rows; the real runner is louhi.run_agent with split holdout and the base row answered ids, as louhi._loop_profile calls it
6. [ ] T-5221: failing tests on fixture rows and a frozen clock (inside the box, after it, a part missing, an actor pair with no common scenarios), plus one end-to-end test from a fake server serve rows through pick and squeeze to the note
7. [ ] T-5221: smaller.report, the box in research/models/smaller.json, the smaller_report ledger event; the docs/map entry names all four actions
8. [ ] T-5222: red tests over a seeded steers.jsonl (avoidable and not, unread rows, two weeks): the per-day value, the change, exit 1 past --max, the unit in the JSON and the line
9. [ ] T-5222: a MEASURES entry may read the project with its own unit; register avoidable-steers and avoidable-steers-change from steermeter.rows and rate; update the fmmeasure row in docs/map/files-lib-3.md
10. [ ] T-5225: red tests with seeded holds: the two measures and their bounds; one end-to-end case from a Stop run hold to its score; the status line present with a hold and absent without
11. [ ] T-5225: register false-holds and ignored-holds in measure.py from holdscore.score; one guarded line in cmd_status beside the steer meter line (plugin/lib/sampo/cli.py); add both names to the fmmeasure row in docs/map/files-lib-3.md
12. [ ] T-5230: in cli.task_wait the still-running line reads selfcheck.typical_of and over_typical, tests first in plugin/tests/test_task_wait_typical.py
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:51:17Z created
## Follow-ups captured
