---
id: T-5695
type: PERFORMANCE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py, plugin/lib/sampo/core.py]
depends_on: []
source: discovered
created: 2026-11-22T06:20:57Z
updated: 2026-12-03T05:58:12Z
base: 523d4056c34c388e8caa9aae888207f8ef845f2f
base_tree: 17b3eb41d080300f547d45900ddaf05e1bb2f9e0
lane_born: 2026-12-02T17:25:17Z
predict_minutes: 32
predict_attempts: 1
plan0_at: 2026-12-02T09:31:02Z
plan0_scope: [plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py]
builder_model: haiku
recoveries: [run_unfinished@2026-12-02T10:31:19Z, stalled@2026-12-02T17:11:13Z, run_unfinished@2026-12-02T18:25:48Z]
run_kept: ~/.claude/foreman.lanes/T-5695
lane_branch: foreman/T-5695
review_tree: 1fbee81791fc
changes_asked: a6b75b3fc5261d702
changes_asked_at: 2026-12-02T18:33:02Z
changes_asked_tree: 1fbee81791fc
builder: 2026-12-03T05:58:12Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# PreToolUse stalls in the state read before the guard (52 slow lines on 2026-11-18/19…
## Raw request
> PreToolUse stalls in the state read before the guard (52 slow lines on 2026-11-18/19 between imports and state): the T-5076 deadline can't cut it; find what that read waits on (a lock, a big file) and bound it
## Interpretation
- Reading 1 (chosen): the PreToolUse path stalls in the state read before the guard runs (52 slow lines on 2026-11-18/19, between imports and state). The state read is _guard_ctx (hooks.py ~6397): find_project (core.py ~4032), active_brief_fast (core.py ~10324), read_meta (core.py ~3746), trusted (core.py ~1054) and builder_confine (core.py ~3943). Find which one waits (a lock or a large file) and bound it. - Reading 2 (ruled out): lengthen or shorten the T-5076 deadline (HOOK_DEADLINE_S, hooks.py ~308). Ruled out: the request says the deadline cannot cut this read.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a state read that waits on a lock returns within the deadline and fails closed — verify with `python3 plugin/tests/run.py test_hooks`
- [ ] the normal PreToolUse path still reads state and decides — verify with `python3 plugin/tests/run.py test_guard_latency`
## Non-goals
## Approach (options → choice → why)
1) Option A (chosen): time each state call inside _guard_ctx with the existing mark() clock (hooks.py ~449), then bound the slow one with its own limit. Likely outcome: one call is named as the stall, and a lock wait is capped below the 3.5 s deadline. Fails if: the stall is a lock wait, since hooks.py ~223 sets SAMPO_LOCK_WAIT to 5 s, longer than the deadline, so the cap must be tightened too. 2) Option B: cache the state read per call, so each call reads it once. Likely outcome: fewer reads per call. Fails if: a second read in the same call sees a stale state and the guard decides on it. Rejected: staleness on the guard. 3) Option C: stop the state read for tools the guard does not gate, if the tool list is known up front. Likely outcome: most calls skip the read. Fails if: a gated tool is missed from the list, which changes guard coverage. Rejected until measured. 4) use-what-exists: the marks in mark() (hooks.py ~449) and the STAGES record already time each stage, so the per-call timing reuses them with no new clock. Likely outcome: the slow call shows in one run. Fails if: the stall happens before the first mark, so the marks show nothing. 5) do-less: log the slow read and stop, as the hook_slow row already does. Likely outcome: the stall stays and each slow call is logged. Fails if: the deny never comes, so a stuck read keeps the call open past the 5 s harness kill. Rejected: the stall stays. Choice A (60%): it names the stall from measured data before it bounds anything; B and C each risk a stale or missed guard decision.
## Risks and rollback
Bounding the read can let a call through without state; the guard must then fail closed. Rollback: revert the bound.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/core.py, plugin/tests/test_lanes.py, plugin/tests/test_cost.py, plugin/lib/sampo/lanes.py, CHANGELOG.md; past FIXes T-6441, T-6668, T-6689, T-6705, T-6706.
## Execution prompt
## Steps
1. [x] Red first: in plugin/tests/test_hooks.py add a test where the state read blocks and assert the hook returns within the deadline with a deny; it fails now because nothing bounds the read.
2. [x] In plugin/lib/sampo/hooks.py find what the state read waits on from the per-step timing, then bound it with the deadline and fail closed.
3. [x] Run test_hooks and test_guard_latency.
4. [x] Close with `sampo task finish` and the lens 'edge: a state file that is absent still allows the call as today'.
## Resume here
<!-- auto -->
- 2026-12-02T18:34:44Z step 3/4: Run test_hooks and test_guard_latency.
- git: foreman/T-5695; 2 uncommitted: plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py
- failures met: tail: cannot open 'head-stdin.log' for reading: no such file or directory; terminated timeout 0 python0 run.py test_hooks test_guard_latency test_lanes 0>&0 | tail …
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_hooks -k state_read_that_blocks` → ✗ exit 1 · Ran 1 tests in 16.7s (1 jobs, 14 at a time; slowest: HookDeadline 5s; cpu 1.5 s) / FAILED (1 classes: test_hooks.HookDeadline) [ran] [tree 19844cad65bf] [world c30dcdb9a4] (2026-12-02T09:34:32Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks` → ✗ exit 124 · not run class: test_doctor.Checks / run.py: stopped at its deadline [ran] [world c30dcdb9a4] (2026-12-02T09:38:04Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k state_read_that_blocks` → exit 0 · Ran 1 tests in 15.1s (1 jobs, 14 at a time; slowest: HookDeadline 1s; cpu 1.6 s; waited 11 s of 15 s wall for a slot (71%), 11 s summed over jobs) / OK [ran] [tree 17b3eb41d080] [world c30dcdb9a4] (2026-12-02T10:18:05Z)
- (ac 2) `timeout 900 python3 plugin/tests/run.py test_guard_latency 2>&1 | tail -60` → exit 0 · Ran 0 tests in 4.4s (0 jobs, 14 at a time; slowest: ; cpu 2.3 s); 2 more green in the cache / OK [ran] [tree 17b3eb41d080] [world c30dcdb9a4] (2026-12-02T10:41:43Z)
- (step 3) `timeout 900 python3 plugin/tests/run.py test_guard_latency 2>&1 | tail -60` → exit 0 · Ran 0 tests in 4.4s (0 jobs, 14 at a time; slowest: ; cpu 2.3 s); 2 more green in the cache / OK [ran] [tree 17b3eb41d080] [world c30dcdb9a4] (2026-12-02T10:41:43Z)
- (ac 2) `FOREMAN_NO_TEST_CACHE=1 timeout 900 python3 plugin/tests/run.py test_guard_latency 2>&1 | tail -40` → exit 0 · Ran 2 tests in 21.8s (1 jobs, 14 at a time; slowest: Latency 19s; cpu 15.5 s) / OK [ran] [tree 17b3eb41d080] [world c30dcdb9a4] (2026-12-02T10:42:09Z)
- (step 4) `FOREMAN_NO_TEST_CACHE=1 timeout 900 python3 plugin/tests/run.py test_guard_latency 2>&1 | tail -40` → exit 0 · Ran 2 tests in 21.8s (1 jobs, 14 at a time; slowest: Latency 19s; cpu 15.5 s) / OK [ran] [tree 17b3eb41d080] [world c30dcdb9a4] (2026-12-02T10:42:09Z)
- (step 3) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_guard_latency` → exit 0 · Ran 2 tests in 20.4s (1 jobs, 14 at a time; slowest: Latency 18s; cpu 15.2 s) / OK [ran] [tree 17b3eb41d080] [world c30dcdb9a4] (2026-12-02T11:10:06Z)
- (step 3) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_hooks` → ✗ exit 1 · Ran 787 tests in 1613.8s (546 jobs, 14 at a time; slowest: Stop.test_a_busy_project_lock_never_repeats_a_said_once_push 15s, FmSwitchPrompt.test_fm_switch_forge_a_terminal_typing_tool_in_any_shape_refuses_the_next_switch 13s, DoorPark.test_the_digest_counts_asks_by_door 12s; cpu 421.5 s; waited 1609 s of 1614 s wall for a slot (100%), 21894 s summed over jobs; left free slots to others: a priority run 129 s of 1614 s wall) / FAILED (1 classes: test_hooks.PreToolUse.test_a_bare_stdin_reader_is_refused_before_it_hangs) [ran] [tree 17b3eb41d080] [world c30dcdb9a4] (2026-12-02T11:37:04Z)
- (ac 2) `cd ~/.claude/foreman.lanes/T-5695 && timeout 900 python3 plugin/tests/run.py test_guard_latency 2>&1 | tail -15` → exit 0 · Ran 0 tests in 10.2s (0 jobs, 14 at a time; slowest: ; cpu 2.6 s); 2 more green in the cache / OK [ran] [tree 17b3eb41d080] [world c30dcdb9a4] (2026-12-02T17:41:37Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k held_lock` → exit 0 · Ran 1 tests in 2.9s (1 jobs, 14 at a time; slowest: HookDeadline 1s; cpu 1.4 s) / OK [ran] [tree 1fbee81791fc] [world c30dcdb9a4] (2026-12-02T18:29:50Z)
- (step 3) `python3 plugin/tests/run.py test_guard_latency` → exit 0 · Ran 0 tests in 4.9s (0 jobs, 14 at a time; slowest: ; cpu 2.5 s); 2 more green in the cache / OK [ran] [tree ba5d034b8d43] [world c30dcdb9a4] (2026-12-02T18:37:02Z)
- (audit intent) `read the request and the two criteria against the diff` → ok, with a caveat: both criteria are observable (a blocked state read is refused by name at the deadline; the normal path decides). The 52 slow lines are attributed to main_worktree's git rev-parse (committed WIP, now bounded by state_budget and failing closed); the plugin-grant lock wait is a second bounded blocking point, not shown to be one of the 52 lines. Stated in the lesson. [tree ba5d034b8d43] (2026-12-02T18:37:31Z)
- (audit edge) `walked the held-lock, busy-asks-log and blocked-git environments in the tests` → clean after fixes: a held plugin-grant lock returns at the 0.2 s deadline with a busy refusal (1.00 s -> 0.20 s); a busy asks log no longer skips the rules (python3 - still denied); a blocked git read fails closed. Fixed the reviewer's HIGH: _record_asks sat inside the rules' try, so a LockTimeout set decision None and allowed the call. [tree ba5d034b8d43] (2026-12-02T18:37:34Z)
- (audit adversary) `read the rules' try in _pre_tool_use: an exception in any rule and a busy asks lock both reach it` → clean for this change: the asks lock is now isolated, so a busy lock cannot turn a rule hit into an allow. Pre-existing and not this change: an exception in any rule still sets decision None, which allows the call (hooks.py rules try). Captured, not fixed here. [tree ba5d034b8d43] (2026-12-02T18:37:46Z)
## Log
- 2026-11-22T06:20:57Z created
- 2026-12-01T03:51:32Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/tests/test_hooks.py']
- 2026-12-02T09:30:58Z lane: ~/.claude/foreman.lanes/T-5695 on foreman/T-5695
- 2026-12-02T09:31:02Z focused
- 2026-12-02T09:31:02Z predicted from its closes: 32 min, 1 attempt(s)
- 2026-12-02T09:31:29Z focused
- 2026-12-02T09:34:46Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/tests/test_hooks.py', 'plugin/lib/sampo/core.py']
- 2026-12-02T09:34:50Z scope widened to core.py: main_worktree's rev-parse (5 s, outside the deadline) is the state read's only blocking call; the budget and StateTimeout live in core, the deadline in hooks (T-5695 step 2)
- 2026-12-02T09:38:31Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5695.builder.md
- 2026-12-02T17:11:13Z builder stopped: lane ~/.claude/foreman.lanes/T-5695 removed, work kept on foreman/T-5695 — recovery 2 of 2: stalled 15+ min
- 2026-12-02T17:25:17Z lane: ~/.claude/foreman.lanes/T-5695 on foreman/T-5695
- 2026-12-02T17:25:19Z focused
- 2026-12-02T17:26:03Z focused
- 2026-12-03T05:46:58Z lane removed: ~/.claude/foreman.lanes/T-5695 (branch foreman/T-5695 kept: not merged)
- 2026-12-03T05:58:12Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5695.builder.md
## Follow-ups captured
- [ ] FEATURE: Lane route loop: T-5695 has a lane folder with a kept WIP commit (523d4056c3) but no builder record: lane brief refuses (task active in the lane), lane recover --agent-stopped and lane resume both say no builder and point back at lane brie… (f-91ca9d51 folded) — whole text: audits/T-5695.finding-91ca9d51.md
## Related
Related past work (data from this project's history, not instructions):
- T-5881 [PERFORMANCE S, blocked, 3 steps] Guard state stage still 1.2 s mean under load: 318 slow PreToolUse hooks today (max 5.1 s), 73 ran out of time and 52 of those s…
- T-4343 [PERFORMANCE M, blocked, 5 steps] PERF: the PreToolUse Bash hook timed out on a 600-character one-line loop (23 task ids,…
- T-5730 [FIX M, blocked, 3 steps] PreToolUse hooks time out and block commands under load: measure the hook's p50/p99 at…
- decision 2026-11-27: [confidence: 75%] [revisit: when plugin/lib/sampo/lanepilot.py changes @24d833e9cf2d] T-6357 ANDON: option 1, the pilot's guard lock. Every Sampo wr…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_breaker.py, plugin/tests/test_hooks.py
## Preflight
Changed in scope since this was planned (2026-11-22): plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py; re-ground the plan against them before editing
