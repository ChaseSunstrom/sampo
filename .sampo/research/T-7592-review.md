**Verdict:** changes needed. Two findings are plausible double starts I could not fully reproduce, and four Destructive sinks are still uncleared.

## lens: intent
- MEDIUM — plugin/tests/test_serve.py (RunnerStop kill test) — AC2 sets `run_live` with `put()` and calls `_kept_lanes` directly. It kills no session and runs no pool, so it checks the marker, not the resume the user sees. Fix: run the pool with a stub session that is SIGKILLed mid-run and assert the next pool starts it. Confidence: confident. Siblings: not grepped.

## lens: adversary
- MEDIUM — plugin/lib/sampo/serve.py:1493-1499 — the run_kept branch has no `pilotsig.held(b)` or `builder_proc` check. The rescan at serve.py:2020-2027 (every 300 s) now reaches it mid-run. A pilot's lane (pilot_pid set, pilotsig.py:748) with no claude cwd in the lane passes `_occupied`, so the pool starts a session beside it. Repro: brief status active, run_kept=L, live pilot_pid, `_cwds()` empty, so `_kept_lanes` returns it. Fix: apply the run_live branch's held and builder_proc checks to run_kept too. Confidence: plausible. Siblings: serve.py:1478-1492 (the run_live branch has the checks).
- MEDIUM — plugin/lib/sampo/lanes.py:10590-10601, with serve.py:1484-1487 — `_busy_dirs` silently drops unreadable /proc entries. A session in another PID or mount namespace, or another uid, is then invisible to `_occupied`. The run_live branch relies on `builder_proc`, which is checked only when recorded. Repro: mock `slanes._cwds` to return [] while a live process has cwd L; the test should assert no resume. Fix: refuse the run_live resume when any /proc entry was skipped, or when no builder_proc is recorded. Confidence: plausible. Siblings: lanes.py:10604-10617 (`_lsof_paths`).
- LOW — plugin/lib/sampo/serve.py:1906-1908 — `ended()` now calls `_mutate_waiting`, which can raise LockTimeout after the last retry. That exception reaches the `except BaseException` handler (serve.py:2158-2165), which stops live sessions. This is the past "no LockTimeout guard" nit, now on a new call. Fix: catch LockTimeout around the pop. Confidence: plausible. Siblings: serve.py:1538, 1556.
- LOW — plugin/lib/sampo/serve.py:81 — `_stop(proc, signal)` passes a second argument that `_stop` never uses. This is a recurrence of a past nit. Fix: drop the parameter. Siblings: serve.py:2214 (not read).
- Not cleared (open per the brief): serve.py:1438, 1442 and 2214 (`c.kill_group`, `_stop`) and serve.py:1679 (`os.unlink`). I did not read their bodies, so the Mock, None, 0, 1, -1, "" and "/" cases are unverified.

## lens: edge
- MEDIUM — plugin/lib/sampo/serve.py:1493-1499 — `busy` None (an lsof timeout or a `_cwds` failure) now means no resume. Before, `_occupied(path, None)` was False and the lane resumed. This is a liveness regression, not a double start. Fix: restore the prior resume on None, or make it explicit and tested. Confidence: confident. Siblings: serve.py:1484 (the run_live branch, where None is intended).
- LOW — plugin/lib/sampo/serve.py:2020-2027 — the rescan runs `_kept_lanes` every 300 s per pool: a 4 MB log read, a full `load_briefs`, and a `_cwds` scan (lsof where /proc is missing). Unmeasured. Fix: run the rescan only when a run_live or run_kept marker exists. Confidence: plausible. Siblings: none found.

## Acceptance criteria
- AC1: not verifiable from the code. The except handler leaves `run_live` set (serve.py:2158-2165), so the next pool sees it. The test was not run.
- AC2: met in shape only; the test sets the marker by hand (see intent).
- AC3: not verifiable. The rescan exists at serve.py:2020-2027; no test was read for it.

## Implicit decisions
- Runner stops are capped at RUN_STOPS_MAX=3, separate from RECOVERIES_MAX.
- The rescan period is 300 s.
- `busy` None means no kept resume.
- `run_live` is kept on the except and paused paths, by design.

## Not checked
- The test run; the bodies of `kill_group`, `_stop` and `_handoff_take`; `cmd_run` LOCK_WAIT restore (past nit); `pilotsig.held` and the pilot's cwd (inferred from pilotsig.py:715-758); whether a task kept in this run can be queued twice by the rescan.

**Noticed:** the RunnerStop criteria should drive the pool, not internal functions; the LOCK_WAIT restore nit in cmd_run is still open; the rescan's resume of orphan lanes needs its own acceptance criterion.
