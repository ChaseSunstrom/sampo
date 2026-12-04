**Verdict: approve with nits.** Two should-fix items are not blockers. I could not run tests: this reviewer has no Bash. The expected counts in both new test files trace correctly by reading only.

## lens: code-review

- SHOULD-FIX — plugin/lib/sampo/train.py:399-447 (`_probe`, `sampo-probe-`) and :99-135 (`_base_red`, `sampo-base-`) — these scratch trees have no `wt_gone` check. If one vanishes, `core.run_command` returns 127 (core.py:1693). `_probe` then returns "affected tests fail with the lane merged onto the base: exit 127" (train.py:431-432) and drops a lane that did nothing wrong. `_base_red` counts 127 as red, so :946-949 refuses "the base is red". The ship/verify trees (lanes.py:3189, 3383, 3405) and `sampo-batch-` (train.py:2721) are also unguarded. Fix: treat 127 with a missing `.git` as "scratch tree lost", rebuild once as `ensure_wt` does, and say so. Confidence: high.
- SHOULD-FIX — plugin/tests/test_tmp_shared_runs.py (docstring) and the AC1 story — the sweep regex only matches `fmtest-<pid>-` and `fmfork-<pid>-`. It cannot touch `/tmp/sampo-train-*`, so it cannot have removed the train's tree. The docstring presents the pid-namespace misreading as the incident's cause, but that is a conjecture, and the real remover is still unnamed. Fix: reword it as a hardening against a possible cause, and capture the unidentified remover. The `watch_train_wt.sh` watcher is armed. Confidence: high.
- NIT — train.py:723-732, :740, :974, :1070 — `reach()` swallows any exception and caches `[]` permanently. `form()` and `_neighbours` read from `wt` without `ensure_wt`. A loss in that millisecond window gives a silent under-coverage, and `run1` returns row None, which `probe`/`bisect` read as green. Fix: call `ensure_wt()` first in `reach` and `form`, and don't cache on exception.
- NIT — train.py:766 — `git worktree prune` is unnecessary, since a fresh path is used. It also prunes other missing registrations in the repo. Drop it.
- NIT — plugin/tests/run.py:2044-2047, plugin/tests/helpers.py:33-37 — between `mkdtemp` and the `flock`, `held()` is False, so a sweep from another pid namespace could remove the folder. `_run_one` also calls `hold` outside its `try`, so an exception leaks the lock and folder.
- NIT — test_the_sweep_removes_only_inside_the_temp_root would also pass on the old code, so it is not a regression test.
- NIT — a CPU baseline in `test-cpu.json` may record the aborted first run.

## Acceptance criteria

1. Remover named and fixed, or every remover listed: **not verifiable**. The sweep is shown not to be the remover, so only the "list every remover read" branch can apply, and that report is not in the diff. The two-runs-sharing-temp-root test does exist (6 tests).
2. A lost scratch worktree before a probe says so, rebuilds once and goes on, and a second loss stops the train with that message: **met for the train's own tree** (`ensure_wt`, `lost`, the PolicyError containing the WT_GONE text and "again"). The `run1`, `build` and `probe` paths are covered. See the first finding for the other trees.

## Implicit decisions

- A tree counts as lost when `wt/.git` is missing.
- The replacement tree is another `/tmp/sampo-train-*` folder.
- Only one rebuild is allowed per whole train.
- `.runlock` and `flock` are used as the liveness marker.
- The helpers' per-process folder is `fmtest-<pid>-`, which matches the sweep regex.

## Not checked

- Test execution.
- The CHANGELOG/doc and operator-lens items.
- test_cli_speed.py.
- The scope mismatch: the builder's brief names no step for any of the six files.

**Noticed:** `_probe`, `_base_red` and the ship/verify scratch trees need the same loss detection.
**Noticed:** `reach()` caches an empty result on any exception (train.py:723-732).
**Noticed:** the real remover of `/tmp/sampo-train-*` is still unidentified. Read the `watch_train_wt.sh` output.
