---
id: T-8379
type: PERFORMANCE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/serve.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanes.py, plugin/tests/test_serve.py]
depends_on: []
source: user
created: 2026-11-29T23:27:06Z
updated: 2026-12-02T09:48:37Z
asked: derived
batch: [T-7043, T-7419]
inferred_deps: [T-7031]
inferred_why: T-7031: named in its request
---
# Batch: Stop the rework loop. Since 2026-11-22,…; Stuck-lane classifier and action table:…
## Raw request
> T-7043: PERF: Stop the rework loop. Since 2026-11-22, 168 tasks logged 417 rework events (lane_recover, changes_asked, pilot_changes, lane_train_red); 34 tasks (20%) carry half of them, up to 16 on one task. From a task's 3rd rework, it gets no more same-size rounds: split it on the plan's step files (T-7031 --split), or escalate the model (T-6101), or replan from the failure text, chosen by the failure class. Add rework per landed lane to sampo lane stats and to the cost ratchet, so the effect is measured. DONE-WHEN: a fixture task with 3 recorded reworks is routed to a split/escalate/replan instead of a 4th builder round; lane stats prints rework per landed lane
> T-7419: PERF: Stuck-lane classifier and action table: one pass in the runner sorts every returned, unlanded lane into one cause (pilot not started, changes asked, dirty tree, blocked, recovery cap, exception dead-end, close field missing, leftovers, empty NUMBERS, conflict, waits on a blocked base) and takes that cause's action (resume the builder with the reason, re-pilot, fill the field, recover, file a task); `sampo lane stuck` prints the table with counts and ages. DONE-WHEN: a fixture of one lane per cause gets the right action each, and no lane sits in "other" @plugin/lib/sampo/serve.py
> CONTEXT: User 2026-11-27: "why is landing taking so long? and how can we make it so the runner/pilot can capture tasks on their own and such? literally everything possible, etc."
> CONTEXT: Measured 2026-11-27: builder-done to on trunk median 39.97 h, p90 136 h; 53 lanes returned and not landed, 16 parked past 2 h, 100 at the pilot stage; the runner says every minute "7 slot(s) free, none filled; 138 waits on an unlanded lane's files". Causes: A pilot refused closed tasks (T-7414), B take-back gaps (T-7386; blocked and capped lanes still get no action), C ~52 hand closes (T-7329, T-7411, T-6137, T-7044), D EXCEPTION_TRIES dead-ends, E denied lens reads (T-7418), F empty NUMBERS. Every one was found by the lead reading logs hours or days later.
> CONTEXT: Brainstorm record: research brainstorm-20261127 (266 ideas, 6 lenses, 4 rounds). Existing pieces to build on, not duplicate: eco.capture_once (core.py ~9120, repeat-exception andon), watchdog.hoist (stage alarms), lanepilot's deferred out-of-scope findings, train_base_red captures.
> MUST: everything general (any repo and language), works headless and in the Claude Code plugin; the SubagentStop hook path reads no git and runs no subprocess; Haiku-first, cheap; every self-filed task is deduped by a stable key and carries its evidence line.
> NEVER: a lead turn needed for a routine stuck lane; a finding that only prints to a log.
## Interpretation
Reading 1 (chosen): one PERFORMANCE batch of two members, T-7043 (a task with three recorded reworks is routed to split, escalate or replan instead of a fourth builder round, and lane stats prints rework per landed lane) and T-7419 (one classifier pass in the runner sorts each unlanded lane into one cause and takes its action; sampo lane stuck prints the table). One plan read, one gate run, one review and one commit. Reading 2: two tasks; ruled out because the rework route and the stuck classifier read the same lane record and the same stop causes. Reading 3: T-7419 alone, since it changes the runner; ruled out because T-7043's route is the cost ratchet the brief asks for on the same stats line.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-7043: a fixture task with 3 recorded reworks is routed to a split, escalate or replan instead of a 4th builder round, and lane stats prints rework per landed lane — verify with `python3 plugin/tests/run.py test_lanes -k ReworkRoute`
- [ ] T-7419: a fixture of one lane per cause gets the right action each, and no lane sits in other — verify with `python3 plugin/tests/run.py test_lanes -k StuckLaneAction`
- [ ] T-7419: sampo lane stuck prints the action table with counts and ages — verify with `python3 plugin/tests/run.py test_lanes -k StuckTable`
- [ ] T-7419: the SubagentStop hook path makes no git call and runs no subprocess — verify with `python3 plugin/tests/run.py test_lanes -k StopHookNoGit`
## Non-goals
## Approach (options → choice → why)
1. use what exists: the rework events already logged (lane_recover, changes_asked, pilot_changes, lane_train_red), the split verb (T-7031, its inferred dependency), escalate (T-6101), stop_causes in lanes.py (line 2204), and watchdog.hoist for stage alarms; the classifier runs once in the runner over existing lane records, and the SubagentStop hook path reads no git and runs no subprocess. fails if: a lane with two causes gets two actions in one pass. 2. do less: count rework and print it in lane stats, and list stuck causes without actions; likely outcome: the loop continues and lanes still sit in other. 3. a new lane state machine; fails if it duplicates the existing stop causes and two state sources disagree. Choice 1 (65%): the events and causes exist, so the work is routing and one table; every finding is deduped by a stable key and carries its evidence line, never a log-only print.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Red first: test_lanes ReworkRoute, StuckLaneAction (one fixture per cause), StuckTable, StopHookNoGit; all fail now  <- CURRENT
2. [ ] T-7043: rework count per landed lane in lanes.stats; from the third rework route to split, escalate or replan by failure class
3. [ ] T-7419: one classifier pass in the runner over returned, unlanded lanes; each cause maps to one action; findings deduped by a stable key with an evidence line
4. [ ] T-7419: sampo lane stuck prints the table with counts and ages
5. [ ] Close: sampo task finish T-8379 with the lens edge: a lane with two causes takes the first action only, one per pass
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:27:06Z created
- 2026-11-30T06:05:18Z data: 4,730 gate refusals over 417 tasks; 64 tasks hold 72% (125-133 each): the same refusal repeats on every retry (mine 2026-11-30)
- 2026-11-30T07:13:01Z overlap: T-8696 (in T-8697) changes the watchdog's throughput alarm text and verdict inputs (brainstorm T-8623)
- 2026-12-01T03:24:00Z set scope=['plugin/lib/sampo/serve.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_serve.py']
## Follow-ups captured
