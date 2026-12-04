---
id: T-6612
type: FEATURE
tier: M
status: blocked
priority: normal
scope: [plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cpubudget.py, plugin/tests/test_train_beside_focus.py, plugin/tests/test_train_worktree_gone.py]
depends_on: []
source: steer
created: 2026-11-26T01:49:34Z
updated: 2026-11-30T02:08:58Z
asked: derived
batch: [T-3137, T-3251, T-3470, T-3669, T-3675, T-3893, T-5505, T-5763]
planned_by: run-plan
plan_verify: [python3 -m pytest -q plugin/tests/test_train_beside_focus.py, python3 -m pytest -q plugin/tests/test_train_worktree_gone.py]
base: 6f55c5dc8d03391ed7d3937f493c0e0f3f4c31e9
base_tree: 40241e8bdea4b167c66d385514260ba4efbcd962
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-11-30T02:06:18Z
plan0_scope: [plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cpubudget.py, plugin/tests/test_train_beside_focus.py, plugin/tests/test_train_worktree_gone.py]
builder_model: haiku
paused_tree: 40241e8bdea4b167c66d385514260ba4efbcd962
---
# Batch: Treat merge latency as an engineering p…; Treat CPU and resource efficiency as a …; Focus on the plugin itself: …
## Raw request
> T-3137: feel free to invent/make new tech to make it so merges can happen very very quickly without the almost hour of verifications and such, but still making sure everything works, and multiple merges at the same time, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3251: how can we make it so what youre doing doesnt eat up the entire CPU, and is much more efficient? without losing speed/quality, and actually even faster
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3470: I meant more of the plugin itself, pushing AI to the limits, also when everything gets mergecd, I want you to run a bunch of agents/reviewers on how we can speed up every process/make it more efficient, etc. so everything is much much faster
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3669: why is it spilling into the terminal like this, and why is the agent not already aware of everything? monitor the other sampo session I have going on this machine, and again, why was this stuff not already fixed
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3675: I dont want every claude.md to have that because its a public plugin, how can we make it my machine specific or smoething? but yes, make sure the AI is aware of everything, and not just specifically CLAUDE
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3893: how can I allow you to manage the session completely, I want you to keep its sampo in sync with whatever you have as the latest, even if it isnt on github yet, etc. and you can drive it to make sure it becomes the best AI assistant, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-5505: also again, why is there so much shit running that the CPU is at 100% use? I thought the goal was to get it to no more than 10% each session, without sacrafising anything, including making it more performant, cost effective, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-5763: And again, I want everything to be super super cheap, fast, efficient, smarter, etc. you can do brainstorms for all of these, and then implement as much as possible within the next 10 hours, without getting stuck in analysis paralysis and micro optimizations instead of genuine useful things and the rest of the queue and cards and skills and moons, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
Reading 1: do T-3137, T-3251, T-3470, T-3669, T-3675, T-3893, T-5505, T-5763 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6612. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3137: Treat merge latency as an engineering problem to solve: when Sampo's merge path takes… works — verify with `pytest -q -k t3137`
- [ ] T-3251: Treat CPU and resource efficiency as a standing requirement on all work in the harness:… works — verify with `pytest -q -k t3251`
- [ ] T-3470: Focus on the plugin itself: push its AI capabilities to the limit, treating the plugin… works — verify with `pytest -q -k t3470`
- [ ] T-3669: When output leaks into the terminal (stray logs, escape codes, tool or agent chatter, or… works — verify with `pytest -q -k t3669`
- [ ] T-3675: Treat the instruction content the user was adding to each CLAUDE.md as machine-specific… works — verify with `pytest -q -k t3675`
- [ ] T-3893: Treat the local working tree, including uncommitted and unpushed changes, as the source… works — verify with `pytest -q -k t3893`
- [ ] T-5505: Treat a session's CPU use as a standing budget: the harness and everything it spawns… works — verify with `pytest -q -k t5505`
- [ ] T-5763: Treat cost, speed, efficiency and quality ("smarter") as standing goals for every part… works — verify with `pytest -q -k t5763`
## Non-goals
## Approach (options → choice → why)
1. use what exists: build on the existing merge path, CPU telemetry, and CLAUDE.md and session-sync code already in the plugin; likely outcome: smallest diff, and tested paths are reused. 2. do less: fix only the merge latency and stray-output items now, and defer the CPU budget and sync items; fails if: T-5505 and T-5763 are closed done with no check actually running. 3. rewrite the merge pipeline as a new parallel queue service; fails if: the rewrite regresses existing merge correctness, and the full gates take longer than the work they save. Choice 1 (72%): reusing the merge path keeps every member's test selector working and avoids rewriting a path that already has tests.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/cli.py, plugin/tests/test_train.py, plugin/tests/test_lane_train.py, plugin/lib/sampo/core.py; past FIXes T-5471, T-5472, T-5475, T-5906, T-6332.
## Execution prompt
## Steps
1. [ ] T-3137: Treat merge latency as an engineering problem to solve: when Sampo's merge path takes…  <- CURRENT
2. [ ] T-3251: Treat CPU and resource efficiency as a standing requirement on all work in the harness:…
3. [ ] T-3470: Focus on the plugin itself: push its AI capabilities to the limit, treating the plugin…
4. [ ] T-3669: When output leaks into the terminal (stray logs, escape codes, tool or agent chatter, or…
5. [ ] T-3675: Treat the instruction content the user was adding to each CLAUDE.md as machine-specific…
6. [ ] T-3893: Treat the local working tree, including uncommitted and unpushed changes, as the source…
7. [ ] T-5505: Treat a session's CPU use as a standing budget: the harness and everything it spawns…
8. [ ] T-5763: Treat cost, speed, efficiency and quality ("smarter") as standing goals for every part…
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:49:34Z created
- 2026-11-29T11:40:59Z planning pass: wrote approach, criteria from one model call
- 2026-11-29T11:41:10Z planning pass: scope plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cpubudget.py, plugin/tests/test_train_beside_focus.py, plugin/tests/test_train_worktree_gone.py
- 2026-11-30T02:06:15Z lane: ~/.claude/foreman.lanes/T-6612 on foreman/T-6612
- 2026-11-30T02:06:18Z focused
- 2026-11-30T02:06:18Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-11-30T02:06:31Z focused
- 2026-11-30T02:08:47Z blocked: Not finishable as one batch: steps 1 (T-3137 merge latency), 3 (T-3470 AI capabilities), 4 (T-3669 terminal spill), 6 (T-3893 local tree as source) and 8 (T-5763 cost/speed/quality goals) name no single done state, so no failing test can pin them; step 2 (T-3251) and 7 (T-5505) overlap the existing CPU budget (cpubudget.py, T-5105; test_cpu_budget.py) and need a concrete surface to change; step 5 (T-3675, machine-specific CLAUDE.md) needs a decision on where the content lives. Checked: plugin tests in scope pass (51 passed: test_cpu_budget, test_train_beside_focus, test_train_worktree_gone); no t3137..t5763 test exists yet. Split into one concrete task per step before retrying the batch; same shape as blocked T-6607, T-6631, T-6599.
- 2026-11-30T02:08:58Z lane removed: ~/.claude/foreman.lanes/T-6612
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6607 [FEATURE M, blocked, 8 steps] Batch: Build on what already exists. Before ma…; Treat the framework itself (its catalog…; After finishing a task, don'…
- T-6631 [FEATURE M, blocked, 8 steps] Batch: Cap the CPU that Sampo and everything i…; CPU is no longer a constraint. Run buil…; Keep Sampo's working state (…
- T-6599 [FEATURE M, blocked, 8 steps] Batch: **Gate on small models first.** Before …; Treat the smaller local models as a sta…; Treat local-model evaluation…
- decision 2026-11-27: [cites: user steer] [check: pending T-7106] Standing: treat the GIL as a design constraint. CPU-bound work uses processes; I/O-bound uses asyncio or…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py; re-ground the plan against them before editing
