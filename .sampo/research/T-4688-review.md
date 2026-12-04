## Verdict
**Changes needed.** I found no CRITICAL or HIGH defect. Two MEDIUM items should be fixed before it lands: the per-job fairness bound and the timing-dependent tests. I read the code only and ran no tests.

## lens: performance / scheduling

- MEDIUM — plugin/tests/run.py:193,204 — `fair_end = now + FAIR_MAX` is reset on every `cpu_slot` call, so the 120 s limit applies per job, not per run. `LOW_MAX` uses a process-wide window (`_LOW["until"]`) and this does not. A live but stuck waiter (SIGSTOPped or cgroup-frozen builder, or a hung process) keeps its `wait-`/`prio-` marker. Every over-share holder then refuses free slots for up to 120 s on each job. A 400-job, 6-thread run could lose about 400/6 × 120 s ≈ 8000 s, with free slots idle. Dead waiters are handled: the kernel drops the flock and `_waiter_pids` unlinks the marker. Fix: start one process-wide yield window at the first refusal, then stop yielding for a cooldown, as `_LOW` does. Confidence: high on the code path, not reproduced.
- LOW — plugin/tests/run.py:159-184,321-326 — The race is not closed against run.py versions without the inode check. The old `_take` does `open(O_CREAT)`, then `flock`, with no check. A new `tidy_slots` can lock and unlink between those two calls, and the old process then holds an orphan inode. A fresh file of the same name lets slot k be held twice. It only affects files at or above the tidier's n (a larger pool during a `sampo cpu cap` change, or pre-T-4650 `x0`/`x1`). The window is microseconds, once per process. Fix: document the residual, or skip files younger than a few seconds. Confidence: plausible.
- LOW — plugin/tests/run.py:171 — `name.isdigit()` is true for "²", but `int("²")` raises ValueError, which would crash `cpu_slot` on an odd file name in the slot folder. Fix: `name.isascii() and name.isdigit()`, or wrap in try/except.

## lens: tests

- MEDIUM — plugin/tests/test_run_lend.py (the withdraw-marker test, about lines 410-429) — The main thread watches for 1.0 s but `FAIR_MAX` is 1.2 s. If the thread stalls past 1.2 s on a loaded machine, a `prio-` marker legitimately appears and the test fails. Fix: set a large `FAIR_MAX`, then close the waiter's fd to release it.
- MEDIUM — plugin/tests/test_run_lend.py (Scenario, about lines 533-542) — `done <= 12` and `both >= 2` assume process B starts and imports run.py within about 1 s of A, whose whole run takes about 3-4 s. That is flaky under load. The `top <= ORDINARY` assertion and the off-switch assertion (`done > 12`) are sound. Fix: have A wait until B has taken its first slot, using a marker file, before the timed phase.
- LOW — The suite has no test for a stuck-alive waiter, the per-run bound, or the `isdigit` crash.

## Other lenses
- **Deadlock/livelock:** no defect. A refusal needs the refuser to hold at least its entitlement while the waiter holds less, so two runs cannot refuse each other. A prio run withdraws its marker when it refuses (`_unmark`). Low runs have no markers.
- **Starvation (T-3614):** none either way. The gate is guaranteed at least half the ordinary slots, and builders get at least their cap. The gate drops from 6-wide to 3-wide while a builder waits, which is the intended trade.
- **Oversubscription:** no new path past the pool. The inode check closes the new-version race, and `slot_holders` probes can only cause transient under-use.
- **Off switch:** `SAMPO_SLOT_FAIR=0` restores the old loop (no tidy, `share` false, same marker logic). The only deviation is that the `_take` inode check stays on, which is harmless. The `FOREMAN_` alias is handled.
- **Cost at scale:** `_over_share` adds a listdir and about 10 flock probes per poll. That is negligible.

## Acceptance criteria
1. Small run gets a slot, one slot per run, lending off keeps old behaviour: met by code and test reading; not run.
2. No oversubscription, unheld slot files beyond the pool removed: met by reading, with the old-version race residual above; not run.

## Implicit decisions
- A "run" is one run.py pid, not one gate or task.
- A prio run is entitled to half the ordinary slots.
- `FAIR_MAX` is 120 s per job.
- Tidy runs once per process and pool size, only when fair is on.
- The inode check is always on.
- Holder pids are read from slot-file contents.
- Tests patch `os.getpid` globally.
- Old-version lanes ignore fairness.

## Not checked
I ran no tests. I read `test_slot_own_share.py` and the grep of `test_slot_priority.py`, but did not trace their fair-path interaction. I did not read `test_slots.py` or `test_nice_runs`, observe a multi-run.py gate, or check macOS. I did not check whether CHANGELOG or the MASTER map needs an entry.

**Before landing:** fix the process-wide bound, widen the two test margins, and add the `isdigit` guard.

**Noticed:** orphan `.prio-*`/`.wait-*` temp files remain if a process dies between create and rename (pre-existing, no cleanup).
