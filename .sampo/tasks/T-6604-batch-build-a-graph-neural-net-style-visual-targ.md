---
id: T-6604
type: FEATURE
tier: M
status: blocked
priority: normal
scope: [plugin/lib/graph.html, plugin/lib/sampo/graph.py, plugin/lib/sampo/cpubudget.py, plugin/lib/sampo/cpu.py, plugin/tests/test_graph.py, plugin/tests/test_cpu_budget.py, plugin/lib/sampo/agentnet.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/serve.py, plugin/tests/test_lanes.py, plugin/lib/sampo/models.py, plugin/tests/test_models.py, plugin/lib/fmagentnet.py, MASTER.md, docs/map/files-lib-5.md]
depends_on: []
source: steer
created: 2026-11-26T01:49:28Z
updated: 2026-12-03T22:39:38Z
asked: derived
batch: [T-3033, T-3590, T-3594, T-3899, T-4166, T-4167, T-4176, T-4439]
planned_by: run-plan
plan_verify: [python3 -m pytest -q plugin/tests/test_graph.py, python3 -m pytest -q plugin/tests/test_cpu_budget.py]
lane: ~/.claude/foreman.lanes/T-6604
base: 30958bbfcb7d642c3990137be55048d6742c4035
base_tree: ab7b5b17fbb7baef16de251a82664bbf17a888a7
lane_branch: foreman/T-6604
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-29T11:41:16Z
plan0_scope: [plugin/lib/graph.html, plugin/lib/sampo/graph.py, plugin/lib/sampo/cpubudget.py, plugin/lib/sampo/cpu.py, plugin/tests/test_graph.py, plugin/tests/test_cpu_budget.py]
lane_started: 2026-11-29T11:41:19Z
builder_model: haiku
paused_tree: 9607467e2617397ba325f2a57d2b3ac8d66ea2af
run_kept: ~/.claude/foreman.lanes/T-6604
parked_tip: 30958bbfcb7d642c3990137be55048d6742c4035
parked_for: T-9491
reviewed_tip: d2e579712414784344bd7f44ef2aeb548f50d6ec
ptier: normal
ptier_why: claimed M; 14 files; 492 changed lines; no linked test for plugin/lib/fmagentnet.py, plugin/lib/sampo/agentnet.py, plugin/lib/sampo/cli.py, 5 left out
accepted_tip: d2e579712414784344bd7f44ef2aeb548f50d6ec
accepted_at: 1796337579.0
---
# Batch: Build a graph / neural-net-style visual…; **Target:** With 100 active subagents a…; Treat roughly 10% CPU as the…
## Raw request
> T-3033: can you have a graph/neural net like visualization mode for the different agents/models/tools working together? on the local/website? etc.? also keep going on genesiss while all of the otehr stuff is going, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3590: can you keep super improving the performance/effeciency? I want to be at max 10% CPU usage across 100 active subagents/merge queue, I don't want my CPU to be pegged at 100%, it makes my PC unusable and its unhealthy for it, and its wasteful if it could be 1000000x more effecient and performant
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3594: ok, you can max out the CPU for now, but I do want you to make it more effecient and performant, don't CAP it at 10%, but make that the goal of all performance/effeciency enhancements, also why the hell is it still so slow to merge everything? its been like an hour, and none of the CPU fixes have been merged yet
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3899: I would like UI work to be done by Opus though, if possible, etc. but we don't need Sampo to spawn a subagent for every little thing, we can reuse them and whatever, or you can do it, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-4166: You can use claude models, but I do want you to use local models like you are going to, and measure their performance and keep improving sampo massively so it allows them to reach your capability and intelligence, do that for all sessions as well, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-4167: You can use claude models, but I do want you to use local models like you are going to, and measure their performance and keep improving sampo massively so it allows them to reach your capability and intelligence, do that for all sessions as well, etc.
> Also, don't just do regex based searches, because the behavior that was occuring was due to it not thinking through the problem, and its not just specific to jarvis, I want it to be cheap, etc. for example, I shouldn't even need to send this message.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-4176: you can use haiku/sonnet models to fix issues/tasks that are around the local models being bad, but I would like most things to be done by the local models so you can keep improving sampo to match your intelligence/capabilities with them, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-4439: how can we super improve the performance/effeciency/cost so everything use it is not only 10x better, smarter, faster, but also cheaper, including you and big models, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
Reading 1: do T-3033, T-3590, T-3594, T-3899, T-4166, T-4167, T-4176, T-4439 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6604. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3033: Build a graph / neural-net-style visualization mode in Sampo that shows the agents,… works — verify with `pytest -q -k t3033`
- [ ] T-3590: **Target:** With 100 active subagents and the merge queue running, total CPU use stays… works — verify with `pytest -q -k t3590`
- [ ] T-3594: Treat roughly 10% CPU as the target for every performance or efficiency change, not as a… works — verify with `pytest -q -k t3594`
- [ ] T-3899: Route UI work (components, layouts, styling, interaction behavior, frontend visual… works — verify with `pytest -q -k t3899`
- [ ] T-4166: Permit Claude models to be used inside Sampo, but make local models the default engine… works — verify with `pytest -q -k t4166`
- [ ] T-4167: Use local models as the default workhorse for Sampo work in every session; Claude models… works — verify with `pytest -q -k t4167`
- [ ] T-4176: **Local first:** Route planning, coding, proving and finishing in Sampo to the local… works — verify with `pytest -q -k t4176`
- [ ] T-4439: Treat speed, quality and cost as one joint target. A change counts only if it improves… works — verify with `pytest -q -k t4439`
## Non-goals
## Approach (options → choice → why)
1. use what exists: extend the existing Sampo UI, dashboard and metrics modules for the graph view, UI model routing and CPU sampling, instead of adding new frameworks; likely outcome: smallest diff, and tested code is reused. 2. do less: implement only the graph view and the Opus UI routing now, deferring the CPU budget and local-model defaults; fails if: criteria 2, 5, 6 and 7 stay unmet while the batch is closed done. 3. build a new batch scheduler and metrics pipeline for all eight members at once; fails if: the single gate run hides which member broke, and the full replay takes longer than the work it checks. Choice 1 (70%): reusing existing modules keeps each member's own test selector meaningful and still shares one plan read and one gate run.
## Risks and rollback
## Execution prompt
## Steps
1. [x] T-3033: Build a graph / neural-net-style visualization mode in Sampo that shows the agents,…
2. [x] T-3590: **Target:** With 100 active subagents and the merge queue running, total CPU use stays…
3. [x] T-3594: Treat roughly 10% CPU as the target for every performance or efficiency change, not as a…
4. [x] T-3899: Route UI work (components, layouts, styling, interaction behavior, frontend visual…
5. [x] T-4166: Permit Claude models to be used inside Sampo, but make local models the default engine…
6. [ ] T-4167: Use local models as the default workhorse for Sampo work in every session; Claude models…  <- CURRENT
7. [ ] T-4176: **Local first:** Route planning, coding, proving and finishing in Sampo to the local…
8. [x] T-4439: Treat speed, quality and cost as one joint target. A change counts only if it improves…
## Resume here
<!-- auto -->
- 2026-11-29T11:45:06Z step 4/8: T-3899: Route UI work (components, layouts, styling, interaction behavior, frontend visual…
- git: foreman/T-6604; 6 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/cpubudget.py, plugin/lib/sampo/graph.py, plugin/tests/test_cpu_budget.py, plugin/tests/test_graph.py, plugin/lib/sampo/agentnet.py
- touched since last checkpoint: plugin/tests/test_graph.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/graph.py, plugin/lib/sampo/agentnet.py, plugin/lib/sampo/cpubudget.py, plugin/tests/test_cpu_budget.py
## Docs impact
## Verification evidence
- (step 1) `cd plugin/tests && python3 -m unittest -q -k t3033 test_graph` → exit 0 · Ran 4 tests in 0.449s / OK [ran] [tree 3ec5878f4c6b] [world c30dcdb9a4] (2026-11-29T11:43:40Z)
- (step 2) `cd plugin/tests && python3 -m unittest -q -k t3590 test_cpu_budget` → exit 0 · Ran 2 tests in 0.034s / OK [ran] [tree 8c5f87f1f2e2] [world c30dcdb9a4] (2026-11-29T11:44:20Z)
- (step 3) `cd plugin/tests && python3 -m unittest -q -k t3594 test_cpu_budget` → exit 0 · Ran 2 tests in 0.032s / OK [ran] [tree f9e712cf5195] [world c30dcdb9a4] (2026-11-29T11:44:37Z)
- (step 4) `cd plugin/tests && python3 -m unittest -q -k t3899 test_lanes` → exit 0 · Ran 3 tests in 0.422s / OK [ran] [tree 1a183446e5ef] [world c30dcdb9a4] (2026-11-29T11:48:24Z)
- (step 5) `cd plugin/tests && python3 -m unittest -q -k t4166 test_models` → exit 0 · Ran 4 tests in 0.301s / OK [ran] [tree 96f43d6518f0] [world c30dcdb9a4] (2026-11-29T11:49:25Z)
- (step 8) `cd plugin/tests && python3 -m unittest -q -k t4439 test_cpu_budget` → exit 0 · Ran 5 tests in 0.066s / OK [ran] [tree 718df00462ec] [world c30dcdb9a4] (2026-11-29T11:49:44Z)
- (audit intent) `builder self-review at tip 4901896d48; lead check: trunk merged, criteria re-run in the lane` → pytest -k t3033 4 passed, t3590 2, t3594 2, t3899 3, t4166 4, t4439 5; plan_verify test_graph+test_cpu_budget 47 passed; t4167/t4176 criteria select no tests (batch members covered by t4166 default_engine tests) [tree fe461638f069] (2026-12-03T13:21:05Z)
- (audit adversary) `builder self-review at tip 4901896d48; lead check: trunk merged, criteria re-run in the lane` → read agentnet.py render_html/write: every name and detail html.escape'd, static SVG no script, atomic write; no guard/auth code touched; no secfindings for T-6604 [tree fe461638f069] (2026-12-03T13:21:06Z)
- (audit edge) `builder self-review at tip 4901896d48; lead check: trunk merged, criteria re-run in the lane` → empty window test (t3033), missing axis refused (t4439), local off/parity-missing falls back to claude (t4166) pass [tree fe461638f069] (2026-12-03T13:21:06Z)
- (audit intent) `builder self-review at tip d2e5797124; lead check: trunk merged, criteria and repo-shape re-run in the lane` → t3033 4, t3590 2, t3594 2, t3899 3, t4166 4, t4439 5 passed; plan_verify test_graph+test_cpu_budget 47 passed; test_docs test_left_out test_fast_equiv OK (220 tests); t4167/t4176 select no tests, covered by t4166 default_engine tests [tree eb8726d8ed32] (2026-12-03T22:39:29Z)
- (audit adversary) `builder self-review at tip d2e5797124; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read agentnet.py render: names and details html.escape'd, static SVG no script, atomic os.replace write; no guard/hooks/control code touched; no secfindings section for T-6604 [tree eb8726d8ed32] (2026-12-03T22:39:29Z)
- (audit edge) `builder self-review at tip d2e5797124; lead check: trunk merged, criteria and repo-shape re-run in the lane` → empty window (t3033), missing axis refused (t4439), local off or parity missing falls back to claude (t4166) pass [tree eb8726d8ed32] (2026-12-03T22:39:30Z)
## Log
- 2026-11-26T01:49:28Z created
- 2026-11-29T11:40:58Z planning pass: wrote approach, criteria from one model call
- 2026-11-29T11:41:09Z planning pass: scope plugin/lib/graph.html, plugin/lib/sampo/graph.py, plugin/lib/sampo/cpubudget.py, plugin/lib/sampo/cpu.py, plugin/tests/test_graph.py, plugin/tests/test_cpu_budget.py
- 2026-11-29T11:41:12Z lane: ~/.claude/foreman.lanes/T-6604 on foreman/T-6604
- 2026-11-29T11:41:16Z focused
- 2026-11-29T11:41:16Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-29T11:42:46Z set scope=['plugin/lib/graph.html', 'plugin/lib/sampo/graph.py', 'plugin/lib/sampo/cpubudget.py', 'plugin/lib/sampo/cpu.py', 'plugin/tests/test_graph.py', 'plugin/tests/test_cpu_budget.py', 'plugin/lib/sampo/agentnet.py', 'plugin/lib/sampo/cli.py']
- 2026-11-29T11:42:47Z scope widened: agentnet.py (the agent graph model + HTML view, T-3033 step 1: reuses live._calls/lanes and the tool rows) and cli.py (the 'graph agents' action)
- 2026-11-29T11:46:11Z set scope=['plugin/lib/graph.html', 'plugin/lib/sampo/graph.py', 'plugin/lib/sampo/cpubudget.py', 'plugin/lib/sampo/cpu.py', 'plugin/tests/test_graph.py', 'plugin/tests/test_cpu_budget.py', 'plugin/lib/sampo/agentnet.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/serve.py', 'plugin/tests/test_lanes.py']
- 2026-11-29T11:46:12Z scope widened for step 4 (T-3899): lanes.py route() art forces opus in the route mode too; serve.py _routed passes the UI purpose; test_lanes.py gets the t3899 tests
- 2026-11-29T11:49:11Z set scope=['plugin/lib/graph.html', 'plugin/lib/sampo/graph.py', 'plugin/lib/sampo/cpubudget.py', 'plugin/lib/sampo/cpu.py', 'plugin/tests/test_graph.py', 'plugin/tests/test_cpu_budget.py', 'plugin/lib/sampo/agentnet.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/serve.py', 'plugin/tests/test_lanes.py', 'plugin/lib/sampo/models.py', 'plugin/tests/test_models.py']
- 2026-11-29T11:49:11Z scope widened for steps 5 (T-4166): models.py default_engine (claude unless local is served here and parity is measured); test_models.py gets the t4166 tests
- 2026-11-29T11:50:44Z set scope=['plugin/lib/graph.html', 'plugin/lib/sampo/graph.py', 'plugin/lib/sampo/cpubudget.py', 'plugin/lib/sampo/cpu.py', 'plugin/tests/test_graph.py', 'plugin/tests/test_cpu_budget.py', 'plugin/lib/sampo/agentnet.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/serve.py', 'plugin/tests/test_lanes.py', 'plugin/lib/sampo/models.py', 'plugin/tests/test_models.py', 'plugin/lib/fmagentnet.py', 'MASTER.md', 'docs/map/files-lib-5.md']
- 2026-11-29T11:50:44Z scope widened for the T-5105 lesson (MASTER bullet + map entry for the new sampo/agentnet.py): plugin/lib/fmagentnet.py is the old-path shim test_docs needs per bullet (T-2742 convention)
- 2026-11-29T11:51:17Z blocked: Steps 6-7 (T-4167 local default in every session, T-4176 local-first routing for planning/coding/proving/finishing) need the user's call: the standing direction keeps local models off the lane critical path and local models are off on this machine (2026-11-28). Steps 1-5 and 8 are done with evidence.
- 2026-12-03T13:20:40Z scope: plugin/tests/test_context_tax.py appears only because the trunk was merged into the lane (foreman/build...lane does not touch it); not an edit of this task
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6607 [FEATURE M, blocked, 8 steps] Batch: Build on what already exists. Before ma…; Treat the framework itself (its catalog…; After finishing a task, don'…
- T-6599 [FEATURE M, blocked, 8 steps] Batch: **Gate on small models first.** Before …; Treat the smaller local models as a sta…; Treat local-model evaluation…
- T-7026 [FEATURE M, done, 6 steps] Local models build real lanes in shadow, one local-vs-Claude parity record, and the site shows the measured results — lesson: The landi…
- decision 2026-10-30: [revisited: testing cadence] [cites: the user's steer 2026-10-30: standing rules for the rest of the genesis run] [check: pending T-2158] Testing ca…
- the similar finished task took 6 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_budget.py, plugin/tests/test_cpu.py, plugin/tests/test_graph.py
