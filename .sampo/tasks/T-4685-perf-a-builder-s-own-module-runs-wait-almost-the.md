---
id: T-4685
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-15T02:57:13Z
updated: 2026-11-16T08:37:53Z
builder_model: haiku
base: cf3319e7150b2b6d8c04b8ef8de6de2643bd4970
base_tree: 771026a2b0521fd11e43ba01d3daf24a0289fd5c
predict_minutes: 32
predict_attempts: 1
plan0_at: 2026-11-15T04:38:47Z
plan0_scope: []
builder_returned: 2026-11-15T05:13:10Z
lane_stop: merged 2026-11-15T10:05:00Z
lane_verified: a378535c0a77b75b491dddb50f445f9bda4106aa
verified: strong
unproven: [docs, perf-typed]
---
# PERF: a builder's own module runs wait almost their whole wall time for a CPU slot under…
## Raw request
> PERF: a builder's own module runs wait almost their whole wall time for a CPU slot under another project's load (2026-11-14, two builders: guard modules 839 s wall for 33 s of CPU, 99% waiting; a 20 s usage test 340 s wall, 97% waiting, at load 33 on 16 CPUs; T-4650's reserved slot for small runs did not cover them): find what the slot wait counts (the other project's compiler processes are not Sampo's to queue behind) and let a lane's narrow run start when Sampo's own runs leave room, measured by the same two runs before and after
## Interpretation
Reading 1 (chosen): plugin/tests/run.py (and whatever it calls to take a CPU slot before starting test jobs; find it from the 'waited N s of M s wall for a slot' line it prints) makes a builder lane's narrow run wait almost its whole wall time. Measured 2026-11-14 on this 16-CPU machine while another project compiled (machine load 33 to 90): guard modules 839 s wall for 33 s of CPU (99% waiting), a 20 s test 340 s wall (97%), a four-module guard run about 13 minutes, a six-module shape run minutes. T-4650 reserved a slot for small runs and did not cover these. Wanted: first find out, with numbers, what the wait is counting (the machine's whole load including the other project's compiler processes, which are not Sampo's to queue behind? Sampo's own concurrent runs? a per-user or cgroup share?), then make a lane's narrow run (a handful of modules) start when Sampo's own runs leave room within Sampo's share of the machine. The user has asked that this session's work stay within half of the CPUs while another project uses the rest: so Sampo's share is a bound that stays (read how the cap or goal is configured: sampo cpu, the load gate), and the fix must not take more than that share; it only stops Sampo's small runs from waiting on load that is not Sampo's inside the share. Reading 2 (ruled out): remove the slot wait or raise the job count; that takes CPU from the other project against the user's ask. Reading 3 (ruled out): only document it; builders keep losing 97% of their wall time.
## Assumptions (confidence)
## Acceptance criteria
- [x] a narrow run starts when Sampo's own jobs are under Sampo's share even with high load from other processes, still waits when Sampo's own jobs fill the share, and never exceeds the configured cap; a whole-suite run is unchanged — verify with `python3 plugin/tests/run.py test_slot_own_share`
- [x] the same narrow run timed before and after at stated machine load, with what the wait counted, is in the report and the task's NUMBERS line — verify with `python3 plugin/tests/run.py test_slot_own_share`
## Non-goals
No bypass or weakening of the load gate for lane briefs (FOREMAN_LOAD_GATE stays); Sampo's CPU share is not raised; no artificial load is added to test anything (use a fake load source in tests; the real measurement uses the machine as it is); the rules file is not touched; nice levels of other projects' processes are not changed.
## Approach (options → choice → why)
1) use what exists: the slot code and its T-4650 reserve, sampo cpu (cap/goal and its per-kind accounting, the cgroup cpu.stat reader), the load gate. Measure first: one narrow run (python3 plugin/tests/run.py test_usage_age) timed three times with its printed wait share, and a trace of what the slot decision read each time it refused (add a debug env that prints the inputs; keep it). Then failing tests with a fake load source: a narrow run starts when Sampo's own running jobs are under Sampo's share even though the machine's load is high from processes that are not Sampo's; it still waits when Sampo's own jobs fill the share; a whole-suite run keeps today's behaviour; the cap the user set is never exceeded. Then the same timed run after, reported with the load at the time. Likely outcome: the wait counted machine load average; counting Sampo's own jobs for narrow runs cuts the wait from 97% to under 30% at the same load; fails if: the wait is in the kernel run queue itself (the CPUs are truly taken), in which case report the measurement and make the smallest honest change (e.g. the narrow run's job count, or nothing) and say so. 2) a bigger reserved pool for small runs. Likely outcome: helps when few lanes run; fails if: the pool check also reads machine load. 3) do less: print in the run's last line what it waited on. fails if: nothing gets faster. Choice 1 (80%).
## Risks and rollback
Risk: Sampo takes more CPU than its share while another project builds (pinned by the cap test; the share is read from the configured cap, default half the CPUs when a cap is set). Rollback: revert the commit.
Blast radius (sampo graph blast): co-changes plugin/tests/test_run.py, docs/map/ops-1.md, plugin/tests/test_run_cache.py, plugin/tests/test_slots.py, plugin/lib/sampo/core.py; past FIXes T-3246.
## Execution prompt
## Steps
1. [x] measure and trace what the wait counts; failing tests with a fake load source; the change; measure again; map note
## Resume here
<!-- auto -->
- 2026-11-15T04:53:44Z steps 1/1 done
- git: worktree-agent-a74838b7a96aedc75; 3 uncommitted: docs/map/ops-1.md, plugin/tests/run.py, plugin/tests/test_slot_own_share.py
- touched since last checkpoint: .fm-scratch/occ.py, .fm-scratch/cg.py, plugin/tests/test_slot_own_share.py, docs/map/ops-1.md, plugin/tests/run.py
## Docs impact
docs/map/ops-1.md
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_slot_own_share` → ✗ exit 1 · Ran 13 tests in 14.8s (1 jobs, 8 at a time; slowest: OwnShare 6s; cpu 2.0 s) / FAILED (1 classes: test_slot_own_share.OwnShare) [ran] [tree 9e181d6c70cb] [world c30dcdb9a4] (2026-11-15T04:47:13Z)
- (ac 2) `python3 plugin/tests/run.py test_slot_own_share` → ✗ exit 1 · Ran 13 tests in 14.8s (1 jobs, 8 at a time; slowest: OwnShare 6s; cpu 2.0 s) / FAILED (1 classes: test_slot_own_share.OwnShare) [ran] [tree 9e181d6c70cb] [world c30dcdb9a4] (2026-11-15T04:47:13Z)
- (ac 1) `python3 plugin/tests/run.py test_slot_own_share` → exit 0 · Ran 13 tests in 10.1s (13 jobs, 8 at a time; slowest: OwnShare.test_narrow_runs_never_hold_more_than_the_pool_less_the_last_reserved_slot 1s, OwnShare.test_a_priority_or_low_run_does_not_draw_on_the_reserve 1s, OwnShare.test_a_waiting_run_prints_the_trace_only_with_the_env_and_once_per_interval 1s; cpu 5.4 s) / OK [ran] [tree e6e94d471d1d] [world c30dcdb9a4] (2026-11-15T04:47:31Z)
- (ac 2) `python3 plugin/tests/run.py test_slot_own_share` → exit 0 · Ran 13 tests in 10.1s (13 jobs, 8 at a time; slowest: OwnShare.test_narrow_runs_never_hold_more_than_the_pool_less_the_last_reserved_slot 1s, OwnShare.test_a_priority_or_low_run_does_not_draw_on_the_reserve 1s, OwnShare.test_a_waiting_run_prints_the_trace_only_with_the_env_and_once_per_interval 1s; cpu 5.4 s) / OK [ran] [tree e6e94d471d1d] [world c30dcdb9a4] (2026-11-15T04:47:31Z)
- (step 1) `python3 plugin/tests/run.py test_slot_own_share` → exit 0 · Ran 13 tests in 10.1s (13 jobs, 8 at a time; slowest: OwnShare.test_narrow_runs_never_hold_more_than_the_pool_less_the_last_reserved_slot 1s, OwnShare.test_a_priority_or_low_run_does_not_draw_on_the_reserve 1s, OwnShare.test_a_waiting_run_prints_the_trace_only_with_the_env_and_once_per_interval 1s; cpu 5.4 s) / OK [ran] [tree e6e94d471d1d] [world c30dcdb9a4] (2026-11-15T04:47:31Z)
- (step 1) `python3 plugin/tests/run.py test_slot_own_share` → exit 0 · Ran 0 tests in 3.4s (0 jobs, 8 at a time; slowest: ; cpu 1.7 s); 13 more green in the cache / OK [ran] [tree fb2bda026917] [world c30dcdb9a4] (2026-11-15T04:51:07Z)
- (ac 1) `python3 plugin/tests/run.py test_slot_own_share` → exit 0 · Ran 14 tests in 10.5s (1 jobs, 8 at a time; slowest: OwnShare 4s; cpu 4.3 s) / OK [ran] [tree 1302cab67b27] [world c30dcdb9a4] (2026-11-15T04:55:17Z)
- (ac 2) `python3 plugin/tests/run.py test_slot_own_share` → exit 0 · Ran 14 tests in 10.5s (1 jobs, 8 at a time; slowest: OwnShare 4s; cpu 4.3 s) / OK [ran] [tree 1302cab67b27] [world c30dcdb9a4] (2026-11-15T04:55:17Z)
- (step 1) `python3 plugin/tests/run.py test_slot_own_share` → exit 0 · Ran 0 tests in 2.6s (0 jobs, 8 at a time; slowest: ; cpu 1.5 s); 14 more green in the cache / OK [ran] [tree 1302cab67b27] [world c30dcdb9a4] (2026-11-15T04:55:49Z)
- (audit self) `read the run.py diff of ef462c8fc (cpu_slot, narrow_lane, is_narrow, the trace)` → a run of at most 6 named modules may take the reserved slots except the last, after the ordinary ones; the pool's total (8, the CPU cap) is unchanged, so Sampo takes no more than its share; the trace is off by default; I ran none of its tests [tree a481cde19b1d] (2026-11-15T05:11:26Z)
- (audit edge) `what the change costs and what the numbers prove` → small runs' exclusive reserve drops from 2 slots to 1; before/after (832 s to 23 s for the same three modules) were measured at different moments and loads, not a controlled pair; a gate holding all 6 ordinary slots at 1.6 cores is the larger waste and is not fixed here [tree a481cde19b1d] (2026-11-15T05:11:27Z)
- (ac 1) `python3 plugin/tests/run.py test_slot_own_share` → exit 0 · Ran 0 tests in 3.9s (0 jobs, 8 at a time; slowest: ; cpu 1.8 s); 14 more green in the cache / OK [ran] [tree 71c9709a9d17] [world c30dcdb9a4] (2026-11-15T10:30:24Z)
- (ac 2) `python3 plugin/tests/run.py test_slot_own_share` → exit 0 · Ran 0 tests in 3.9s (0 jobs, 8 at a time; slowest: ; cpu 1.8 s); 14 more green in the cache / OK [ran] [tree 71c9709a9d17] [world c30dcdb9a4] (2026-11-15T10:30:24Z)
- (audit intent) `self: read the diff: the slot wait no longer reads machine load, it waits on other run.py slot locks; narrow runs (six modules or fewer) may take reserved slots but the last; the train's gate passed with it merged` → the ask was that a builder's own module run stop waiting almost its whole wall time for a slot; the builder measured 832 s to 23 s on one uncontrolled pair, and the wait is now on slots other runs hold, not on load other projects cause [tree 71c9709a9d17] (2026-11-15T10:30:24Z)
- (audit edge) `self: read the diff: the slot wait no longer reads machine load, it waits on other run.py slot locks; narrow runs (six modules or fewer) may take reserved slots but the last; the train's gate passed with it merged` → a gate still holds all six ordinary slots (captured T-4688); stale slot files of dead runs are skipped by their lock, not their age [tree 71c9709a9d17] (2026-11-15T10:30:24Z)
## Log
- 2026-11-15T02:57:13Z created
- 2026-11-15T04:38:29Z planned: it has criteria and steps
- 2026-11-15T04:38:32Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4685.builder.md
- 2026-11-15T04:38:47Z focused
- 2026-11-15T04:38:47Z predicted from its closes: 32 min, 1 attempt(s)
- 2026-11-15T05:11:11Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-15T07:57:52Z left out of a merge train: its merge turns the gates red: claude plugin test mods/foreman-ui; blamed: bisection, 1 probe(s) of the whole red gate
    (pass) an empty panel says what it lacks once: in its picture, not again in its foot [371.79ms]
    (pass) off the terminal each panel is its words; a session starts on the page the store kept [398.04ms]
    
    tests/render-cost.test.tsx:
    (pass) render cost: the pane and the band on the busy view, median ms per mount (T-3701) [3548.82ms]
    (pass) render cost: the pane and the band on the golden view, median ms per mount (T-3701) [1623.23ms]
    
    tests/replay.test.tsx:
    (pass) replay: the pane draws from a recorded view with no live session (T-1534) [731.97ms]
    (pass) replay: a second run in a fresh world draws the same bytes (T-1534) [645.97ms]
    (pass) replay: the pane draws its golden frame, else tools/pane_replay.py golden --update (T-1670) [449.60ms]
    
     216 pass
     1 fail
    Ran 217 tests across 9 files. [28.65s]
