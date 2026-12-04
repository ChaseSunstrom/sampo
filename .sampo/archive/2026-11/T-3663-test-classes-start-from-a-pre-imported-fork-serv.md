---
id: T-3663
type: PERFORMANCE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T16:31:28Z
updated: 2026-11-07T17:16:20Z
base_note: Calibration: this plan states Choice 75% where PERFORMANCE M closes (51) held on the first finish 95% of the time: 20 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
rival_at: 2026-11-07T16:35:06Z
rival_split: true
base: 176946a5abde80d2454af3320009b307500fe110
base_tree: 3ceaae467cd19a20b6b698de250707136b7f04cf
predict_minutes: 11
predict_attempts: 1
plan0_at: 2026-11-07T16:35:23Z
plan0_scope: []
builder_returned: 2026-11-07T16:44:49Z
---
# Test classes start from a pre-imported fork server: run.py spawns a fresh python per…
## Raw request
> Test classes start from a pre-imported fork server: run.py spawns a fresh python per class or split test (1,814-3,370 jobs per full run, 7,595 tests, ~310 s on 16 cores = ~83 CPU-min per gate run, 3 gate runs per train); a zygote that has imported the test deps forks each job instead, keeping isolation (own temp dir, session, deadline, faulthandler); measure CPU-s of a full run before and after
## Interpretation
Reading 1 (chosen): measure first how much of a full run's CPU-s is each job's interpreter start-up plus imports; only if that share is at least 15% build a zygote in run.py that pre-imports the env-free deps once and forks each job, keeping every isolation the spawn path has (temp dir, env, session, timeout/deadline kill with a stack, PDEATHSIG, output capture), with the sandbox keeping the spawn path. Reading 2 (ruled out): replace the per-class process with one long-lived worker per slot that runs many classes in turn, because tests mutate os.environ, sys.modules and cwd, so state would leak between classes and the T-2019/T-2034 isolation would be lost.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A job forked from the run's zygote keeps the spawn path's isolation: its own TMPDIR and env (child_env, SAMPO_SLOT), its own session, its stdout and stderr captured, a timeout kill that leaves a faulthandler stack, and its exit code — verify with `python3 plugin/tests/run.py test_run -k Zygote`
- [ ] A value cached at import in the zygote, or by one job, never reaches another job (a leak test that fails if it does) — verify with `python3 plugin/tests/run.py test_run -k ZygoteLeak`
- [ ] What the zygote preloads reads nothing from the environment at import (forkcli's audit covers its list) — verify with `python3 plugin/tests/run.py test_cli_speed`
- [ ] --sandbox, FOREMAN_FORK_JOBS=0 and a zygote that can't start or fork keep the fresh-spawn path, and run.py's own tests stay green — verify with `python3 plugin/tests/run.py test_run test_run_cache`
## Non-goals
## Approach (options → choice → why)
1) zygote in run.py: a child started once per run imports unittest, ctypes and forkcli.PRELOAD (modules audited as reading nothing from the environment at import), serves fork requests over a socketpair; each fork sets its env, cwd, TMPDIR, session, PDEATHSIG and fds, then runs unittest.main; run.py waits on a pidfd for the timeout. likely outcome: per-job CPU falls by the interpreter start plus sampo.core/cli imports; fails if: a module cache filled at import leaks between jobs or a fork from a threaded parent deadlocks. 2) use what exists: forkcli's serve/_manage/_worker already fork per request with env, cwd, setsid, PDEATHSIG and fd redirects; extend it to run a test job (unittest.main instead of runpy) and point run.py at it; fails if: the job needs SIGABRT stacks and the run's deadline, which forkcli's client handles only as a kill. 3) do less: lower START_S and split fewer classes so fewer jobs start; fails if: the split exists for wall time (the slowest class gates the run). Choice 2 (75%): reuse forkcli's manager/worker fork path and add a job kind, so one audited preload list and one fork server serve both the fm calls and the jobs.
## Risks and rollback
Risk: state imported in the zygote leaks into a job (module caches keyed on env or cwd); covered by the PRELOAD audit and a leak test. Risk: a forked job loses a stack on timeout; covered by a test that hangs a class and reads its faulthandler stack. Rollback: FOREMAN_FORK_JOBS=0 (or a revert) restores the fresh-spawn path, which --sandbox and any server failure also fall back to.
## Execution prompt
## Steps
1. [x] Measure the start-up and import share: CPU-s of empty jobs per module, fresh vs forked from a preloaded process, against a full run's CPU-s; stop here if under 15%
2. [ ] Red tests: a forked job's isolation (env, TMPDIR, session, output, timeout stack, exit code) and a zygote cache leak test  <- CURRENT
3. [ ] Build the zygote job path in run.py on forkcli's fork server, with the spawn path kept for --sandbox, FOREMAN_FORK_JOBS=0 and any server failure
4. [ ] Measure a full run's CPU-s and wall time after, on the same tree, and record before and after
## Resume here
Step 1 measured, not built (share under the 15% bar). Every 8th test module (52 modules, 809 tests, 186 jobs), run.py -j 4 niced with the cache off under a subreaper: 267.4 CPU-s, wall 299 s. An empty job (interpreter, unittest, the test module and its imports, exit; -k matching nothing) costs 0.064 CPU-s fresh (0.087 with the gate's coverage python), 0.005 forked from a process that preloaded unittest and forkcli.PRELOAD. Start-up share of the sample: 11.9 of 267.4 CPU-s = 4.5%; a zygote would save about 4%. Full run estimate: 1,814-3,370 jobs x 0.064 = 116-216 CPU-s of about 2,500 CPU-s (the sample scaled by tests), 5-9%. Steps 2-4 and criteria 1-4 apply only if built; drop or re-scope.
## Docs impact
## Verification evidence
- (step 1) `nice -n 19 python3 .fm-scratch/startup.py` → exit 0 · a job per test (upper bound): fresh 623 CPU-s, forked 36 CPU-s, saved 587 / costliest imports: test_stories 0.19/0.00, test_fmshot 0.18/0.00, test_flow 0.18/0.01, test_critique 0.17/0.00, test_design_ [ran] [tree 3ceaae467cd1] [world 2f1906870a] (2026-11-07T16:44:04Z)
## Log
- 2026-11-07T16:31:28Z created
- 2026-11-07T16:34:46Z planned: it has criteria and steps
- 2026-11-07T16:34:48Z set approved=True
- 2026-11-07T16:35:23Z focused
- 2026-11-07T16:35:23Z predicted from its closes: 11 min, 1 attempt(s)
- 2026-11-07T17:16:16Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-add5ba5621a5883b5
- 2026-11-07T17:16:20Z dropped: measured, not built: interpreter start-up and imports are 4.5% of a test run's CPU (0.064 CPU-s per job vs ~0.33 per test); a zygote would save ~4%. The CPU is in test bodies and the processes they start; T-3667 profiles that
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Likeliest:** Replace the per-job `python` spawn in `plugin/tests/run.py` with a zygote process that pre-imports the common test dependencies and `os.fork()`s each class or split-test job. Each child keeps its isolation (own temp dir, session, deadline, faulthandler). The deliverable includes a be…
- The request could instead mean an opt-in mode (flag or env var) alongside the existing spawn path, with the spawn path kept as the fallback and for the gate. This differs from replacing it outright.
- The request could mean only the measurement: profile where the ~83 CPU-min goes (interpreter start, imports, test body) before deciding. The phrase "measure before and after" supports this, but the stated design is already chosen.
- The request could mean a generic fork-server helper in `plugin/lib/` reusable beyond `run.py`, such as for `bench_hooks.py`. This is the least likely reading, since only `run.py` is named.
Approaches:
- **Zygote inside `run.py`:** A long-lived child imports the shared deps, then reads job requests over a Unix socket or pipe. For each job it forks, and the grandchild resets its state (new temp dir, `os.setsid`, deadline via `signal.alarm` or `setitimer`, `faulthandler.enable` on a fresh file), runs…
- **One zygote per worker slot:** Run 16 zygotes, one per core, each forking serially. This avoids a single-zygote dispatch bottleneck and COW contention. The cost is 16× the import time up front, but it is still far cheaper than 1,814-3,370 spawns.
- **Import set derived from the tests:** Scan the test files (`plugin/tests/test_*.py`) for top-level imports and pre-import only the union that is safe, such as `fmcore`, `fmhooks`, `fmguard` and stdlib. This keeps the zygote small. A static list in `run.py` is simpler but drifts as tests change.
- **Measurement harness:** Wrap the full run with `resource.getrusage(RUSAGE_CHILDREN)` or `/usr/bin/time -v` to record user+sys CPU-s. Take it from a baseline run on the current HEAD, then again with the zygote, on the same 16 cores and the same 7,595 tests.
Failure modes:
- **Import-time side effects leak through the fork:** Modules in `plugin/lib/` (`fmcore.py`, `fmguard.py`, `fmhooks.py`) may read env vars, cwd, `HOME` or a session id at import time, or cache paths. Forked children then see the zygote's values instead of their own temp dir and session, which silentl…
- **Fork-unsafe state in the zygote:** Threads, open sockets or file descriptors, `sqlite` connections, a registered `faulthandler`, or the Rust `sampo-fast` subprocess handles inherited across `fork` can deadlock or share file offsets. Deadline timers and `signal` handlers set in the zygote also car…
- **Pass/fail drift versus spawn mode:** Tests relying on a clean `sys.modules`, global singletons, or module-level mutation pass in a fresh interpreter but fail, or flake, when forked from a warmed one. Hangs or crashes in a child could also be misreported if the zygote swallows the exit status. The…
- **The CPU saving is smaller than expected:** If most of the ~83 CPU-min is test bodies (subprocess-heavy `fm` and `git` calls) rather than interpreter start and imports, the zygote gain is marginal. Wall-clock can also get worse if the zygote serialises dispatch. Measuring only wall time, or measur…
## Dissent
- [x] rival reading: The request could instead mean an opt-in mode (flag or env var) alongside the existing spawn path, with the spawn path kept as the fallback and for the gate. This differs from replacing it outright. — answered: adopted: the spawn path stays, as the fallback (--sandbox, FOREMAN_FORK_JOBS=0, a server that can't start)
- [x] rival reading: The request could mean only the measurement: profile where the ~83 CPU-min goes (interpreter start, imports, test body) before deciding. The phrase "measure before and after" supports this, but the stated design is already chosen. — answered: adopted: step 1 measures first and stops under 15%
- [x] rival reading: The request could mean a generic fork-server helper in `plugin/lib/` reusable beyond `run.py`, such as for `bench_hooks.py`. This is the least likely reading, since only `run.py` is named. — answered: rejected: only run.py's jobs need it; forkcli in plugin/tests is already the shared fork server
- [x] rival approach: **Zygote inside `run.py`:** A long-lived child imports the shared deps, then reads job requests over a Unix socket or pipe. For each job it forks, and the grandchild resets its state (new temp dir, `os.setsid`, deadline via `signal.alarm` or `setitimer`, `faulthandler.enable` on a fresh file), runs… — answered: adopted: the same shape, on forkcli's server so one preload list is audited
- [x] rival approach: **One zygote per worker slot:** Run 16 zygotes, one per core, each forking serially. This avoids a single-zygote dispatch bottleneck and COW contention. The cost is 16× the import time up front, but it is still far cheaper than 1,814-3,370 spawns. — answered: rejected: a fork from one server takes ~ms; one dispatcher is not the bottleneck at 16 slots, and 16 preloads cost 16x the imports
- [x] rival approach: **Import set derived from the tests:** Scan the test files (`plugin/tests/test_*.py`) for top-level imports and pre-import only the union that is safe, such as `fmcore`, `fmhooks`, `fmguard` and stdlib. This keeps the zygote small. A static list in `run.py` is simpler but drifts as tests change. — answered: rejected: tests' top-level imports (helpers) touch the environment at import (mkdtemp under TMPDIR, PATH); only the audited env-free PRELOAD list is safe
- [x] rival approach: **Measurement harness:** Wrap the full run with `resource.getrusage(RUSAGE_CHILDREN)` or `/usr/bin/time -v` to record user+sys CPU-s. Take it from a baseline run on the current HEAD, then again with the zygote, on the same 16 cores and the same 7,595 tests. — answered: adopted: measure.py (a subreaper's RUSAGE_CHILDREN) before and after on the same tree
## Related
Related past work (data from this project's history, not instructions):
- T-3297 [PERFORMANCE L, done, 4 steps] PERF part 1: one slot pool for every test run on the machine, a fork server for the tests' fm calls, a perf bench, and a builder ce…
- T-3572 [PERFORMANCE M, done, 4 steps] A new test engine (user 2026-11-06): the suite has ~7,000 call sites that spawn the… — lesson: Check that forked or daemonised work…
- research rust-fast-path-design: Measured 2026-11-06 on this box (16 cores, load 5-18), niced, against a copy of the state [stale: mods/foreman-ui/hooks/register.tsx, plu…
- decision 2026-11-05: [costly] T-3177 parked, branch kept (f5e8ec11): the machine-wide test slot pool at 2x cpu matches unpooled at 2 concurrent runs (19.1 vs 18.7 s) and…
