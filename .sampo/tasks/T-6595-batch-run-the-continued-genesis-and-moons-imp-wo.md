---
id: T-6595
type: FEATURE
tier: M
status: blocked
priority: normal
scope: [.sampo/README.md]
depends_on: []
source: steer
created: 2026-11-26T01:49:23Z
updated: 2026-11-27T05:36:41Z
asked: derived
batch: [T-2902, T-2905, T-3267, T-3840, T-5057, T-6087, T-6099, T-6421]
plan_verify: [python3 -m pytest -q]
builder_model: haiku
base: 920421295ab56e8e101f0adda4866f7fcb1b7c4b
base_tree: 22ae5921c7d6006bc79c84a4c51e9f11b6ef5a4c
predict_minutes: 26
predict_attempts: 1
plan0_at: 2026-11-27T04:54:43Z
plan0_scope: [.sampo/README.md]
paused_tree: 22ae5921c7d6006bc79c84a4c51e9f11b6ef5a4c
---
# Batch: Run the continued genesis and moons imp…; Work autonomously and continuously on t…; Delegate freely: spawn many …
## Raw request
> T-2902: can you run the continued genesis/moons implementations along side it? so its not just that stuff? feel free to do tons of stuff in parallel
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-2905: keep recursively improving genesis/moons at the same time while building on top of them too, etc. fully autonomous, don't ask me anything, I want to see major progress in the morning
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3267: feel free to use 10s of subagents, and have them work on moons that will allow editing/making changes to Sampo easier/better, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3840: and that's partly why I wanted to do genesis/kalevala, so everything can recursively self improve, and keep improving its own framework and process while being made, in every aspect, knowing everything, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-5057: also feel free to keep using a shit ton of subagents continuously to get everything done, etc. and super improving, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-6087: can you try to use local models and JARVIS as much as possible? one, because usage is running low, and also, we want to make sure they match the same quality as you, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-6099: and try to use haiku for everything instead of sonnet, so we can get more done with the little usage we have left, and for every single failure/possible failure, have automations or something in place so stuff like that doesn't happen again, and cost is saved, and performance, and its faster, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-6421: And using the cheapest models possible, etc. and instead of running a ton of reviewer rounds, try to make everything get one-shotted as much as possible, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
Reading 1: do T-2902, T-2905, T-3267, T-3840, T-5057, T-6087, T-6099, T-6421 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6595. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-2902: Run the continued genesis and moons implementation workstreams concurrently with the… works
- [ ] T-2905: Work autonomously and continuously on two tracks at the same time: improving the… works
- [ ] T-3267: Delegate freely: spawn many parallel subagents (tens are allowed) whenever work splits… works
- [ ] T-3840: Treat genesis/kalevala as a self-improving system. While building any part of it, also… works
- [ ] T-5057: Delegate to subagents by default. Spawn as many as the work can use, and run independent… works
- [ ] T-6087: Route work to local models and JARVIS first: for each task (drafting, code generation,… works
- [ ] T-6099: Default every model choice in Sampo's work to the cheapest capable tier (Haiku,… works
- [ ] T-6421: Route every task to the cheapest model that can plausibly do it correctly (e.g.… works
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
Blast radius (sampo graph blast): unknown, no co-change history for .sampo/README.md.
## Execution prompt
## Steps
1. [ ] T-2902: Run the continued genesis and moons implementation workstreams concurrently with the…  <- CURRENT
2. [ ] T-2905: Work autonomously and continuously on two tracks at the same time: improving the…
3. [ ] T-3267: Delegate freely: spawn many parallel subagents (tens are allowed) whenever work splits…
4. [ ] T-3840: Treat genesis/kalevala as a self-improving system. While building any part of it, also…
5. [ ] T-5057: Delegate to subagents by default. Spawn as many as the work can use, and run independent…
6. [ ] T-6087: Route work to local models and JARVIS first: for each task (drafting, code generation,…
7. [ ] T-6099: Default every model choice in Sampo's work to the cheapest capable tier (Haiku,…
8. [ ] T-6421: Route every task to the cheapest model that can plausibly do it correctly (e.g.…
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:49:23Z created
- 2026-11-27T04:53:59Z planning pass: scope .sampo/README.md
- 2026-11-27T04:54:36Z lane: ~/.claude/foreman.lanes/T-6595 on foreman/T-6595
- 2026-11-27T04:54:43Z focused
- 2026-11-27T04:54:43Z predicted from its closes: 26 min, 1 attempt(s)
- 2026-11-27T04:54:48Z focused
- 2026-11-27T05:06:23Z blocked: Cannot close: 8 directive criteria with no verify command; no code change made; T-6087 needs the user's call (local-first default vs 2026-11-25 locals-off-critical-path); the lanes/parallel suite has 5 failures on the untouched base (test_lanes RecoverAfterStop, test_parallel no-progress blocked, 3 more not shown in output)
- 2026-11-27T05:36:41Z lane removed: ~/.claude/foreman.lanes/T-6595
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7026 [FEATURE M, active, 6 steps] Local models build real lanes in shadow, one local-vs-Claude parity record, and the site shows the measured results
- T-6639 [FEATURE M, planned, 8 steps] Batch: **Meaning of "X of X":** When the user …; While the user is away, keep working wi…; Never sit idle while work to…
- T-6607 [FEATURE M, planned, 8 steps] Batch: Build on what already exists. Before ma…; Treat the framework itself (its catalog…; After finishing a task, don'…
- decision 2026-10-30: [revisited: testing cadence] [cites: the user's steer 2026-10-30: standing rules for the rest of the genesis run] [check: pending T-2158] Testing ca…
- likely tests for the scope: plugin/tests/test_code_tui.py, plugin/tests/test_fixes.py, plugin/tests/test_guard_sampo.py, plugin/tests/test_lane_train.py, plugin/tests/test_lanes.py, plugin/tests/test_parallel.py, plugin/tests/t…