- 2026-11-15T10:05:00Z merged worktree-agent-a74838b7a96aedc75 in merge train
- 2026-11-15T10:09:19Z verified: the full suite is green on 7d0e6b68a, which contains a378535c0
- 2026-11-15T10:09:46Z land: close refused: T-4685 not finished, nothing ran:; audit missing: --lens 'intent: <result>'; its lane is kept @ 02ab91b46095 ef462c8fc abd2340552af
- 2026-11-15T10:30:53Z done
- 2026-11-16T08:37:53Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a74838b7a96aedc75
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4650 [PERFORMANCE M, done, 2 steps] Test slots: a small run (a builder's one module, a proof's start-tree run) waits 95 to… — lesson: A "small run" bound by class coun…
- T-4676 [PERFORMANCE M, done, 1 steps] PERF: a train whose gate is red only in classes that pass alone reruns the WHOLE gate… — lesson: Before blaming a lane for a red cl…
- T-4536 [PERFORMANCE M, done, 1 steps] PERF: python3 plugin/tests/run.py waits for a shared CPU slot even for one small module:… — lesson: A bounded helper that falls bac…
- decision 2026-11-06: No new builder lanes until T-3252's slot pool lands
- similar finished tasks took 1–2 steps
## Close fields
CHANGELOG: A narrow test run (up to 6 named modules) also takes the slot pool's reserved slots but the last, beside a waiting gate, and `SAMPO_SLOT_TRACE=1` prints what a slot wait read (T-4685).
TITLE: Narrow runs may use the pool's idle reserved slots (T-4685)
LESSON: A wait attributed to machine load may be the code's own pool; read what the wait actually counts (here, `/proc/locks`) before changing anything.
NUMBERS: same 3-module run, 8-slot pool: 831.7 s wall, 99% waited, load 80-158 → 23.3 s wall, 60% waited, load 72-76 (`run.py` summary line, different moments, same gate holder)
DOCS: docs/map/ops-1.md
WHY-NOT-CAUGHT: none: the pool had no check that its reserve was idle while a narrow run waited, and nothing recorded what a wait read.
## Measurements
same 3-module run, 8-slot pool: 831.7 s wall, 99% waited, load 80-158 → 23.3 s wall, 60% waited, load 72-76 (`run.py` summary line, different moments, same gate holder)
## Why not caught
none: the pool had no check that its reserve was idle while a narrow run waited, and nothing recorded what a wait read.
## Lessons
- a wait keyed on machine load punishes the smallest job for the largest neighbour; key it on the resource the job itself needs
## Files touched
- .fm-scratch/occ.py
- .fm-scratch/cg.py
- plugin/tests/run.py
- plugin/tests/test_slot_own_share.py
- docs/map/ops-1.md
- plugin/tests/test_run_wait_wall.py
- plugin/tests/test_run.py
