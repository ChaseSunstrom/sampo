---
id: T-4780
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-16T03:25:19Z
updated: 2026-11-17T08:43:08Z
builder_model: haiku
base: 3f41aee008556b6df99a429d683714196828e8c3
base_tree: c603a9855a1d89a729688516a91c0e101f78bf06
predict_minutes: 64
predict_attempts: 1
plan0_at: 2026-11-16T07:23:48Z
plan0_scope: []
builder_returned: 2026-11-16T08:19:02Z
lane_stop: merged 2026-11-16T09:12:10Z
lane_verified: ca0902d4d08d6aba47591c486c713547cbd25104
verified: strong
unproven: [docs]
---
# The PreToolUse Bash hook timed out three times on 2026-11-15 while a train ran (load 17…
## Raw request
> FIX: the PreToolUse Bash hook timed out three times on 2026-11-15 while a train ran (load 17 to 26) and the harness blocked each command ('command hook: timed out; blocking because onFailure is block'): short one-line commands with a pipe and a cd. Measure the hook's wall time under a running train, find what is slow (the guard's parse cost is quadratic per T-4758's builder; state reads; python start under load) and bound it well under the harness timeout
## Interpretation
The PreToolUse hook (plugin/hooks/fast, then hooks/hook and fmguard) has a 5 s limit in hooks.json, and the harness blocks the tool call when it is passed ('command hook: timed out; blocking because onFailure is block'). On 2026-11-15 and 16 that happened at least six times in one session, each on a short command (a df, a ps with a pipe, a sed of 30 lines) while a merge train or a ship ran and the 1-minute load was 11 to 26 on 16 cores; the same commands passed when retried. The hook also said of three small scripts of 10 to 40 lines 'too long for the guard to parse in time; a literal scan found nothing to refuse', so the guard's own time budget ran out on ordinary input. Not known: where the time goes under load (process start and imports, state reads, the guard's parse at about 44 ms per KB, waiting for CPU behind niced test jobs). Wanted: the hook's wall time measured per stage under a realistic busy machine, the slow stage bounded, and a timeout that cannot turn into a refusal of an ordinary short command: under about 1 s at the 99th percentile for a one-line command at load 20. Reading two (ruled out): raise the limit in hooks.json; the user then waits longer on every slow call and the cause stays. Reading three (ruled out): fail open on timeout; a guard that can be skipped by loading the machine is not a guard.
## Assumptions (confidence)
## Acceptance criteria
- [x] the hook records its stages for a call over 1 s, and the report gives wall time per stage for a one-line command at idle and beside a real test run, before and after — verify with `python3 plugin/tests/run.py test_guard_latency test_hooks`
- [x] the slow stage the numbers name is bounded: the one-line command's hook wall time beside a test run is under 1 s at the 99th percentile of 200 calls, or the report shows the time is outside Sampo's process — verify with `python3 plugin/tests/run.py test_bench_hooks test_guard_cpu`
## Non-goals
No failing open. No artificial CPU load in tests or benches. No change to what the guard refuses.
## Approach (options → choice → why)
1) Measure first, with what exists: plugin/tests/bench_hooks.py and test_guard_latency give the hook's CPU; add a per-stage wall clock to the hook itself (start, imports, state, guard, write), recorded only when a call takes over 1 s (one short line in the existing log), and run the bench beside a real test run in the lane (python3 plugin/tests/run.py on a few heavy modules, which is real work, not artificial load) to get the stage that grows. Then fix that stage: if process start and imports, lazy imports on the paths a one-line command takes and the native fast path (plugin/native/sampo-fast) answering more of the provable cases; if the guard's parse, the split of check_bash's loop that T-4758's builder described so state carries between pieces; if CPU starvation, the hook's own scheduling (it runs at normal priority while tests are niced: verify that the niceness is real for forkcli children). Likely outcome: a stage clock, one or two fixes of 20 to 80 lines, bench numbers before and after at idle and beside a test run. fails if: the time is the harness's own process spawn under load, outside Sampo (then the finding and the stage clock are the result, and the limit question goes to the user's side as a report). 2) Only raise the hook limit to 15 s. Likely outcome: one line. fails if: calls that take 5 to 15 s still stall every command and the cause grows. 3) use what exists: the guard's literal-scan fallback already answers when its own budget runs out; make that budget smaller so the hook always answers inside 5 s. Likely outcome: 5 lines. fails if: more scripts get the weaker literal scan, which T-4758 just tightened against. 4) do less: nothing; retry by hand. fails if: every blocked call costs a turn in every session on a busy machine. Choice 1 (80%).
## Risks and rollback
Risk: the stage clock itself adds cost: it writes only for calls over 1 s. Risk: lazy imports change behaviour on a rare path: the guard's whole test set stays green. This is protected core (hooks): the user's standing yes covers it. Rollback: revert the commit.
Blast radius (sampo graph blast): co-changes plugin/tests/test_run.py, docs/map/ops-1.md, plugin/tests/test_run_cache.py, plugin/tests/test_bench_hooks.py, plugin/tests/test_slots.py; past FIXes T-3131, T-3241, T-3246, T-4018, T-4029.
## Execution prompt
## Steps
1. [x] stage clock; numbers at idle and beside a test run; the fix the numbers name; guard and hook modules green; numbers after; map note in files-lib-5
## Resume here
<!-- auto -->
- 2026-11-16T07:54:25Z steps 1/1 done
- git: worktree-agent-a34df198c6738d5bd; 0 uncommitted
- touched since last checkpoint: plugin/tests/bench_hooks.py, plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py, plugin/tests/test_bench_hooks.py, docs/map/files-lib-5.md, plugin/hooks/hook, plugin/tests/test_run.py
## Docs impact
docs/map/files-lib-5.md
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_guard_latency test_hooks` → exit 0 · Ran 325 tests in 141.0s (152 jobs, 8 at a time; slowest: Stop 33s, NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_python_start_takes_0_4_s 6s, Latency 6s; cpu 135.4 s; waited 131 s of 141 s wall for a slot (93%), 908 s summed over jobs) / OK [ran] [tree 79461b507196] [world c30dcdb9a4] (2026-11-16T07:34:07Z)
- (step 1) `python3 plugin/tests/run.py test_guard_latency test_hooks` → exit 0 · Ran 325 tests in 141.0s (152 jobs, 8 at a time; slowest: Stop 33s, NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_python_start_takes_0_4_s 6s, Latency 6s; cpu 135.4 s; waited 131 s of 141 s wall for a slot (93%), 908 s summed over jobs) / OK [ran] [tree 79461b507196] [world c30dcdb9a4] (2026-11-16T07:34:07Z)
- (step 1) `python3 plugin/tests/run.py test_guard_latency test_hooks` → exit 0 · Ran 107 tests in 16.4s (93 jobs, 8 at a time; slowest: Latency 5s, Stop.test_a_busy_project_lock_never_repeats_a_said_once_push 4s, NoTaskGateQueue 3s; cpu 50.9 s; waited 10 s of 16 s wall for a slot (62%), 30 s summed over jobs); 218 more green in the cache / OK [ran] [tree 79461b507196] [world c30dcdb9a4] (2026-11-16T07:34:25Z)
- (step 1) `python3 plugin/tests/run.py test_bench_hooks test_guard_cpu` → exit 0 · Ran 1 tests in 4.3s (1 jobs, 8 at a time; slowest: CpuCap 0s; cpu 3.5 s); 20 more green in the cache / OK [ran] [tree 75b4728216f4] [world c30dcdb9a4] (2026-11-16T07:36:01Z)
- (step 1) `python3 plugin/tests/run.py test_hooks test_bench_hooks test_guard_latency test_guard_cpu test_fast_equiv test_guard` → exit 0 · Ran 279 tests in 39.0s (168 jobs, 8 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 22s, Mutation 20s, UserPromptSubmit 14s; cpu 220.9 s; waited 34 s of 39 s wall for a slot (86%), 42 s summed over jobs); 632 more green in the cache / OK [ran] [tree 6c0e042e1ba2] [world c30dcdb9a4] (2026-11-16T07:59:37Z)
- `python3 plugin/tests/run.py test_hooks test_bench_hooks` → ✗ exit 1 · Ran 346 tests in 36.0s (204 jobs, 8 at a time; slowest: UserPromptSubmit 8s, NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_ … ted 24 s of 36 s wall for a slot (68%), 28 s summed over jobs); 21 more green in the cache / FAILED (6 classes: test_bench_hooks.StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99, test_bench_hooks.Modules, test_hooks.StageClock, test_bench_hooks.StageBench.test_the_nested_run_is_its_own_session_and_a_nested_slot_run, test_bench_hooks.StageBench.test_the_bench_counts_only_calls_made_while_the_test_run_lived, +1 more) (start tree + this task's tests) [ran] [tree 16519ba0b0f8] [world c30dcdb9a4] (2026-11-16T09:17:18Z)
- `python3 plugin/tests/run.py test_hooks test_bench_hooks` → exit 0 · Ran 172 tests in 46.0s (143 jobs, 8 at a time; slowest: StageBench 26s, Modules 7s, Stop.test_a_busy_project_lock_never_repeats_a_said_once_push 4s; cpu 181.4 s; waited 14 s of 46 s wall for a slot (30%), 17 s summed over jobs); 193 more green in the cache / OK [ran] [tree 16519ba0b0f8] [world c30dcdb9a4] (2026-11-16T09:17:18Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_latency test_hooks` → exit 0 · Ran 30 tests in 10.4s (20 jobs, 8 at a time; slowest: Approvals.test_busy_state_says_the_reply_was_not_recorded 3s, StageClock 3s, Approvals.test_other_replies_clear_without_granting 1s; cpu 15.8 s); 316 more green in the cache / OK [ran] [tree 16519ba0b0f8] [world c30dcdb9a4] (2026-11-16T09:17:39Z)
- (ac 2) `python3 plugin/tests/run.py test_bench_hooks test_guard_cpu` → exit 0 · Ran 0 tests in 2.1s (0 jobs, 8 at a time; slowest: ; cpu 1.9 s); 24 more green in the cache / OK [ran] [tree 16519ba0b0f8] [world c30dcdb9a4] (2026-11-16T09:17:39Z)
- (audit intent) `self: one reviewer over two rounds (the first version read a clock that does not exist on macOS outside any try, which would have ended the hook with an exit read as allow on every call; a sink path check the environment could defeat), fixed and approved; train 1116b's gate passed with it merged` → the hook records its time per stage and a watchdog writes one line at 1 s, so a call the harness kills at 5 s leaves a record; the bench times a one-line command per stage beside a real test run [tree 16519ba0b0f8] (2026-11-16T09:17:39Z)
- (audit adversary) `self: one reviewer over two rounds (the first version read a clock that does not exist on macOS outside any try, which would have ended the hook with an exit read as allow on every call; a sink path check the environment could defeat), fixed and approved; train 1116b's gate passed with it merged` → the clock cannot change or end the guard's answer; stage files are written only under fixed temp roots, never one taken from the environment, and without following links [tree 16519ba0b0f8] (2026-11-16T09:17:39Z)
- (audit edge) `self: one reviewer over two rounds (the first version read a clock that does not exist on macOS outside any try, which would have ended the hook with an exit read as allow on every call; a sink path check the environment could defeat), fixed and approved; train 1116b's gate passed with it merged` → the cause of the 5 s kills is NOT fixed: the hook's own time is about 32 ms, so the lost time is outside its process; the criterion is met by its 'or the report shows the time is outside' arm [tree 16519ba0b0f8] (2026-11-16T09:17:39Z)
## Log
- 2026-11-16T03:25:19Z created
- 2026-11-16T04:54:33Z from T-4758's builder: the guard's read of a script costs about 44 ms per KB (25 ms per 500-character piece, each piece a full check_bash); the state between pieces lives as locals in check_bash's 700-line loop, so a cheaper carry needs that function split; slowest real script here 1.2 s CPU
- 2026-11-16T07:13:45Z planned: it has criteria and steps
- 2026-11-16T07:23:28Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4780.builder.md
- 2026-11-16T07:23:48Z focused
- 2026-11-16T07:23:48Z predicted from its closes: 64 min, 1 attempt(s)
- 2026-11-16T07:38:51Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-16T08:01:43Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T09:12:10Z merged worktree-agent-a34df198c6738d5bd in merge train
- 2026-11-16T09:17:46Z verified: the full suite is green on d2b94aeb0, which contains ca0902d4d
- 2026-11-16T09:17:50Z done
- 2026-11-17T08:43:08Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a34df198c6738d5bd
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research rust-fast-path-design: Measured 2026-11-06 on this box (16 cores, load 5-18), niced, against a copy of the state [stale: mods/foreman-ui/hooks/register.tsx, plu…
- T-4736 [FIX M, done, 4 steps] Guard after T-4686: read-mode opens are reads, map over literals is bound, one rule for argv spawns, the script scan in… — lesson: when a g…
- T-4152 [FIX M, deferred, 3 steps] FIX: the budget gate denied subagents 'while usage is ahead of pace' 9 times against the…
- decision 2026-11-16: [costly] T-4758 (unread scripts refused) may land: on its current head the guard reads all 726 real scripts on this machine and 381 user-owned ones …
- the similar finished task took 4 steps
## Close fields
CHANGELOG: The PreToolUse hook records where its time goes (a stage clock with a 1 s watchdog that survives the 5 s kill) and the bench times a one-line command per stage beside a real test run, finding about 32 ms of Python start with no waiting stage (T-4780)
TITLE: FIX: PreToolUse hook stage clock and 1 s watchdog, per-stage bench (T-4780)
LESSON: A hook killed by its harness limit never reaches atexit, so a diagnostic that must catch the kill has to log from a watchdog thread at a fraction of the limit.
NUMBERS: PreToolUse one-line command wall p50/p99: 36/61 ms idle, 40/80 ms beside a real test run (200 calls, `bench_hooks.py --stages`; machine load about 1.3 per core)
DOCS: docs/map/files-lib-5.md (hook stage clock note)
WHY-NOT-CAUGHT: none: the hook had no per-stage timing and a kill at 5 s left no log, so there was no gate that could observe it; the watchdog line is the new guard
## Measurements
one-line command, hook wall p50/p99: 36/61 ms idle, 40/80 ms beside a real test run (200 calls); the 5 s kills are unexplained
## Why not caught
the hook had no per-stage timing and a kill left no log, so nothing could observe it
## Lessons
- a measurement added to a security hook must not be able to end it, and a hook killed by its harness never reaches its exit handlers: log from a watchdog at a fraction of the limit
## Files touched
- plugin/hooks/hook
- plugin/lib/sampo/hooks.py
- plugin/tests/test_hooks.py
- .fm-scratch/dbg.py
- plugin/tests/bench_hooks.py
- plugin/tests/test_bench_hooks.py
- docs/map/files-lib-5.md
- plugin/tests/test_run.py
- .fm-scratch/edit1.json
- .fm-scratch/edit2.json
- .fm-scratch/edit3.json
