**Verdict:** approve with nits. Nothing found can print green, exit 0, or record `ok: true` after a signal. One narrow path drops the cache after a kill, and one new condition re-adds the nested-text bug.

## lens: code-reviewer

- MEDIUM — `plugin/tests/run.py:2773` (with `:2775`) — The cache is dropped when a signal arrives during the drawn-class rerun. Trigger: a class that is green in the cache and drawn (1 in 10) fails; its rerun `go(r[0])` is then killed by the end. Its result has a negative return code and its last line is the "ended from outside" line. That result matches neither `again[1]==0` nor the `elif` (`NOT_STARTED` or "the run's deadline"), so the class stays in `bad`. `drop_cache(cache)` then runs, `note_event` logs a "drop", and a "the cache is wrong, dropped" message blames the cache for a kill. Fix: add `or ended_stop(again)` to the `elif`, and guard the block with `if bad and not ENDED:`. — high
- LOW — `plugin/tests/run.py:2763` — `ENDED_TEXT not in r[2]` is a whole-output substring test, the same bug as the old deadline check. It is redundant with `not ENDED`. A real red whose output quotes the text (a failing `test_run_sigterm` assertion prints it) is skipped for the flake rerun and the cache drop. Fix: delete that clause. — high
- LOW — `plugin/tests/run.py:2916-2919` — The handler is installed before `main()`. A SIGTERM during `--last` or `--held`, or during `sweep()`, `tree()` and `classes()`, is swallowed once. The reader runs to the end and returns 0, where the signal used to kill it. Fix: install the handlers in `main()` after the two reader returns, or re-raise the signal if the pool never started. — high
- LOW — `plugin/tests/run.py:2022-2027` — `run_one` checks `ENDED` only inside `_run_one`. Every queued job first takes a CPU slot and calls `joins.start`, which writes a "running" marker. `joins.done` then writes a "red" marker for a class that never ran. Fix: `if ENDED: return cid, 1, NOT_STARTED, 0, 0.0` at the top of `run_one`. — medium
- LOW — `plugin/tests/test_run_sigterm.py:326-337` — `test_second_signal_ends_at_once` can pass without a second signal. The sleeper dies within about 1 s (one poll plus SIGABRT), so the run has probably exited when the signal is sent. Both 143 and -15 are accepted. Fix: make the kid ignore SIGABRT so the 5 s wait window is open, and assert the process is gone well under 5 s. — medium

## Checked and sound
- **(a) Green results, exit codes, record, times:**
  - Retry 1 (`:2742`): a rerun under `ENDED` returns `NOT_STARTED` or a negative code, so it never replaces the original.
  - Retry 2 (`:2754`): guarded by `not ENDED`.
  - CPU redo (`:2787`): `class_cpu` skips any job with a non-zero code, so a killed job gives no truncated CPU sample for `record_cpu` (`:2833`).
  - Every return after the summary goes through `:2898`. `ok` includes `not ENDED`. The times file excludes ended kills (negative code, no "T-1808" text) and `NOT_STARTED`.
  - The cache saves only classes that finished green with the tree unchanged.
- **(b) Children:**
  - Each worker thread polls every 0.5 s, so the SIGABRT and the 5 s `p.wait` run in parallel. With 16 classes running, the ending is about 6 to 10 s, not 80 s.
  - The 5 s wait is the `BOOT` subreaper's kill loop, then `killpg`.
  - A second signal sets SIG_DFL and leaves the class's grandchildren and temp folders to the next run's `sweep()`. That was also the behaviour before.
- **(c) Timing of the signal:**
  - Before the pool, every class returns `NOT_STARTED` and the run exits 143. The signal is not acted on until the first class tries to start.
  - After the record is written, the verdict can read OK while the exit is 143. Never a green exit.
- **(d) Handler:** it only does `list.append` and `signal.signal`. It takes no locks and prints nothing. A signal sent to the process lands on the main thread, which is blocked in `ex.map`.
- **(e) `ended_stop`:** it matches only the last line, with the class id in the prefix, and only under `ENDED`. The text is appended after the class output, so nested output cannot satisfy it. The old `"the run's deadline" in r[2]` can hide a real red. `test_run.py:372` is `assertRegex(err, r"…the run's deadline…")`. When it fails, the message quotes `err`, so the class is counted as stopped and the run exits 124 instead of FAILED. This was already the case, and the diff leaves it. Capture it as its own task.
- **(f) T-4758 conflict (its branch is not visible here; from this diff alone):**
  - Direct textual conflict at `:2353`, where `_wait_class(p, timeout)` replaces `p.communicate(timeout=timeout)`.
  - Likely conflict at the head of the `except` block, `:2355-2356`.
  - `_wait_class` itself (`:2297-2307`) calls `communicate`, so it no longer matches once stderr goes to a file.
  - `ended_stop` needs the `run.py: {cid} still running when…` line to stay the last line of `err`. If T-4758 appends anything after `err += …` (`:2365`), ended kills read as FAILED.

## Acceptance criteria
- SIGTERM and SIGINT are handled only under `__main__`: met (`:2917`).
- Running classes are named and killed, unstarted ones are `NOT_STARTED`, exit is 128+signal, and the record is not ok: met.
- A second signal ends the process at once: met in code (SIG_DFL), weakly tested.

## Implicit decisions
- The poll interval is 0.5 s. An ended class is labelled "not run", not "failed". The exit is 128+signal, overriding 124. Classes that finished green before the signal still go to the cache and the times file.

## Not checked
- I did not run the tests (no shell). `show_last` and `classes()` durations were not measured. T-4758's actual diff was not available.

**Noticed:** `plugin/tests/run.py:2717-2763` — the substring test `"the run's deadline" in r[2]` can hide a real red as exit 124. Match the last line, as `ended_stop` does.
