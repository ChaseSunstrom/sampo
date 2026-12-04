---
id: T-5111
type: PERFORMANCE
tier: M
status: planned
priority: normal
scope: [plugin/hooks/hook, plugin/lib/sampo/posthot.py, plugin/tests/test_post_lean.py]
depends_on: [T-5106, T-5000]
source: user
created: 2026-11-19T06:10:37Z
updated: 2026-11-30T00:11:26Z
parent: T-4312
big_key: postlean
big_sig: 1c2c68e8
harness_plan: big
batched_in: T-6774
---
# PostToolUse for read-only tools skips the hook library
## Raw request
> Child postlean of T-4312 (Ten percent CPU at a hundred agents): PostToolUse for read-only tools skips the hook library
## Interpretation
T-4312's Design, the interfaces this child touches:
- decision: m5 of T-4232. Done means the 10% goal at 100 agents (cpu.GOAL, T-3592) is data split into per-surface allowances, every hook call, verb, status line call and test run records its own CPU, sampo cpu forecast turns those rows into the share at N agents, the hot verbs and hook events are gated at merge, the hook path and the tests' process fan-out are cut, and each hot path over its allowance has a Rust decision with its numbers
- decision: relied on, done: T-3272 plugin/tests/speed_promises.py PROMISES and test_speed_promises.Live, the per-verb CPU ratio gate in the suite the train runs; T-3592 plugin/lib/sampo/cpu.py, sampo cpu and the self-check against the goal; T-3757 run.py's per-class CPU baseline that leaves out a lane raising a class over 2x; T-3572 plugin/tests/forkcli.py, tests' fm and hook calls as forks of one warm server; T-3580 core.GIT_KEPT and watch._git_kept, the kept ref-only git answers fm ui alone uses today
- decision: relied on, in a lane: T-5028 hot read verbs (status, task list, queue) in PROMISES; T-5030 plugin/native/DECISIONS.json and test_native_decisions, the Rust decision ledger; T-4137 the live hook bench's runner flake (a runner factor); T-5000 hook caches skip fsync (write_atomic durable=False); T-4988 agents' scopes yield the CPU (cpu.idle, sampo cpu idle); T-5005 plugin/lib/sampo/measure.py and its MEASURES registry
- note: duplicates checked in review: no open task records hook, verb or status line CPU, counts a test run's processes (T-3667 measured them once with a scratch script; plugin/tests/run.py holds no counter), forecasts the share at N agents or lets PostToolUse skip the hook library; T-5028 and T-5030 are this milestone's own slices; T-3590 and T-3257 (captured) ask for a load bench and a hard cap, neither of which this plan builds
- interface: plugin/data/cpu_budget.json {goal_pct, agents, cores_basis, shares {hooks, verbs, tests, merge, ui} summing to 100, rates {line: {surface, per_agent_hour}}, estimates {line: CPU ms per call}, hot_verbs [argv words]}; sampo.cpubudget.load() validates it and allowance(line) is the CPU ms per call the goal leaves a line: its surface's share of goal_pct of cores_basis at agents, over the summed calls per agent-hour of that surface's lines, so a surface's lines together hold its share, never each of them the whole of it
- interface: estimates hold the per-call CPU of calls no process measures itself: sampo-fast's native PreToolUse answers (their hook_ms rows carry fast and no cpu, plugin/native/crates/sampo-fast/src/main.rs) and the hooks/fast launcher's own checks; seeded from the hook bench and T-3571's numbers, and the forecast marks each line that uses one as an estimate
- interface: sampo.proccpu.own_cpu_ms() is the process's user plus system CPU in ms and kids_cpu_ms() its waited children's (os.times), the one reader every CPU row uses; proccpu.append(row) writes state/cpu.jsonl, which its writer rotates to cpu.jsonl.1 past 4 MB as hooks.log is rotated (T-3423); readers read both
- interface: hook_ms rows in events.jsonl gain cpu (ms); the async events (PostToolUse, PostToolUseFailure, SubagentStart, SubagentStop) write kind hook_cpu {event, tool, cpu}, each command-line verb kind verb_cpu {verb, id, under, cpu, kids, ms} and the status lines kind line_cpu {line, cpu, n} to cpu.jsonl, never to events.jsonl: the drive's running-jobs read is the last 6000 events rows (hooks._running, T-2873), and a row per tool call and per verb call there would shorten the time it covers; readers of hook_ms (doctor SLO, friction, watch, live) see no new rows
## Assumptions (confidence)
## Acceptance criteria
- [ ] a PostToolUse Read, Grep or Glob call writes the same tool row and seen mark as the full path and its hook_cpu row to cpu.jsonl without importing sampo.hooks, and a call with an urge, a pause stamp, a risk folder or a pending prompt takes the full path — verify with `python3 plugin/tests/run.py test_post_lean`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write test_post_lean comparing rows from both paths, then posthot.run and the branch in hooks/hook after the mirrored part, stdin read once and handed on  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:10:37Z created
- 2026-11-19T06:18:10Z set depends_on=['T-5106', 'T-5000']
- 2026-11-26T01:51:10Z batched into T-6774
## Follow-ups captured
- [ ] FIX: the hook entry (plugin/hooks/hook:182) decodes stdin as strict UTF-8 before any guard: a payload with invalid UTF-8 bytes (spar mutants 5, 12, 19, 26, 33, 40, 47, 54: 'can't decode byte 0xed') raises a UnicodeDecodeError traceback in every… (f-abba1e43 discovered) — whole text: audits/T-5111.finding-abba1e43.md
