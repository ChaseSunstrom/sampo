---
id: T-10238
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T22:31:31Z
updated: 2026-12-03T18:39:28Z
asked: derived
trigger: discovered
group: recurring user feedback, no cause linked
rival_at: 2026-12-03T18:31:35Z
rival_split: true
---
# Max agents without CPU issues, all fixes done fast (K-9DCC60, said 5x)
## Raw request
> max agents without CPU issues, all fixes done fast (K-9DCC60, said 5x)
> CONTEXT: K-9DCC60 reported again on 2026-11-28T21:31:32Z: said again and again within 7 days with no task linked; the earlier cause was wrong or incomplete
## Interpretation
Reading 1 (chosen): the user wants many agents (builders cap is already 100) to run at once without the host being starved and with fixes still landing fast. Today the 16 test slots equal the core count and every run.py shares them, so tests alone hold 14.4 of 15 busy cores, the 1-minute load sits near 39 on 16 CPUs and /proc/pressure/cpu some avg10 is above 50. run.py --held shows where the slot-seconds go: the priority kind (train and land gates, 20 runs) holds about 139000 slot-s, the low kind (post-merge verify, 18 runs) about 62500 slot-s with 111600 s waited, and ordinary runs (168 runs, the fixes a builder waits on) only about 16400 slot-s with 52600 s waited. The gap is that deferrable work (low rank) only yields to a waiting ordinary run, never to measured CPU contention, so when the host is already contended it keeps taking freed slots and the fixes queue behind it. Reading 2 (ruled out): raising the builder cap (lanes.BUILDERS_MAX is 100 already and sampo lane max shows 100) or capping total CPU with a quota (sampo cpu cap exists, the session is already CPUWeight=idle); neither changes the order in which contended slots go to fixes.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a low-rank run.py class waits for a free slot while the CPU pressure reading is over the bar and takes it once the reading drops or LOW_MAX passes, while ordinary and priority runs take it at once under the same reading — verify with `python3 plugin/tests/run.py test_slot_pressure`
- [ ] the existing slot, fair-share and low-rank tests stay green — verify with `python3 plugin/tests/run.py test_run`
- [ ] the pressure bar and the SAMPO_PSI_FILE override are named in the cpu_slot docstring and in the sampo cpu help or docs, and a missing or unreadable pressure file means no extra waiting — verify with `python3 plugin/tests/run.py test_docs`
## Non-goals
## Approach (options → choice → why)
Option 1: make the low-rank slot takers in tests/run.py cpu_slot also yield while the kernel's CPU pressure (the some line of /proc/pressure/cpu, avg10) is over a bar, bounded by the existing LOW_MAX so a low run is never starved for good; ordinary and priority runs unchanged; a SAMPO_PSI_FILE override stands in for the proc file in tests; likely outcome: post-merge verify and other low runs stop piling on a saturated host, ordinary fix runs get the freed slots sooner, load and pressure fall with no loss of landings. Option 2: use-what-exists: lower SAMPO_SLOTS or run sampo cpu cap to cut test CPU; likely outcome: load falls but every run, fixes included, gets slower, which fails the 'fixes done fast' half. Option 3: do-less: only add a pressure line to sampo cpu and the scorecard; fails if the user still sees the host saturated and fixes queued, since nothing changes the admission order. Option 4: gate lane starts on PSI instead of the load average in core.host_strain; fails if it starves lanes again (T-4175 was exactly the load gate counting Sampo's own niced runs), and builders are not what holds the CPU, test runs are. Choice 1 (65%): it reuses the existing low-rank yield (T-4570, LOW_MAX) and adds one measured signal, so it is small, testable with a fake pressure file, and cannot hang a run because the yield is bounded.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Read tests/run.py cpu_slot, _builder_waiting, LOW_MAX and the SLOT_LOW path; read doctor.py PSI_CPU for the existing parse; write failing test_slot_pressure first (fake pressure file over the bar: low waits, ordinary and priority do not; file missing: no wait; reading drops: low takes the slot; LOW_MAX passes: low takes it)  <- CURRENT
2. [ ] Add a pressure reader to tests/run.py (some avg10 from /proc/pressure/cpu or the SAMPO_PSI_FILE override, None when unreadable) and a bar constant, and make the low branch of cpu_slot also leave the slot while the reading is over the bar, bounded by the same LOW_MAX window; record the yield in the closing slot notes as its own reason
3. [ ] Run test_slot_pressure and test_run in the foreground; document the bar and the override in the cpu_slot docstring and the cpu docs; run python3 plugin/tests/run.py --held before and after a short real run and note the low waited and ordinary waited seconds in the evidence
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_slot_pressure` → ✗ exit 1 · run.py: no test matches test_slot_pressure [ran] [world c30dcdb9a4] (2026-12-03T18:39:28Z)
- (ac 2) `python3 plugin/tests/run.py test_run` → ✗ exit 124 · not run class: test_run_cache.Main / run.py: stopped at its deadline [ran] [world c30dcdb9a4] (2026-12-03T18:39:28Z)
## Log
- 2026-12-02T22:31:31Z created
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Complaint plus standing directive (likeliest).** Foreman/sampo should run as many parallel agents as the machine can bear without CPU overload, and push queued fixes through quickly. It recurs because the lane or concurrency limit (`plugin/lib/sampo/lanes.py`) is static, too low, or blind to CPU,…
- **Capture failure.** The "again and again within 7 days with no task linked" part is the bug: a repeated user ask (K-9DCC60) never becomes a task, so the detector or linker in `plugin/lib/sampo/hooks.py` or `core.py` must create or link one. The earlier "cause" may have been about this.
- **One-off operating instruction.** "Drain the open fixes now, with maximum fan-out." No code change is needed beyond dispatching the existing tasks in `.sampo/tasks/`.
- **CPU is the actual complaint.** Agents already fan out, but their gates (`plugin/tests/run.py`, pytest, `bench_hooks.py`, cargo builds) saturate the CPU. The thing to bound is heavy subprocesses, not the number of agents.
Approaches:
- **Load-adaptive admission in `lanes.py`.** Compute the cap at each dispatch from `os.sched_getaffinity`, loadavg or `/proc/pressure/cpu` and available memory, and refill a slot as soon as an agent finishes. A fixed user-configured cap stays as an upper bound.
- **Split agent slots from heavy-work slots.** Agents are mostly waiting on the API, so allow many of them. Gate test, build and bench commands behind a machine-wide semaphore (flock tokens) across sessions and worktrees, applied via `fmguard.py` or the gate runner in `fmcli.py`.
- **Lower priority and bound inner parallelism.** Run agent gates under `nice`, `ionice` or cgroup `CPUQuota`, and cap pytest workers and `CARGO_BUILD_JOBS` per lane. This protects responsiveness but does not raise throughput by itself.
- **Make the directive durable and enforced.** Inject "dispatch up to N now" from `hooks.py` when there are ready tasks and free slots, and link K-9DCC60 to a task. This addresses the case where capacity exists but the lead never uses it.
Failure modes:
- **Wrong root cause again.** Raising a number in `lanes.py` changes nothing if the real limit is elsewhere: file-ownership overlap, serial merging in `train.py`, the harness's own subagent limit, or the lead not dispatching. Measure what is holding ready tasks back, and read the earlier K-9DCC60 fix…
- **Load signal lags or collides.** The 1-minute loadavg lets a burst of agents be admitted before it rises, and several sessions can each read "idle" at once. Admission needs reservations shared under a lock. Heavy load from unrelated processes must not drive the cap to zero.
- **Leaked or deadlocked slots.** A crashed or killed agent that keeps its token starves the pool, and a gate that calls another gated command (`run.py` spawning `fm`) can deadlock on the same semaphore.
- **Speed bought with false results.** Under contention, timing checks like `bench_hooks.py` and hook timeouts fail spuriously, so fixes loop and finish later. Benchmarks need exclusive execution, and "fast" must not skip gates.
## Dissent
- [x] rival reading: **Complaint plus standing directive (likeliest).** Foreman/sampo should run as many parallel agents as the machine can bear without CPU overload, and push queued fixes through quickly. It recurs because the lane or concurrency limit (`plugin/lib/sampo/lanes.py`) is static, too low, or blind to CPU,… — answered: rejected: the builder cap is already 100 (sampo lane max shows it) and lanes.host_strain already refuses lane starts on load; builders are not what holds the CPU, test runs are (sampo cpu: tests 14.4…
- [x] rival reading: **Capture failure.** The "again and again within 7 days with no task linked" part is the bug: a repeated user ask (K-9DCC60) never becomes a task, so the detector or linker in `plugin/lib/sampo/hooks.py` or `core.py` must create or link one. The earlier "cause" may have been about this. — answered: rejected: the repeat pass already filed this concern as T-10238 (concerns.jsonl repeat event, 2026-12-02), so the capture works; the open question is the cause, which this plan names
- [x] rival reading: **One-off operating instruction.** "Drain the open fixes now, with maximum fan-out." No code change is needed beyond dispatching the existing tasks in `.sampo/tasks/`. — answered: rejected: a one-off dispatch or an injected dispatch-more line cannot lower CPU; capacity to dispatch exists (cap 100) and the host is already saturated, so more dispatch worsens it
- [x] rival reading: **CPU is the actual complaint.** Agents already fan out, but their gates (`plugin/tests/run.py`, pytest, `bench_hooks.py`, cargo builds) saturate the CPU. The thing to bound is heavy subprocesses, not the number of agents. — answered: adopted: the plan bounds heavy work, not agents: run.py's machine-wide flock slot pool already exists (reading 6), so the plan changes who gets a contended slot (low-rank runs yield to measured CPU p…
- [x] rival approach: **Load-adaptive admission in `lanes.py`.** Compute the cap at each dispatch from `os.sched_getaffinity`, loadavg or `/proc/pressure/cpu` and available memory, and refill a slot as soon as an agent finishes. A fixed user-configured cap stays as an upper bound. — answered: rejected: the builder cap is already 100 (sampo lane max shows it) and lanes.host_strain already refuses lane starts on load; builders are not what holds the CPU, test runs are (sampo cpu: tests 14.4…
- [x] rival approach: **Split agent slots from heavy-work slots.** Agents are mostly waiting on the API, so allow many of them. Gate test, build and bench commands behind a machine-wide semaphore (flock tokens) across sessions and worktrees, applied via `fmguard.py` or the gate runner in `fmcli.py`. — answered: adopted: the plan bounds heavy work, not agents: run.py's machine-wide flock slot pool already exists (reading 6), so the plan changes who gets a contended slot (low-rank runs yield to measured CPU p…
- [x] rival approach: **Lower priority and bound inner parallelism.** Run agent gates under `nice`, `ionice` or cgroup `CPUQuota`, and cap pytest workers and `CARGO_BUILD_JOBS` per lane. This protects responsiveness but does not raise throughput by itself. — answered: rejected: the session is already CPUWeight=idle (sampo cpu) and sampo cpu cap exists; both protect the user's own programs but lengthen every run, fixes included, which fails the fast half. Inner par…
- [x] rival approach: **Make the directive durable and enforced.** Inject "dispatch up to N now" from `hooks.py` when there are ready tasks and free slots, and link K-9DCC60 to a task. This addresses the case where capacity exists but the lead never uses it. — answered: rejected: a one-off dispatch or an injected dispatch-more line cannot lower CPU; capacity to dispatch exists (cap 100) and the host is already saturated, so more dispatch worsens it
