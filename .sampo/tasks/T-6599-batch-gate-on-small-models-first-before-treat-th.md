---
id: T-6599
type: FEATURE
tier: M
status: blocked
priority: normal
scope: [.sampo/README.md]
depends_on: []
source: steer
created: 2026-11-26T01:49:25Z
updated: 2026-11-27T09:39:17Z
asked: derived
batch: [T-3012, T-3481, T-3745, T-3901, T-4129, T-4159, T-4225, T-4423]
plan_verify: [fm check]
builder_model: haiku
predict_minutes: 21
predict_attempts: 1
plan0_at: 2026-11-27T09:06:40Z
plan0_scope: [.sampo/README.md]
review_freed: 2026-11-27T09:28:57Z
base: 81bedeeafb67c141d702f7b4eac5247ff9262d9d
base_tree: b458449c9f79db72de6acec0d3958168bf469b15
paused_tree: b458449c9f79db72de6acec0d3958168bf469b15
---
# Batch: **Gate on small models first.** Before …; Treat the smaller local models as a sta…; Treat local-model evaluation…
## Raw request
> T-3012: and if the "smaller" models work with that compression and whatever, we can try the humungous frontier open source ones down to one thats runnable on a single gpu like what I have
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3481: and keep using the smaller local models, analyzing their behavior and keep improving Sampo to have their abilities match yours completely too
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3745: and also test local models on SWE/terminal bench with sampo too, and improve smapo based on their behaviour
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3901: please also monitor usage and control that session accordingly , and remember to keep improving Sampo based on it and local models behavior, etc. I still want it to keep super improving and such, but I don't want all of the weekly usage to get burned
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-4129: you can turn ponytail off for this project, and it shouldn't matter how long the session runs, sampo should be good enough to where it doesn't matter, but it feels like youre being held back
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-4159: and don't burn any usage anymore either, with claude agents, feel free to do whatever with the local models, but don't waste claude usage
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-4225: Also please turn off ponytail here, if it makes your output worse, same with on jqrvis
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-4423: I think a really good way of testing the local models abilities is by checking out old versions of sampo and adding features and whatever completely autonomously
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
Reading 1: do T-3012, T-3481, T-3745, T-3901, T-4129, T-4159, T-4225, T-4423 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6599. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3012: **Gate on small models first.** Before scaling up, run the compression method on the… works
- [ ] T-3481: Treat the smaller local models as a standing part of Sampo's development loop. Run real… works
- [ ] T-3745: Treat local-model evaluation as a standing part of Sampo's development: run locally… works
- [ ] T-3901: Before starting each unit of work, and at regular points during long sessions, read… works
- [ ] T-4129: Turn ponytail off for this project only, in the project-level config. Leave global… works
- [ ] T-4159: Treat Claude usage (tokens, subagents, API spend) as a scarce resource. Never spend it… works
- [ ] T-4225: In this project/workspace only, turn off the two named add-ons, "ponytail" and "jqrvis"… works
- [ ] T-4423: Treat "check out an old Sampo version and have the local model add a feature fully… works
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
Blast radius (sampo graph blast): unknown, no co-change history for .sampo/README.md.
## Execution prompt
## Steps
1. [ ] T-3012: **Gate on small models first.** Before scaling up, run the compression method on the…
2. [ ] T-3481: Treat the smaller local models as a standing part of Sampo's development loop. Run real…
3. [ ] T-3745: Treat local-model evaluation as a standing part of Sampo's development: run locally…
4. [x] T-3901: Before starting each unit of work, and at regular points during long sessions, read…
5. [x] T-4129: Turn ponytail off for this project only, in the project-level config. Leave global…
6. [x] T-4159: Treat Claude usage (tokens, subagents, API spend) as a scarce resource. Never spend it…
7. [x] T-4225: In this project/workspace only, turn off the two named add-ons, "ponytail" and "jqrvis"…
8. [ ] T-4423: Treat "check out an old Sampo version and have the local model add a feature fully…  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
- (step 5) `grep -n '"ponytail@ponytail"' ~/.claude/foreman/.claude/settings.local.json && grep -c 'ponytail@ponytail": true' ~/.claude/settings.json | grep -qx 0 || echo 'global still on (expected, untouched)'` → exit 0 · 3:    "ponytail@ponytail": false, / global still on (expected, untouched) [ran] [tree 898d22363cd6] [world c30dcdb9a4] (2026-11-27T09:07:58Z)
- (step 7) `n=$(grep -rIli jqrvis ~/.claude/foreman/.claude ~/.claude/settings.json ~/.claude/settings.local.json ~/.claude/plugins/installed_plugins.json ~/.claude/foreman/.sampo/README.md 2>/dev/null | wc -l); echo "jqrvis hits in project + user config: $n"; test $n -eq 0` → exit 0 · jqrvis hits in project + user config: 0 [ran] [tree 898d22363cd6] [world c30dcdb9a4] (2026-11-27T09:08:46Z)
- (step 4) `sampo decide --list -n 5 2>/dev/null | grep -q 'Standing: read the task brief and check Claude usage'` → exit 0 · (no output) [ran] [tree 898d22363cd6] [world c30dcdb9a4] (2026-11-27T09:09:00Z)
- (step 6) `sampo decide --list -n 5 2>/dev/null | grep -q 'never burn Claude usage on work local models'` → exit 0 · (no output) [ran] [tree 898d22363cd6] [world c30dcdb9a4] (2026-11-27T09:09:01Z)
- (step 4) `sampo decide --list -n 5 2>/dev/null | grep -q 'Standing: read the task brief and check Claude usage'` → exit 0 · (no output) [ran] [tree b458449c9f79] [world c30dcdb9a4] (2026-11-27T09:37:23Z)
- (step 5) `grep -n '"ponytail@ponytail"' ~/.claude/foreman/.claude/settings.local.json && grep -c 'ponytail@ponytail": true' ~/.claude/settings.json | grep -qx 0 || echo 'global still on (expected, untouched)'` → exit 0 · 3:    "ponytail@ponytail": false, / global still on (expected, untouched) [ran] [tree b458449c9f79] [world c30dcdb9a4] (2026-11-27T09:37:24Z)
- (step 6) `sampo decide --list -n 5 2>/dev/null | grep -q 'never burn Claude usage on work local models'` → exit 0 · (no output) [ran] [tree b458449c9f79] [world c30dcdb9a4] (2026-11-27T09:37:24Z)
- (step 7) `n=$(grep -rIli jqrvis ~/.claude/foreman/.claude ~/.claude/settings.json ~/.claude/settings.local.json ~/.claude/plugins/installed_plugins.json ~/.claude/foreman/.sampo/README.md 2>/dev/null | wc -l); echo "jqrvis hits in project + user config: $n"; test $n -eq 0` → exit 0 · jqrvis hits in project + user config: 0 [ran] [tree b458449c9f79] [world c30dcdb9a4] (2026-11-27T09:38:56Z)
## Log
- 2026-11-26T01:49:25Z created
- 2026-11-27T04:54:08Z planning pass: scope .sampo/README.md
- 2026-11-27T09:06:31Z lane: ~/.claude/foreman.lanes/T-6599 on foreman/T-6599
- 2026-11-27T09:06:40Z focused
- 2026-11-27T09:06:40Z predicted from its closes: 21 min, 1 attempt(s)
- 2026-11-27T09:06:45Z focused
- 2026-11-27T09:08:52Z hardware (T-3012 step 1): RTX 5070 Ti 16303 MiB, 12408 MiB already used by another process (~3.9 GiB free), driver 620.73.04, 60 GB RAM (35 GB available), 49 GB free on / (95% used): the ladder cannot run here until the other GPU user frees VRAM
- 2026-11-27T09:09:07Z blocked: Partly done, 4 of 8 members. Done with evidence: T-4129 (ponytail already off in the project's settings.local.json, global untouched), T-4225 (jqrvis is in no config here, nothing changed), T-3901 and T-4159 (standing rule recorded as one decision; it lacks a --check, so sampo doctor flags it). Not done: T-3012 step 1 (the GPU has ~3.9 GiB free because another process holds 12.4 GiB, so the compression gate and the model ladder can't run; hardware measured and logged), T-3481 and T-3745 (trace analysis and SWE/terminal bench on local models: multi-day eval programmes, not started), T-4423 (old-version feature trials: not started). Split the four open members into their own tasks before retrying.
- 2026-11-27T09:09:21Z lane removed: ~/.claude/foreman.lanes/T-6599
- 2026-11-27T09:29:06Z unblocked: blocked review: capacity is never a block (the reason read as capacity only, 95%)
- 2026-11-27T09:36:33Z lane: ~/.claude/foreman.lanes/T-6599 on foreman/T-6599
- 2026-11-27T09:36:39Z focused
- 2026-11-27T09:36:44Z focused
- 2026-11-27T09:39:06Z blocked: Partly done, 4 of 8 members, with fresh evidence on this tree (steps 4-7 re-run): T-3901 and T-4159 (one standing decision, recorded without a --check so sampo doctor flags it), T-4129 (ponytail off in the project's settings.local.json, global untouched), T-4225 (jqrvis in no config here). Not done: T-3012 step 1 (the compression gate and model ladder: the GPU now has ~12.9 GiB free, so the earlier VRAM block is gone, but the gate needs pass criteria set and a run, and the disk is 95% full with 48 GB free before any model download; not started). T-3481 and T-3745 (trace analysis and SWE/terminal bench on local models: multi-day eval programmes; not started). T-4423 (old-version feature trials; not started). The four open members stay captured as their own records (batched_in T-6599); split them into their own tasks before retrying.
- 2026-11-27T09:39:17Z lane removed: ~/.claude/foreman.lanes/T-6599; ended 2 leftover processes: python3
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6639 [FEATURE M, planned, 8 steps] Batch: **Meaning of "X of X":** When the user …; While the user is away, keep working wi…; Never sit idle while work to…
- T-6616 [RESEARCH M, blocked, 6 steps] Batch: Improve the hooks: sampo mission + samp…; Improve fm code: sampo mission + sampo …; Improve fm: sampo mission + …
- T-6604 [FEATURE M, planned, 8 steps] Batch: Build a graph / neural-net-style visual…; **Target:** With 100 active subagents a…; Treat roughly 10% CPU as the…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: plugin/tests/test_code_tui.py, plugin/tests/test_fixes.py, plugin/tests/test_guard_sampo.py, plugin/tests/test_lane_train.py, plugin/tests/test_lanes.py, plugin/tests/test_parallel.py, plugin/tests/t…
