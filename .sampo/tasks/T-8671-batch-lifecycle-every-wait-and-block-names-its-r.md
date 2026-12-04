---
id: T-8671
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/blocked.py, plugin/lib/sampo/long.py, plugin/lib/sampo/cli.py, plugin/tests/test_genesis.py, plugin/tests/test_cli.py, plugin/tests/test_blocked_review.py, plugin/tests/test_lanes.py, plugin/lib/sampo/serve.py, plugin/tests/test_parallel.py, plugin/tests/test_serve.py]
depends_on: []
source: user
created: 2026-11-30T06:40:24Z
updated: 2026-12-03T06:33:46Z
asked: derived
batch: [T-8639, T-8070, T-3518, T-8666]
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_lanes -k BuilderChecklist]
lane_branch: foreman/T-8671
base: f17d058778a8d7c24e3772b7c663ae749f04a703
base_tree: d40410c340402c9291e51fefd4ba8555dc3627dc
predict_minutes: 32
predict_attempts: 1
plan0_at: 2026-11-30T17:41:57Z
plan0_scope: [plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/blocked.py, plugin/lib/sampo/long.py]
builder_model: haiku
paused_tree: a0c5cf8528c7c79439750e3985b1f4a4a0d5ad89
run_kept: ~/.claude/foreman.lanes/T-8671
inferred_deps: [T-0352, T-6713, T-6737, T-8396, T-8474]
inferred_why: T-0352: named in its request; T-6713: named in its request; T-6737: named in its request; T-8396: named in its request; T-8474: named in its request
parked_tip: f17d058778a8d7c24e3772b7c663ae749f04a703
parked_for: T-9787
---
# Batch: lifecycle: every wait and block names its reason and limit
## Raw request
> T-8639: FIX: Lane-start deferrals are logged with the limit that binds, then the limits are tuned from the log
>   Ready time is 36.8% of task hours: median wait before a lane exists 19.8 h, 9,187 h in total; in 213 of 226 long waits 4 or more tasks were executing.
>   Cause: serve.py:2134 and lanes.py:6069 defer a lane start without a ledger row, so which limit binds (load gate, PARALLEL_MAX = 3 at serve.py:482, leases, budget) is unknown.
>   Fix: every deferral writes lane_start_deferred with the binding limit and its value; a daily roll-up names the top limit; tune that limit with numbers before and after.
>   Overlaps: T-6410 T-6737 T-8474 T-5081 T-8396.
> CONTEXT: The user asked on 2026-11-29: "And not just failures, but everything, why things took so long, weren't caught, or done quicker, and for cheaper, etc." Mined: the ledger since 2026-11-22 for time (where task hours go), cost (every recorded USD row), escapes (defects a later task found) and rework (repeat rounds, refusals, edits after start). Classes already covered by open tasks got data notes there; the items below are the classes no open task covers. Fix the class, not the instance.
> DONE-WHEN: a deferred start writes one row naming the binding limit, and sampo lane why-waiting prints the roll-up :: python3 plugin/tests/run.py test_serve test_lanes
> T-8070: FIX: the run's slot tally names no reason for wide, group and passed-head holds, so 34 'free' heads looked unexplained (T-8057 review)
> T-3518: CLEAN: 19 tasks blocked over 7 days: T-0418 waits to update foreman-ui to 0.6.1 (it is 0.20.0) and T-0352 waits on a GitHub login to publish the desktop app though github.com/ChaseSunstrom/foreman-desktop exists; recheck each blocked task's reason and drop or unblock
> T-8666: FIX: Every write of blocked carries a reason, shown wherever the task is listed
>   102 blocked intervals (2,435 h) have no recorded reason; blocked is 14.4% of task hours; 19 tasks have been blocked over 7 days (T-3518).
>   Cause: sampo task block asks for a why, but other writers of status blocked (task set, the land, the pilot, the runner) do not, so nothing can re-triage them.
>   Fix: one blocked writer used by every path, which refuses an empty reason (internal callers pass their refusal text); sampo task show, queue and the board print the reason and its age; a one-time back-fill takes each reasonless block's reason from its story or marks it for T-4123's hourly re-check.
>   Overlaps: T-4123 (stale blocks re-checked hourly, in T-6713).
>   DONE-WHEN: setting blocked with no reason is refused on every path and the reason prints in task show :: python3 plugin/tests/run.py test_core test_cli
> CONTEXT: The user asked on 2026-11-30: "And not just small fixes, some but not all, huge batch tasks, etc. Completed quickly, etc. How you can reduce turns, tokens, cost, etc. On yourself and subagents as well, while massively improving quality, etc." This steers brainstorm T-8623 (ideas: research/brainstorm-20261130-001228/ideas.md). The items below are the gaps no open task covers, grounded in the 8-day ledger and transcript mines (2026-11-22 to 11-29). Each joins one of four batches (lead and subagent economy, review and close, lifecycle, escapes caught in the lane) built in parallel lanes and landed in one train. Fix the class, not the instance.
## Interpretation
Reading 1: do T-8639, T-8070, T-3518, T-8666 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8671. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-8639: a deferred start writes one row naming the binding limit, and sampo lane why-waiting prints the roll-up — verify with `python3 plugin/tests/run.py test_serve test_lanes`
- [ ] T-8070: the run's slot tally names a reason for wide, group and passed-head holds, so no 'free' head is unexplained — verify with `python3 plugin/tests/run.py test_lanes -k slot_tally`
- [ ] T-3518: each of the 19 tasks blocked over 7 days has its reason rechecked and is dropped or unblocked — verify with `python3 plugin/tests/run.py test_core -k blocked_over_7_days`
- [ ] T-8666: setting blocked with no reason is refused on every path and the reason prints in task show — verify with `python3 plugin/tests/run.py test_core test_cli`
## Non-goals
## Approach (options → choice → why)
1. use what exists: reuse the ledger writer for the deferral row, and route every blocked write through the existing sampo task block reason check; fails if a writer cannot reach the check without a circular import. 2. do less: fix the deferral logging (T-8639) and the blocked reason (T-8666) only, leaving the stale-block recheck (T-3518) and the slot tally (T-8070) as notes; likely outcome: criterion 3 stays red because the 19 blocked tasks are not rechecked. 3. one new blocked writer with a generated roll-up for all four: fails if a path that sets status blocked bypasses the writer and the refusal test misses it. Choice 1 (60%): the existing writer and check already cover the blocked path, so reuse is cheaper, and the do-less option leaves a named criterion open.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/lib/sampo/hooks.py, plugin/tests/test_evidence_quality.py; past FIXes T-5906, T-5907, T-6332, T-6548, T-6677.
## Execution prompt
## Steps
1. [x] T-8639: Lane-start deferrals are logged with the limit that binds, then the limits are tuned…
2. [x] T-8070: The run's slot tally names no reason for wide, group and passed-head holds, so 34 'free'…
3. [x] T-3518: 19 tasks blocked over 7 days: T-0418 waits to update foreman-ui to 0.6.1 (it is 0.20.0)…
4. [ ] T-8666: Every write of blocked carries a reason, shown wherever the task is listed  <- CURRENT
## Resume here
<!-- auto -->
- 2026-11-30T17:52:10Z step 1/4: T-8639: Lane-start deferrals are logged with the limit that binds, then the limits are tuned…
- git: foreman/T-8671; 8 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/serve.py, plugin/tests/test_blocked_review.py, plugin/tests/test_cli.py, plugin/tests/test_genesis.py, plugin/tests/test_lanes.py, plugin/tests/test_parallel.py
- touched since last checkpoint: plugin/tests/test_parallel.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/tests/test_lanes.py, plugin/lib/sampo/serve.py
## Docs impact
## Verification evidence
- (ac 2) `cd ~/.claude/foreman.lanes/T-8671 && python3 plugin/tests/run.py test_lanes -k slot_tally 2>&1 | grep -v "^$" | tail -25` → ✗ exit 1 · Ran 1 tests in 3.4s (1 jobs, 16 at a time; slowest: SlotTally 1s; cpu 2.0 s) / FAILED (1 classes: test_lanes.SlotTally) [ran] [tree 3578ec508f4a] [world c30dcdb9a4] (2026-11-30T17:47:02Z)
- (ac 2) `timeout 600 python3 plugin/tests/run.py test_lanes -k slot_tally 2>&1 | tail -n 3` → exit 0 · Ran 1 tests in 5.3s (1 jobs, 16 at a time; slowest: SlotTally 1s; cpu 1.9 s) / OK [ran] [tree 237b19f65918] [world c30dcdb9a4] (2026-11-30T17:55:31Z)
- (step 1) `timeout 600 python3 plugin/tests/run.py test_lanes -k slot_tally 2>&1 | tail -n 3` → exit 0 · Ran 1 tests in 5.3s (1 jobs, 16 at a time; slowest: SlotTally 1s; cpu 1.9 s) / OK [ran] [tree 237b19f65918] [world c30dcdb9a4] (2026-11-30T17:55:31Z)
- (ac 2) `timeout 600 python3 plugin/tests/run.py test_lanes -k slot_tally 2>&1 | tail -n 3` → exit 0 · Ran 2 tests in 23.6s (1 jobs, 16 at a time; slowest: SlotTally 1s; cpu 2.5 s; waited 20 s of 24 s wall for a slot (85%), 20 s summed over jobs) / OK [ran] [tree f36ce4c7d7b6] [world c30dcdb9a4] (2026-11-30T17:56:01Z)
- (step 2) `timeout 600 python3 plugin/tests/run.py test_lanes -k slot_tally 2>&1 | tail -n 3` → exit 0 · Ran 2 tests in 23.6s (1 jobs, 16 at a time; slowest: SlotTally 1s; cpu 2.5 s; waited 20 s of 24 s wall for a slot (85%), 20 s summed over jobs) / OK [ran] [tree f36ce4c7d7b6] [world c30dcdb9a4] (2026-11-30T17:56:01Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k slot_tally` → exit 0 · Ran 2 tests in 23.3s (1 jobs, 16 at a time; slowest: SlotTally 1s; cpu 2.4 s; waited 20 s of 23 s wall for a slot (86%), 20 s summed over jobs) / OK [ran] [tree f36ce4c7d7b6] [world c30dcdb9a4] (2026-11-30T17:56:28Z)
- (step 3) `python3 plugin/tests/run.py test_core -k blocked_over_7_days` → exit 0 · Ran 2 tests in 8.5s (1 jobs, 16 at a time; slowest: BlockedOver7Days 1s; cpu 1.8 s; waited 6 s of 8 s wall for a slot (72%), 6 s summed over jobs) / OK [ran] [tree f36ce4c7d7b6] [world c30dcdb9a4] (2026-11-30T17:56:39Z)
## Log
- 2026-11-30T06:40:24Z created
- 2026-11-30T08:30:57Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T08:31:21Z planning pass: scope plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/blocked.py, plugin/lib/sampo/long.py
- 2026-11-30T17:41:55Z lane: ~/.claude/foreman.lanes/T-8671 on foreman/T-8671
- 2026-11-30T17:41:57Z focused
- 2026-11-30T17:41:57Z predicted from its closes: 32 min, 1 attempt(s)
- 2026-11-30T17:45:04Z set scope=['plugin/lib/sampo/core.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/blocked.py', 'plugin/lib/sampo/long.py', 'plugin/lib/sampo/cli.py']
- 2026-11-30T17:45:06Z scope: cli.py (task block/set refusal, T-8666) and the tests it touches: test_cli, test_genesis, test_blocked_review, plus T-8639/T-8070 sites in serve.py and the new roll-up in lanes.py
- 2026-11-30T17:45:14Z set scope=['plugin/lib/sampo/core.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/blocked.py', 'plugin/lib/sampo/long.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_genesis.py']
- 2026-11-30T17:45:15Z set scope=['plugin/lib/sampo/core.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/blocked.py', 'plugin/lib/sampo/long.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_genesis.py', 'plugin/tests/test_cli.py']
- 2026-11-30T17:45:15Z scope: tests test_genesis.py and test_cli.py follow the T-8666 refusal (a legacy reasonless block is planted in the brief, not written through task set)
- 2026-11-30T17:45:57Z set scope=['plugin/lib/sampo/core.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/blocked.py', 'plugin/lib/sampo/long.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_genesis.py', 'plugin/tests/test_cli.py', 'plugin/tests/test_blocked_review.py']
- 2026-11-30T17:48:00Z set scope=['plugin/lib/sampo/core.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/blocked.py', 'plugin/lib/sampo/long.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_genesis.py', 'plugin/tests/test_cli.py', 'plugin/tests/test_blocked_review.py', 'plugin/tests/test_lanes.py']
- 2026-11-30T17:48:00Z scope: plugin/tests/test_lanes.py added: the T-8070 SlotTally regression test lives there
- 2026-11-30T17:48:35Z set scope=['plugin/lib/sampo/core.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/blocked.py', 'plugin/lib/sampo/long.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_genesis.py', 'plugin/tests/test_cli.py', 'plugin/tests/test_blocked_review.py', 'plugin/tests/test_lanes.py', 'plugin/lib/sampo/serve.py', 'plugin/tests/test_parallel.py', 'plugin/tests/test_serve.py']
- 2026-11-30T17:48:35Z scope: serve.py, lanes.py, test_parallel.py, test_serve.py: T-8639 deferral rows and why-waiting, and the T-8070 leak live there
- 2026-11-30T17:56:03Z step 2 (T-8070): a yielded head was tallied free because the tally skipped avoid-minus-yielded while the pool skipped avoid; _held_back now probes each yielded task as a head and tallies its own reason. Reproduction of the 34-free-heads symptom not reproduced; the regression test covers the group-clash yield case
- 2026-11-30T18:10:10Z step 1 verify (test_serve test_lanes): 1218 ran, 1 red: test_serve.PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap asserts 2 fill calls, gets 1. Same red at trunk f17d058778 (detached worktree, removed): not caused by T-8639. Not fixed here.
- 2026-11-30T18:10:13Z blocked: Steps 1-2 code and tests are in, but step 1's verify (test_serve test_lanes) is red on trunk: test_serve.PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap (1 fill call, expects 2) fails identically at f17d058778. Step 3 needs the user: 19 of the 21 remaining 7-day blocks wait on the user (safety holds T-1937/T-1928 and dependents, paid evals, a Windows runner, the user's grant). T-1366 and T-1583 need an environment or design decision. Step 4 verify green except SampoEnvNames (lanes.py FOREMAN_CPU_GATE exclusion), now fixed and rerun green.
- 2026-12-03T06:30:53Z lane removed: ~/.claude/foreman.lanes/T-8671 (branch foreman/T-8671 kept: not merged)
- 2026-12-03T06:33:46Z unblocked
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8697 [FIX L, active, 3 steps] Returned-and-stuck lanes: record why builders stop, measure the backlog honestly — lesson: A read cap that ends the start search must not…
- T-8672 [FIX L, blocked, 6 steps] Batch: escapes caught in the lane: class sweeps, scanner registry, drift lints
- T-8673 [FEATURE M, planned, 4 steps] Batch: lead and subagent context economy
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_builder_wide_check.py, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_close_one_view.py, p…
## Preflight
Changed in scope since this was planned (2026-11-30): plugin/lib/sampo/blocked.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py; re-ground the plan against them before editing
