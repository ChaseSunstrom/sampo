---
id: T-6639
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/away.py, plugin/lib/sampo/loop.py, plugin/lib/sampo/userwords.py, plugin/tests/test_away.py, plugin/tests/test_autonomy_user.py, plugin/tests/test_userwords.py, plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py]
depends_on: []
source: steer
created: 2026-11-26T01:49:55Z
updated: 2026-12-03T06:08:33Z
asked: derived
batch: [T-3318, T-3355, T-3358, T-4104, T-5442, T-5705, T-6199, T-6422]
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_away.py -q, python3 -m pytest plugin/tests/test_autonomy_user.py -q, python3 -m pytest plugin/tests/test_userwords.py -q]
lane_branch: foreman/T-6639
base: 33af694c8309a563bf370099a851daf954382d9b
base_tree: 0608cf726c1f75649a03abbdb37c2d9dd5f16550
predict_minutes: 19
predict_attempts: 1
plan0_at: 2026-11-30T05:15:32Z
plan0_scope: [plugin/lib/sampo/away.py, plugin/lib/sampo/loop.py, plugin/lib/sampo/userwords.py, plugin/tests/test_away.py, plugin/tests/test_autonomy_user.py, plugin/tests/test_userwords.py]
builder_model: haiku
review_tree: 0dfbce33cab0
changes_asked: a28842aebf58b5bcb
changes_asked_at: 2026-11-30T05:24:16Z
changes_asked_tree: 0dfbce33cab0
paused_tree: 9bf0e4cc008664f8980dbfffa6ba2b7afcfbcd54
run_kept: ~/.claude/foreman.lanes/T-6639
parked_tip: 33af694c8309a563bf370099a851daf954382d9b
parked_for: T-9498
builder: 2026-12-03T06:08:33Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# Batch: **Meaning of "X of X":** When the user …; While the user is away, keep working wi…; Never sit idle while work to…
## Raw request
> T-3318: also when I said kalevala of kalevala, I mean where it is another layer on top of kalevala, like the genesis of genesis, and each depth is one of that on one of that, etc. but we will want this to be fast, efficient, and still insane, because otherwise it will take forever, and cost a shit ton of money
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3355: I am going afk, I will want to see a shit ton of things completed by the time I wake up, so feel free to keep running a bunch of agents
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3358: How come youre sitting idle right now and not taking advantage of the open agent slots and such
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-4104: can we have a way to classify everything with jeff? and is it even being used yet? also tasks take forever, there's no point where tasks get reclassified or merged together, everything becomes a task, even small, that has to do the whole process, instead of being added to other ones, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-5442: And stop using the slow ass waiting thing youre doing right now, make the fixes and start using them immediately instead of wasting a ton of time
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-5705: And I dont want you to get stuck in analysis paralysis doing micro optimizations where they're not helpful, and not working on actual things like the cards and what not, and still doing improvements etc. in all areas, and also making sure that new features dont destroy the performance and cost, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-6199: also don't start the kith session on wednesday until all fixes are in place, because you said that session ate way too much, so after these fixes, maybe we need to go through that entire session and improve sampo accordingly, etc. and again, don't just use the most expensive subagents just because, but mainly haiku, etc. and we want to keep improving the quality of their output to match the best models, etc. same with local models, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-6422: How can we prevent logic errors/failures too, and I don't want to force local models where they're not needed, you can use local models to do some things, and to see if they're matching the performance of the frontier, but I want stuff done faster, and they take forever, etc. atleast on my hardware
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
Reading 1: do T-3318, T-3355, T-3358, T-4104, T-5442, T-5705, T-6199, T-6422 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6639. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3318: **Meaning of "X of X":** When the user says "kalevala of kalevala" (or any "X of X"),… works — verify with `pytest -q -k "x_of_x" tests/`
- [ ] T-3355: While the user is away, keep working without waiting for check-ins. Pick up the next… works — verify with `pytest -q -k "away_keep_working" tests/`
- [ ] T-3358: Never sit idle while work toward the user's goal remains. Whenever agent slots or other… works — verify with `pytest -q -k "never_idle" tests/`
- [ ] T-4104: Every incoming unit of work (request, task, subtask, follow-up, finding) is classified… works — verify with `pytest -q -k "classify_incoming" tests/`
- [ ] T-5442: Don't idle on slow waits (sleep loops, repeated polling, blocking on a long command). If… works — verify with `pytest -q -k "no_slow_wait" tests/`
- [ ] T-5705: Balance effort across the whole project. Spend the bulk of each session on real product… works — verify with `pytest -q -k "effort_balance" tests/`
- [ ] T-6199: Do not start the kith session scheduled for Wednesday until every identified fix to… works — verify with `pytest -q -k "kith_wednesday_gate" tests/`
- [ ] T-6422: Treat logic errors and failures as a class to prevent, not just bugs to fix after the… works — verify with `pytest -q -k "logic_error_class" tests/`
## Non-goals
## Approach (options → choice → why)
1. use what exists: run the whole batch through one plan read and one gate run, reusing the existing pytest harness and the -k selectors, with each member's failing tests written first. Fails if: members share a fixture or selector that makes one member's tests pass or fail for another's reason, or the full gate turns up a failure in unrelated code that stalls the batch close. 2. do less: close only the members whose code paths are already clear (T-3318, T-3358, T-5442), and defer T-6199 and T-6422 to a later batch. Likely outcome: two tasks reopen later, and the deferred work costs an extra plan read and gate run. 3. separate per-task plans: plan and gate each of the eight tasks alone. Likely outcome: eight plan reads and eight gate runs, roughly eight times the cost of the batch, with no added correctness. Choice 1 (70%): one plan read and one gate run serve all eight members at the lowest cost. The risk of shared-selector collisions is small and visible in the -k runs, so it can be caught before close.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_hooks.py, CHANGELOG.md, plugin/lib/sampo/hooks.py, plugin/lib/sampo/triggers.py, plugin/tests/test_triggers.py; past FIXes T-6359.
## Execution prompt
## Steps
1. [x] T-3318: **Meaning of "X of X":** When the user says "kalevala of kalevala" (or any "X of X"),…
2. [x] T-3355: While the user is away, keep working without waiting for check-ins. Pick up the next…
3. [x] T-3358: Never sit idle while work toward the user's goal remains. Whenever agent slots or other…
4. [x] T-4104: Every incoming unit of work (request, task, subtask, follow-up, finding) is classified…
5. [x] T-5442: Don't idle on slow waits (sleep loops, repeated polling, blocking on a long command). If…
6. [x] T-5705: Balance effort across the whole project. Spend the bulk of each session on real product…
7. [x] T-6199: Do not start the kith session scheduled for Wednesday until every identified fix to…
8. [x] T-6422: Treat logic errors and failures as a class to prevent, not just bugs to fix after the…
## Resume here
<!-- auto -->
- 2026-11-30T05:25:39Z steps 8/8 done
- git: foreman/T-6639; 8 uncommitted: plugin/lib/sampo/away.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/loop.py, plugin/lib/sampo/userwords.py, plugin/tests/test_autonomy_user.py, plugin/tests/test_away.py, plugin/tests/test_hooks.py, plugin/tests/test_userwords.py
- touched since last checkpoint: plugin/lib/sampo/away.py, plugin/tests/test_away.py, plugin/lib/sampo/userwords.py, plugin/tests/test_userwords.py, plugin/lib/sampo/loop.py, plugin/tests/test_autonomy_user.py, plugin/tests/test_hooks.py, plugin/lib/sampo/hooks.py
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py -k x_of_x` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: XOfX 0s; cpu 1.3 s) / OK [ran] [tree d7cb7b97a2f4] [world c30dcdb9a4] (2026-11-30T05:18:26Z)
- (step 2) `python3 plugin/tests/run.py -k away_keep_working` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: AwayKeepsWorking 0s; cpu 1.4 s) / OK [ran] [tree d7cb7b97a2f4] [world c30dcdb9a4] (2026-11-30T05:18:39Z)
- (step 4) `python3 plugin/tests/run.py -k classify_incoming` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: ClassifyIncoming 0s; cpu 1.3 s) / OK [ran] [tree d7cb7b97a2f4] [world c30dcdb9a4] (2026-11-30T05:18:47Z)
- (step 7) `python3 plugin/tests/run.py -k kith_wednesday_gate` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: KithWednesdayGate 0s; cpu 1.3 s) / OK [ran] [tree d7cb7b97a2f4] [world c30dcdb9a4] (2026-11-30T05:18:54Z)
- (step 3) `python3 plugin/tests/run.py -k never_idle` → exit 0 · Ran 2 tests in 2.5s (2 jobs, 16 at a time; slowest: Stop 1s, LoopBatch 0s; cpu 2.0 s) / OK [ran] [tree 0dfbce33cab0] [world c30dcdb9a4] (2026-11-30T05:19:23Z)
- (step 5) `python3 plugin/tests/run.py -k no_slow_wait` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: PreToolUse 0s; cpu 1.3 s) / OK [ran] [tree 0dfbce33cab0] [world c30dcdb9a4] (2026-11-30T05:19:26Z)
- (step 6) `python3 plugin/tests/run.py -k effort_balance` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: LoopBatch 0s; cpu 1.2 s) / OK [ran] [tree 0dfbce33cab0] [world c30dcdb9a4] (2026-11-30T05:19:28Z)
- (step 8) `python3 plugin/tests/run.py -k logic_error_class` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: LoopBatch 0s; cpu 1.2 s) / OK [ran] [tree 0dfbce33cab0] [world c30dcdb9a4] (2026-11-30T05:19:31Z)
- (step 1) `python3 plugin/tests/run.py -k x_of_x` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: XOfX 0s; cpu 1.3 s) / OK [ran] [tree 9bf0e4cc0086] [world c30dcdb9a4] (2026-11-30T05:43:47Z)
- (step 2) `python3 plugin/tests/run.py -k away_keep_working` → exit 0 · Ran 1 tests in 2.5s (1 jobs, 16 at a time; slowest: AwayKeepsWorking 0s; cpu 1.3 s) / OK [ran] [tree 9bf0e4cc0086] [world c30dcdb9a4] (2026-11-30T05:43:50Z)
- (step 3) `python3 plugin/tests/run.py -k never_idle` → exit 0 · Ran 2 tests in 3.9s (2 jobs, 16 at a time; slowest: Stop 1s, LoopBatch 0s; cpu 1.9 s; left free slots to others: a priority run 1 s of 4 s wall) / OK [ran] [tree 9bf0e4cc0086] [world c30dcdb9a4] (2026-11-30T05:43:55Z)
- (step 4) `python3 plugin/tests/run.py -k classify_incoming` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: ClassifyIncoming 0s; cpu 1.2 s) / OK [ran] [tree 9bf0e4cc0086] [world c30dcdb9a4] (2026-11-30T05:43:58Z)
- (step 5) `python3 plugin/tests/run.py -k no_slow_wait` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: PreToolUse 0s; cpu 1.3 s) / OK [ran] [tree 9bf0e4cc0086] [world c30dcdb9a4] (2026-11-30T05:44:00Z)
- (step 6) `python3 plugin/tests/run.py -k effort_balance` → exit 0 · Ran 1 tests in 2.5s (1 jobs, 16 at a time; slowest: LoopBatch 0s; cpu 1.2 s) / OK [ran] [tree 9bf0e4cc0086] [world c30dcdb9a4] (2026-11-30T05:44:04Z)
- (step 7) `python3 plugin/tests/run.py -k kith_wednesday_gate` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: KithGate 0s; cpu 1.2 s) / OK [ran] [tree 9bf0e4cc0086] [world c30dcdb9a4] (2026-11-30T05:44:06Z)
- (step 8) `python3 plugin/tests/run.py -k logic_error_class` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: LoopBatch 0s; cpu 1.2 s) / OK [ran] [tree 9bf0e4cc0086] [world c30dcdb9a4] (2026-11-30T05:44:09Z)
## Log
- 2026-11-26T01:49:55Z created
- 2026-11-29T11:56:15Z planning pass: wrote approach, criteria from one model call
- 2026-11-29T11:56:22Z planning pass: scope plugin/lib/sampo/away.py, plugin/lib/sampo/loop.py, plugin/lib/sampo/userwords.py, plugin/tests/test_away.py, plugin/tests/test_autonomy_user.py, plugin/tests/test_userwords.py
- 2026-11-30T05:15:30Z lane: ~/.claude/foreman.lanes/T-6639 on foreman/T-6639
- 2026-11-30T05:15:32Z focused
- 2026-11-30T05:15:32Z predicted from its closes: 19 min, 1 attempt(s)
- 2026-11-30T05:15:45Z focused
- 2026-11-30T05:18:03Z set scope=['plugin/lib/sampo/away.py', 'plugin/lib/sampo/loop.py', 'plugin/lib/sampo/userwords.py', 'plugin/tests/test_away.py', 'plugin/tests/test_autonomy_user.py', 'plugin/tests/test_userwords.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_hooks.py']
- 2026-11-30T05:18:06Z scope widened: hooks.py + test_hooks.py for T-5442 (the existing _wait_loop guard; a lone foreground sleep of 30 s or more is the same idle wait)
- 2026-11-30T05:44:22Z blocked: Criteria pass as unit tests (8 of 8 selectors OK, step evidence recorded on the final code), but 6 of 8 are not reachable in production: no caller for keep_working/fill_slots (T-3355, T-3358), classify_incoming (T-4104), effort_balance (T-5705), sweep_class (T-6422), of_of (T-3318). kith_may_start (T-6199) has no kith code in this repo. Left uncommitted in the lane; wiring is the follow-up. Pre-existing red on base, not mine: ship_waits, moons_scale, drive_wait, drive_wait_requeue.
- 2026-12-03T06:04:54Z lane removed: ~/.claude/foreman.lanes/T-6639 (branch foreman/T-6639 kept: not merged)
- 2026-12-03T06:06:23Z unblocked
- 2026-12-03T06:08:33Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6639.builder.md
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6607 [FEATURE M, blocked, 8 steps] Batch: Build on what already exists. Before ma…; Treat the framework itself (its catalog…; After finishing a task, don'…
- T-6599 [FEATURE M, blocked, 8 steps] Batch: **Gate on small models first.** Before …; Treat the smaller local models as a sta…; Treat local-model evaluation…
- T-6631 [FEATURE M, blocked, 8 steps] Batch: Cap the CPU that Sampo and everything i…; CPU is no longer a constraint. Run buil…; Keep Sampo's working state (…
- decision 2026-10-30: [revisited: testing cadence] [cites: the user's steer 2026-10-30: standing rules for the rest of the genesis run] [check: pending T-2158] Testing ca…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_away.py, plugin/tests/test_loop.py, plugin/tests/test_userwords.py
