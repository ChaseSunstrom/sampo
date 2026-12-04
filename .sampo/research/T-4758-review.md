**Verdict: changes needed.** One regression in the guard fix (HIGH). The rest is sound or minor. I could only read, not run, so nothing below was run.

## lens: adversary (fmguard.py)
- HIGH — plugin/lib/fmguard.py:7304,7310 — `found[:] = pre` discards findings the first (0.2 s) read had already appended. `_check_script`'s docstring (6868) promises they are kept, and the old code kept them. Input: a script with `rm -rf ~/x` first, then about 30000 `echo hi` lines, so both reads run out of budget. The first read finds `rm-outside`, the reset drops it, and the fallback (`_rm_hit`, which only flags `~`, `/` and `$HOME`, plus `_unfinished_removal`, which needs a prior cd out) does not see it. The script is allowed unread. No test covers this, because the new tests use budget 1e-6 and so never produce partial findings. Fix: delete line 7310, or snapshot the first read's findings and restore them. — confidence high. CONFIRMED.
- MEDIUM — fmguard.py:6957-7000 (`_unfinished_removal`) — The cd-out rule is bypassed by `if cd /; then rm -rf etc; fi`, `cd /; \rm -rf etc`, `cd /; X=1 rm -rf etc`, `cd /; "rm" -rf etc`, and `cd ./a/../..`. Fix: strip `if`/`while`/`!`/`env`/assignments, quotes and backslashes from the verb, and resolve cd targets with `normpath`. — confidence high. CONFIRMED.
- MEDIUM — fmguard.py:7311-7322 — With both budgets spent, the fallback still allows unread absolute `rm -rf /opt/data`, credential reads, writes into `/etc`, `git push --force` and interpreter one-liners. Padding up to 256 KB reaches an allow. This predates the change, but only the cd-out relative removal is closed. Fix: refuse when both reads ran out and any `_DESTRUCTIVE_WORD` is present. — confidence medium. CONFIRMED.
- LOW — `_unfinished_removal` strips leading words with `words = words[1:]`, which is quadratic on `"sudo " * 50000`, and it runs outside the timer. The hook timeout is 5 s with `onFailure: block`, so this can only block the guard itself. Fix: index instead of slicing. — confidence medium. PLAUSIBLE.
- LOW — A cold padded script with a destructive word now costs up to 2.2 s CPU (0.2 s + 2.0 s) per variant, against 0.2 s before and a 5 s hook timeout. A timeout blocks rather than allows.

Checked and sound:
- `ITIMER_PROF` counts only this process's CPU, so machine load does not trip it.
- The one-shot timer is re-armed with a fresh window at 7306.
- The cache key includes the file digest and the guard hash, so budgets do not cross-contaminate.
- A nested `_OverBudget` is re-raised to the outer read.

## lens: run.py `_run_one`
- LOW — run.py:2342-2354 — `p.wait()` replaced `communicate()`, and the non-timeout path never kills the class's process group. A non-detached grandchild now outlives a green class. Before, `communicate()` waited for it until the timeout. Fix: `os.killpg(p.pid, SIGKILL)` after the wait, suppressing `ProcessLookupError`. — confidence medium. PLAUSIBLE.
- Sound: stderr goes to `tmp/.runerr` and is read before `clear_folder` removes it. The "Ran N tests" parse still works. The timeout tail is kept. The early-exception path still removes the folder.

## lens: tests
- Sound: the `*NoProc` classes patch `run.HAS_PROC=False` and `slanes.PROC`, so they drive the real lsof and ps branches (`proc_table`, `proc_facts`, `holders`, `deep=True`).
- LOW — `_family()` still reads the real `/proc` first. The ancestors' ps branch is covered separately by the test at test_leftover_procs.py:498.
- LOW — `cpu_scale(cap=12)` lets a test bound reach 18 s, 60 s or 6 s. A 20x slowdown can pass `lint_verify` and 30x can pass `works.inspect`. A quadratic regression still fails. Calibration happens after `spent` is computed, so it is not counted.
- The `@unittest.skip` in `RunClearsFolderNoProc` skips a /proc-only test in a new subclass, so no existing test is narrowed.

## Acceptance criteria
- (a) Partly met. The forcing test exists and cd-out relative removals are refused, but the partial-findings regression and the bypasses above weaken it.
- (b) Met for the table and facts branches. I did not read the `test_run_orphan` and `test_train_trunk_moved` changes beyond the diff text.
- (c) Met, with the cap of 12 as the caveat.

## Implicit decisions
- The hard budget defaults to 10x the soft one.
- The second read runs only when a destructive word is present.
- The cd-out rule is narrow.
- stderr goes to a file and the code uses `wait()`.
- `QUIET_LOOP_CPU=0.021` and cap 12.
- Real `lsof` and `ps` stand in for `/proc`.

## Not checked
Anything needing execution, timings, macOS behaviour, `lanes.py` use of `PROC` beyond the traced paths, docs and file-map consistency, and the CI 1993 s overrun.

**Noticed:**
- run.py:2346 comment still says "after communicate reaped it".
- `from helpers import cpu_scale` is imported inside functions in test_guard_exec_vectors.py.
- `NEEDS_TOOLS` silently skips the NoProc classes when lsof or ps is missing.
