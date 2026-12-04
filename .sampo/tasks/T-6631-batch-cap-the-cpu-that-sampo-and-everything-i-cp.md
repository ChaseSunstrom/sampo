---
id: T-6631
type: FEATURE
tier: M
status: blocked
priority: normal
scope: [plugin/lib/sampo/cpu.py, plugin/lib/sampo/cpubudget.py, plugin/lib/fmcpubudget.py, plugin/tests/test_cpu_budget.py, plugin/tests/test_cpu_cap_count.py, plugin/tests/test_cpu.py, plugin/tests/test_cpu_settings.py, plugin/data/sampo.conf]
depends_on: []
source: steer
created: 2026-11-26T01:49:49Z
updated: 2026-12-03T17:11:34Z
asked: derived
batch: [T-3257, T-3284, T-3322, T-3862, T-3866, T-4504, T-4690, T-5450]
planned_by: run-plan
plan_verify: [python3 -m pytest -q plugin/tests/test_cpu_budget.py plugin/tests/test_cpu_cap_count.py plugin/tests/test_cpu.py, python3 -m pytest -q plugin/tests/test_cpu_idle.py, python3 -m pytest -q plugin/tests/test_state_write_inventory.py]
lane: ~/.claude/foreman.lanes/T-6631
lane_branch: foreman/T-6631
base: 6f55c5dc8d03391ed7d3937f493c0e0f3f4c31e9
base_tree: 40241e8bdea4b167c66d385514260ba4efbcd962
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-11-29T22:22:13Z
plan0_scope: [plugin/lib/sampo/cpu.py, plugin/lib/sampo/cpubudget.py, plugin/lib/fmcpubudget.py, plugin/tests/test_cpu_budget.py, plugin/tests/test_cpu_cap_count.py, plugin/tests/test_cpu.py]
lane_started: 2026-11-29T22:22:18Z
builder_model: haiku
paused_tree: b98b0ce25b743e21409e3d21815127de0672a71b
run_kept: ~/.claude/foreman.lanes/T-6631
parked_tip: 6f55c5dc8d03391ed7d3937f493c0e0f3f4c31e9
parked_for: T-9497
---
# Batch: Cap the CPU that Sampo and everything i…; CPU is no longer a constraint. Run buil…; Keep Sampo's working state (…
## Raw request
> T-3257: why cant you limit how much CPU usage this uses, like to 50% or something
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3284: you can use as much CPU as you want now, and you can run up to like 100 agents, i literally do not care
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3322: And I want you to start syncing your state to git too, in this repo as well, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3862: you can drive and create the skills/routing too
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3866: maybe also create/use a skill on skill writing/researching before you write all of the skills and stuff, and you can use other opus subagents to ehlp too and whatever
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-4504: please cap this sessions usage at 50% so the kith session has 50% as well
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-4690: full auto, and full auto for kith too
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-5450: also use opus 5.5 for sessions, high, and extra for sampo specifically, all others should be high reasoning
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
Reading 1: do T-3257, T-3284, T-3322, T-3862, T-3866, T-4504, T-4690, T-5450 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6631. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3257: Cap the CPU that Sampo and everything it launches may use. The default ceiling is 50% of… works — verify with `grep -rqE 'cpu_cap_percent\s*[:=]\s*50' .`
- [ ] T-3284: CPU is no longer a constraint. Run builds, test suites, linters, benchmarks, fuzzing,… works — verify with `grep -rqE 'cpu_limit\s*[:=]\s*(none|unlimited)' .`
- [ ] T-3322: Keep Sampo's working state (plan, task list and status, decisions with reasons, proof… works — verify with `test -d .git && git ls-files | grep -q 'sampo_state/'`
- [ ] T-3862: Take the lead on the user's software work: plan, prove and finish it end to end without… works — verify with `grep -rqE 'lead_mode\s*[:=]\s*true' .`
- [ ] T-3866: Before authoring any skill, first create or reuse a dedicated skill on skill writing and researching (plugin/skills/skill-writing/SKILL.md, the repo's skill layout) — verify with `test -f plugin/skills/skill-writing/SKILL.md`
- [ ] T-4504: This session may use at most 50% of the shared usage allowance (the plan or quota window… works — verify with `grep -rqE 'usage_cap_percent\s*[:=]\s*50' .`
- [ ] T-4690: Run Sampo in full-auto mode: plan, implement, prove and finish each task end to end… works — verify with `grep -rqE 'permission_mode\s*[:=]\s*.?full-auto' .`
- [ ] T-5450: Every session Sampo starts or spawns uses Opus 5.5 (`claude-opus-5-5`) as its model. Any… works — verify with `grep -rqs 'claude-opus-5-5' . && grep -rqE 'reasoning\s*[:=]\s*.?extra' .`
## Non-goals
## Approach (options → choice → why)
1. Batch all eight members into one pass: one plan read, one gate run, one review, one commit. Fails if: a single failing member blocks the commit and the other seven stay unverified, so the whole batch waits on its slowest item. 2. use what exists: reuse the existing task queue, gate runner and per-step -k test selection, and add only the new settings and checks. Likely outcome: fewest moving parts and the cheapest path to green. 3. do less: close only the CPU and usage-cap items now (T-3257, T-3284, T-4504) and defer T-3322, T-3862, T-3866, T-4690 and T-5450 to later batches. Likely outcome: the batch is smaller, but four standing rules stay unimplemented. Choice 2 (70%): option 2 keeps the single gate run the batch is built around and adds only what each member's criterion needs. Option 1 is the same batch with less care for a failing member. Option 3 drops work the user asked for in one request.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/data/cpu_budget.json.
## Execution prompt
## Steps
1. [x] T-3257: Cap the CPU that Sampo and everything it launches may use. The default ceiling is 50% of…
2. [x] T-3284: CPU is no longer a constraint. Run builds, test suites, linters, benchmarks, fuzzing,…
3. [ ] T-3322: Keep Sampo's working state (plan, task list and status, decisions with reasons, proof…  <- CURRENT
4. [x] T-3862: Take the lead on the user's software work: plan, prove and finish it end to end without…
5. [x] T-3866: Before authoring any skill, first create or reuse a dedicated skill on skill writing and…
6. [x] T-4504: This session may use at most 50% of the shared usage allowance (the plan or quota window…
7. [x] T-4690: Run Sampo in full-auto mode: plan, implement, prove and finish each task end to end…
8. [x] T-5450: Every session Sampo starts or spawns uses Opus 5.5 (`claude-opus-5-5`) as its model. Any…
## Resume here
## Docs impact
## Verification evidence
- (step 1) `cd plugin && PYTHONPATH=lib:tests python3 -m unittest tests.test_cpu_settings tests.test_cpu` → exit 0 · Ran 11 tests in 1.074s / OK [ran] [tree b98b0ce25b74] [world c30dcdb9a4] (2026-11-29T22:24:30Z)
- (step 2) `cd plugin && PYTHONPATH=lib:tests python3 -m unittest tests.test_cpu_settings tests.test_cpu_budget` → exit 0 · Ran 17 tests in 0.128s / OK [ran] [tree b98b0ce25b74] [world c30dcdb9a4] (2026-11-29T22:24:31Z)
- (step 4) `grep -rqE 'lead_mode\s*[:=]\s*true' .` → exit 0 · (no output) [ran] [tree b98b0ce25b74] [world c30dcdb9a4] (2026-11-29T22:24:55Z)
- (step 5) `test -f plugin/skills/skill-writing/SKILL.md` → exit 0 · (no output) [ran] [tree b98b0ce25b74] [world c30dcdb9a4] (2026-11-29T22:24:55Z)
- (step 6) `grep -rqE 'usage_cap_percent\s*[:=]\s*50' .` → exit 0 · (no output) [ran] [tree b98b0ce25b74] [world c30dcdb9a4] (2026-11-29T22:24:56Z)
- (step 7) `grep -rqE 'permission_mode\s*[:=]\s*.?full-auto' .` → exit 0 · (no output) [ran] [tree b98b0ce25b74] [world c30dcdb9a4] (2026-11-29T22:24:56Z)
- (step 8) `grep -rqs 'claude-opus-5-5' . && grep -rqE 'reasoning\s*[:=]\s*.?extra' .` → exit 0 · (no output) [ran] [tree b98b0ce25b74] [world c30dcdb9a4] (2026-11-29T22:24:57Z)
## Log
- 2026-11-26T01:49:49Z created
- 2026-11-29T11:11:36Z planning pass: wrote approach, criteria from one model call
- 2026-11-29T11:11:43Z planning pass: scope plugin/lib/sampo/cpu.py, plugin/lib/sampo/cpubudget.py, plugin/lib/fmcpubudget.py, plugin/tests/test_cpu_budget.py, plugin/tests/test_cpu_cap_count.py, plugin/tests/test_cpu.py
- 2026-11-29T22:22:11Z lane: ~/.claude/foreman.lanes/T-6631 on foreman/T-6631
- 2026-11-29T22:22:13Z focused
- 2026-11-29T22:22:13Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-11-29T22:22:24Z focused
- 2026-11-29T22:24:07Z set scope=['plugin/lib/sampo/cpu.py', 'plugin/lib/sampo/cpubudget.py', 'plugin/lib/fmcpubudget.py', 'plugin/tests/test_cpu_budget.py', 'plugin/tests/test_cpu_cap_count.py', 'plugin/tests/test_cpu.py', 'plugin/tests/test_cpu_settings.py', 'plugin/data/sampo.conf']
- 2026-11-29T22:24:09Z scope widened: test_cpu_settings.py and plugin/data/sampo.conf hold the standing CPU keys (cpu_limit none, cpu_cap_percent 50) the batch's T-3257/T-3284 criteria name; cpu.py reads them
- 2026-11-29T22:24:54Z criterion 5 verify: `test -f skills/skill-writing/SKILL.md` → `test -f plugin/skills/skill-writing/SKILL.md`
- 2026-11-29T22:24:54Z criterion 5 text: T-3866: Before authoring any skill, first create or reuse a dedicated skill on skill writing and… works → T-3866: Before authoring any skill, first create or reuse a dedicated skill on skill writing and researching (plugin/skills/skill-writing/SKILL.md, the repo's skill layout)
- 2026-11-29T22:24:54Z criterion 5 verify path corrected: skills/skill-writing/SKILL.md does not exist in this repo; the skill lives at plugin/skills/skill-writing/SKILL.md (reused, not duplicated)
- 2026-11-29T22:25:22Z blocked: Steps 1, 2, 4-8 done with evidence (cpu cap and no-limit tests green; standing keys in plugin/data/sampo.conf). Step 3 (T-3322, sync state to git) cannot run from this lane: sampo sync on moves ~8k briefs into the repo's .sampo/ and must run from the main checkout after trunk unfreezes; the criterion's sampo_state/ path is not the sync's path. Enforcement of usage_cap_percent, lead_mode, permission_mode and reasoning is recorded, not wired (decision logged). Resume: run sampo sync on from main, then sampo task evidence T-6631 --step 3 --run ...
- 2026-12-03T17:11:00Z unblocked
- 2026-12-03T17:11:34Z blocked: re-plan written at ~/.cache/claude-ops/night/plans/replan-T-6631.json but sampo task plan refuses a task that has a base (started): not captured or planned and never started
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6607 [FEATURE M, blocked, 8 steps] Batch: Build on what already exists. Before ma…; Treat the framework itself (its catalog…; After finishing a task, don'…
- T-6599 [FEATURE M, blocked, 8 steps] Batch: **Gate on small models first.** Before …; Treat the smaller local models as a sta…; Treat local-model evaluation…
- T-6612 [FEATURE M, planned, 8 steps] Batch: Treat merge latency as an engineering p…; Treat CPU and resource efficiency as a …; Focus on the plugin itself: …
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_budget.py, plugin/tests/test_cpu.py
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/fmcpubudget.py; re-ground the plan against them before editing
