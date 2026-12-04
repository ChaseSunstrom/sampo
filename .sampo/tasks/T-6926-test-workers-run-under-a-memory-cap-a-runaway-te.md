---
id: T-6926
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-26T16:28:33Z
updated: 2026-11-26T18:32:57Z
asked: derived
base: f3ab7b6451dc434219a58048a4de420887d51cd5
predict_minutes: 34
predict_attempts: 1
plan0_at: 2026-11-26T18:32:28Z
plan0_scope: []
ptier: normal
ptier_why: claimed M; no files to measure; no diff to measure
verified: strong
---
# Test workers run under a memory cap: a runaway test dies alone, never the session (2026-11-25 22:34 OOM: 38.7 GB from one class)
## Raw request
> Test workers run under a memory cap: a runaway test dies alone, never the session (2026-11-25 22:34 OOM: 38.7 GB from one class)
## Interpretation
Reading 1 (chosen): any one test process must be unable to take the machine: a per-process data cap, a raised oom score and no core dumps, so a runaway dies alone and named. Reading 2 (ruled out as the whole fix): only the ShipNoWait busy loop needed fixing; it was the trigger, but the next runaway would do the same with no cap.
## Assumptions (confidence)
## Acceptance criteria
- [x] a toy class allocating past SAMPO_TEST_MEM_MB fails by name as over its memory cap with its peak RSS, while run.py and the other classes finish; 0 turns the cap off — verify with `python3 plugin/tests/run.py test_run_memcap`
- [x] each worker runs with oom_score_adj 500 (raised only, never lowered) and RLIMIT_DATA at the cap (lowered only), inherited by its children — verify with `python3 plugin/tests/run.py test_run_memcap`
- [x] a class's processes dump no core: RLIMIT_CORE 1 (the kernel's opt-out for a piped core_pattern, so no systemd-coredump or crash handler starts), lowered only; faulthandler already prints the stack. 2026-11-25 10:00-22:40: 4,182 SIGABRT dumps of class processes, about 0.38 s CPU and the process's RSS again in memory each (a 300 MB one: 377 ms, 321 MB peak) — verify with `python3 plugin/tests/run.py test_run_memcap`
## Non-goals
## Approach (options → choice → why)
Options: (1) use what exists: run.py already has a per-class timeout and faulthandler, fails if: a runaway allocates 38 GB well inside its timeout; (2) do less: fix only the ShipNoWait busy loop, fails if: the next runaway does the same with no cap; (3) RLIMIT_AS, fails if: Python and Rust reserve large virtual ranges, so honest classes die; (4) a cgroup per worker via systemd-run, fails if: no user systemd (containers, CI) or a subprocess per class on the hot path; (5) RLIMIT_DATA + oom_score_adj 500 + RLIMIT_CORE 1 set in the worker, inherited by children, fails if: a leak sits in mmap'd files outside the data segment. Choice 5 (85%): no new process, works on any Linux, and the oom score covers what the cap misses.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test_run_memcap: toy classes over/under the cap, the oom score, cap off (red first)
2. [x] run.py BOOT: RLIMIT_DATA + oom_score_adj; the class's peak RSS read back; an over-cap class named with both
3. [x] docs: map line for run.py; tests/README knob
## Resume here
## Docs impact
docs/map/ops-1.md names SAMPO_TEST_MEM_MB and the caps (no tests/README exists)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_run_memcap` → exit 0 · Ran 9 tests in 7.0s (2 jobs, 16 at a time; slowest: MemCap 2s, CapKnob 0s; cpu 6.7 s) / OK [ran] [tree 60ed007c901e] [world c30dcdb9a4] (2026-11-26T18:32:14Z)
- (ac 2) `python3 plugin/tests/run.py test_run_memcap` → exit 0 · Ran 0 tests in 1.6s (0 jobs, 16 at a time; slowest: ; cpu 1.4 s); 9 more green in the cache / OK [ran] [tree 60ed007c901e] [world c30dcdb9a4] (2026-11-26T18:32:16Z)
- (ac 3) `python3 plugin/tests/run.py test_run_memcap` → exit 0 · Ran 0 tests in 1.6s (0 jobs, 16 at a time; slowest: ; cpu 1.4 s); 9 more green in the cache / OK [ran] [tree 60ed007c901e] [world c30dcdb9a4] (2026-11-26T18:32:19Z)
- (step 1) `python3 plugin/tests/run.py test_run_memcap` → exit 0 · Ran 0 tests in 1.6s (0 jobs, 16 at a time; slowest: ; cpu 1.4 s); 9 more green in the cache / OK [ran] [tree 60ed007c901e] [world c30dcdb9a4] (2026-11-26T18:32:43Z)
- (step 2) `python3 plugin/tests/run.py test_run_memcap` → exit 0 · Ran 1 tests in 5.1s (1 jobs, 16 at a time; slowest: CapKnob 0s; cpu 4.8 s); 8 more green in the cache / OK [ran] [tree 60ed007c901e] [world c30dcdb9a4] (2026-11-26T18:32:49Z)
- (step 3) `grep -c SAMPO_TEST_MEM_MB docs/map/ops-1.md plugin/tests/run.py` → exit 0 · docs/map/ops-1.md:1 / plugin/tests/run.py:3 [ran] [tree 60ed007c901e] [world c30dcdb9a4] (2026-11-26T18:32:50Z)
- (ac 1) `python3 plugin/tests/run.py test_run_memcap` → exit 0 · reused: the same command passed on this tree and world at 2026-11-26T18:32:49Z [ran] [tree 60ed007c901e] [world c30dcdb9a4] (2026-11-26T18:32:54Z)
- (ac 2) `python3 plugin/tests/run.py test_run_memcap` → exit 0 · reused: the same command passed on this tree and world at 2026-11-26T18:32:49Z [ran] [tree 60ed007c901e] [world c30dcdb9a4] (2026-11-26T18:32:54Z)
- (ac 3) `python3 plugin/tests/run.py test_run_memcap` → exit 0 · reused: the same command passed on this tree and world at 2026-11-26T18:32:49Z [ran] [tree 60ed007c901e] [world c30dcdb9a4] (2026-11-26T18:32:54Z)
- (audit intent) `self: landed in f3ab7b645: run.py sets RLIMIT_DATA (SAMPO_TEST_MEM_MB, default 6144, 0 off), RLIMIT_CORE 1 and oom_score_adj 500 per worker, lowered/raised only, and names an over-cap class with its peak RSS; test_run_memcap 9 tests green` → a runaway like the 2026-11-25 38.7 GB one now dies alone at 6 GB, named, and the OOM killer picks a test before the lead [tree 60ed007c901e] (2026-11-26T18:32:54Z)
- (audit edge) `self: landed in f3ab7b645: run.py sets RLIMIT_DATA (SAMPO_TEST_MEM_MB, default 6144, 0 off), RLIMIT_CORE 1 and oom_score_adj 500 per worker, lowered/raised only, and names an over-cap class with its peak RSS; test_run_memcap 9 tests green` → a limit already lower is kept (never raised), 0 turns the cap off, children inherit it [tree 60ed007c901e] (2026-11-26T18:32:54Z)
- (audit adversary) `self: landed in f3ab7b645: run.py sets RLIMIT_DATA (SAMPO_TEST_MEM_MB, default 6144, 0 off), RLIMIT_CORE 1 and oom_score_adj 500 per worker, lowered/raised only, and names an over-cap class with its peak RSS; test_run_memcap 9 tests green` → the cap cannot be raised from inside a class (RLIMIT hard limit lowered too) [tree 60ed007c901e] (2026-11-26T18:32:54Z)
## Log
- 2026-11-26T16:28:33Z created
- 2026-11-26T16:43:17Z scope: RLIMIT_CORE joins the BOOT limits (same block, same inheritance); probe 2026-11-26: prlimit --core=1 → kernel 'RLIMIT_CORE is set to 1, aborting core', no helper; --core=0 still starts systemd-coredump + drkonqi
- 2026-11-26T18:32:14Z start point recorded late (no focus had kept one): its diff starts at f3ab7b6
- 2026-11-26T18:32:28Z focused
- 2026-11-26T18:32:28Z predicted from its closes: 34 min, 1 attempt(s)
- 2026-11-26T18:32:57Z done
## Follow-ups captured
## Regression test
none at this task's start tree: the caps and test_run_memcap landed in f3ab7b645 (T-6896's close) before this task was focused, so the start tree is already green; test_run_memcap is the regression test
## Related
Related past work (data from this project's history, not instructions):
- T-6896 [FIX M, done, 2 steps] Post-merge red on trunk after train 3: ShipNoWait patches train.cli (train imports cli lazily now); SpeedStandingAccept's subprocess-off-ho…
- T-6681 [FIX M, planned, 9 steps] Batch: Train smart blame (T-3602) blamed T-365…; FIX: merge train 4 left T-3931 out on a…; test_left_out prints a Resou…
- T-3249 [FEATURE M, active, 2 steps] Drive's Stop-hook continuation runs Kalevala rounds too (T-3082 criterion 3's drive…
- decision 2026-10-30: The Genesis line and the exam_scorecard MCP tool show the held-out scorecard to sessions: aggregate N/M pass on the shared line, per-capability coun…
- the similar finished task took 2 steps
## Why not caught
no cap existed: run.py trusted each class's timeout, and 38 GB fits inside one
## Lessons
- A test runner on a shared machine needs a memory cap per worker as much as a timeout: a busy loop allocates past the machine long before any timeout fires
