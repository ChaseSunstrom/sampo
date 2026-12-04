**Verdict:** changes needed. One cheap fix (finding 1) should land before merge. The rest do not block.

## lens: adversary

- MEDIUM — `lanes.py:3698`, `4088` — Removing a lane ends every same-user process whose working folder is in it, with no word in the output. After a 3 s grace it uses SIGKILL, and interactive shells and `claude` sessions ignore or handle SIGTERM. The run path is `remove()`, reached from `lane rm` (762), `lane merge` (train.py:1968, 2094, 2147), the design-race cleanups (1831, 1902) and `stale()` (3739). `remove()` has no `_busy_dirs` check. `lane new` tells the user to "cd into it and start claude" (746), so that session, or an editor with unsaved buffers, is killed after the merge. The only output is "lane … removed" and the task log (3716, 764). Fix: have `end_lane_procs` return the pids and command names, and put "ended N processes: …" in the `cli.out` line and the "lane removed" log. Blocks the merge, because the brief asks that the kill be stated.
- MEDIUM — `lanes.py:3739` — `tidy --apply` on a stale lane reaches the new kill without the "a process is working in it" skip that `finished_findings` has (4114). A live session in a lane whose task is closed or dropped is killed. Fix: run the `_busy_dirs`/`_in_use` check in `stale()` before `remove`. Does not block.
- LOW — `lanes.py:293-299`, `run.py:2276` — "Deleted test folder" means only a name starting `fmtest-` directly under a temp root (TMPDIR included) that no longer exists. Any same-user process counts, whatever its name. A terminal that `cd`'d into `/tmp/fmtest-1-x` before a sweep or `rmdir` is listed, and `tidy --apply` SIGKILLs the shell. Fix: skip or separately list processes with a controlling tty. Does not block.
- LOW — `lanes.py:296-299` — `isdir(top)` is evaluated in the host mount namespace. A live process in a private-tmpfs sandbox (`sandbox.py:303`, `--tmpfs /tmp`) with cwd `/tmp/fmtest-*` reads as deleted. I did not find a path that triggers it today. Fix: skip pids whose `/proc/<pid>/ns/mnt` differs from our own. Does not block.

**Checked and safe:**
- Matching is by working folder (plus open files in `run.py` only), never by name.
- Other users' processes are excluded by `st_uid`.
- `_family` excludes the caller and its ancestors.
- `end_run` matches only its own pid's prefix, which ends in `-`.
- `clear_folder` ends processes before `rmtree`.
- `find()` is re-read each round, so pid reuse is limited to the microseconds between the read and the kill.
- Nothing runs in a hook path: the only callers are `tidy`, `doctor`, `lane` removal and `run.py`.

## lens: edge / cost

- MEDIUM — `run.py:2036-2050`, `2085`, `2234` — Without `/proc` (the macOS CI, judging by the `/private/var/folders` paths in the task logs), `clear_folder` runs after every class. Each call runs `lsof` over all the user's processes plus one `ps` per ancestor in `_family`. I did not measure this. I would expect a few hundred ms to over 1 s per class, multiplied by the number of classes. Fix: on hosts without `/proc`, read the table once per run (at `end_run` or `sweep`), or cache `_family`. Measure it on macOS first. Does not block.
- LOW — `helpers.py:341` — The switch is set for every test. No test covers `tidy` → `leftover_findings` or `run_all` → `check_leftover_procs` with the default reader. Only the parts are tested, with injected readers. The `LaneRemoval` tests still exercise the kill, because it does not read the switch. Does not block.

## Acceptance criteria
The brief lists none.
- Test runner ends leftovers in a folder it removes: met by code (`run.py:2172`, `2234`); not run.
- `doctor` counts them: met (`doctor.py:3147`, `3316`).
- `tidy --apply` ends them: met (`tidy.py:801`).
- Lane removal ends processes in the worktree: met, but silent (finding 1).

## Implicit decisions
- The same-user filter, SIGTERM then a SIGKILL escalation, a 3 s grace and four more rounds.
- `/proc` code duplicated in `run.py` and `lanes.py`.
- `FOREMAN_NO_LEFTOVER_SCAN` is honoured only inside `deleted_test_procs`.
- Temp roots are TMPDIR, `/tmp`, `/var/tmp` and the macOS `/private/…` forms.
- Open-file matching (`fds=True`) is used only in `run.py`.

## Not checked
Nothing was run. The macOS `lsof` cost and behaviour, the mount-namespace case, and the `sweep` dead-run check across pid namespaces were not tested.

**Noticed:** `run.py` and `lanes.py` carry two copies of `proc_table`, `_family`, `under`, `holders` and `end_procs`, with no test that they agree.
