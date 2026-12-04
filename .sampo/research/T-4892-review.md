**Verdict:** changes needed

## lens: intent
- HIGH — plugin/lib/sampo/cli.py:7527 — The request's core ask is not built. It asked to sum recorded class seconds before running and, past the deadline, keep the `_lock_rank` head. The diff never trims the selection (`_lock_rank` appears nowhere in it). It raises the deadline and retries more instead. The "done when" (a one-function train.py edit's affected set finishes inside 1200 s) is covered by no AC. `sized_limit` can allow a deadline well over 1200 s. — Trim the selection to the lock-ranked head past the budget, or record why that was dropped and add a measured 1200 s criterion. — CONFIRMED
- MEDIUM — plugin/lib/sampo/train.py:3116 — The test criteria check stubbed internals (`cut()` fabricates `progress`), not the user-visible result. — Add an end-to-end test where `cli._check_affected` emits `progress` and `train` reads it.

## lens: adversary
- HIGH — plugin/lib/sampo/cli.py:7474 — `_estimate` appends ` --estimate` to the whole command, but `affected()` joins commands with ` && ` (cli.py:7321, and :7316 adds the shape-class command without `--shape-green`). Its guard only rejects `|`. For `A && B`, bash runs `A` (the real affected suite) for up to 30 s, and `--estimate` reaches only `B`. When `subprocess.run` times out it kills bash only, so the `run.py` child carries on as an orphan holding test slots. The estimate then covers just the four shape classes, so `known` is tiny and the deadline stays at the fixed limit. Trigger: `sampo check --affected --hold --evidence ID`, which the held line itself tells users to run. Any other `run.py` that ignores unknown flags would also run its whole suite. — Run `--estimate` only on a single `plugin/tests/run.py` command (reject `&&`, `;`, `|`, `(`), or compute the estimate in-process. — CONFIRMED

## lens: edge
- MEDIUM — plugin/lib/sampo/cli.py:7453 — `deadline_line` still bases "rerun with a larger one" on `args.timeout`, not the sized `limit`. Default 600 with a sized 3000 s deadline prints "(3000 s) … --timeout 1200". Rerunning that gets the same sized deadline. — Base `bigger` on `max(timeout, limit)`. — CONFIRMED
- LOW — plugin/lib/sampo/train.py:3116 — `check_first` is only checked when the next try starts, and each try can run up to CHECK_WALL_S-300. A try started at 3h59m can run about 4 h more, so "wall budget over all tries" is not a bound. — Cap `sized_limit` by the wall left.
- LOW — plugin/lib/sampo/cli.py:7538 — A missing `classes_not_run` is read as 0, which counts as "everything ran" and fails open into a retry. `deadline_line` falls back to `n_not_run`. — Use the same fallback, or send no `progress`.

## lens: operator
- MEDIUM — plugin/lib/sampo/cli.py:7527 — `sized_limit` applies to every `check --affected`, not only the lane's detached child. An explicit `--timeout 60` is silently raised (the default is 600, so the two cannot be told apart). A foreground builder run can now block up to about 3h55m, past the Bash tool timeout, so the evidence is never recorded. — Size only when `args.hold` or the lane-child env is set. — CONFIRMED
- LOW — plugin/lib/sampo/train.py:2778, :2784 — A dead check at try 3 or later is not `_restartable`, and its text says "twice". — State the real try count.

## lens: maintainer
- MEDIUM — plugin/tests/test_check_progress.py:284 — Nothing tests `_estimate`, the `run.py --estimate` entry in `main()`, or `held["progress"]` (cli.py:7537). Deleting any of them fails no test, and the `&&` bug above shows the gap. — Test `_estimate` with a compound command, and cli to train `progress`.

## Acceptance criteria
- AC1 (retry while classes ran): met by `test_a_try_that_ran_classes_is_started_again`. I did not run the tests.
- AC2 (no new class or wall budget ends cut off): met by the tests. The wall bound is a start gate only (LOW above).
- AC3 (deadline sized from recorded seconds over slots): partly met. `sized_limit` is tested in isolation, but the estimate is wrong for compound commands.
- AC4 (existing accept and land tests): not verifiable here.

## Implicit decisions
- `CHECK_TRIES_MAX` is 8, and `SIZED_MARGIN` is 1.5.
- Later tries are sized from the whole selection, not what is left after the cached classes.
- The estimate runs in a 30 s subprocess per check.
- `slots` is the machine's, not the share left after concurrent lane checks, and 0 slots is treated as 1.

## Not checked
I ran no tests and measured nothing, so the 1200 s criterion and the cost per retry are unmeasured. I did not read `test_accept_check.stub` or run.py's cache semantics beyond the record fields.

**Noticed:** none
