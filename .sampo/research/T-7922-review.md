**Verdict:** approve with nits. No HIGH or CRITICAL finding is verified. Acceptance criteria 1-4 could not be run (no Bash here), so they are not verifiable from the code.

## lens: intent
- No finding. The four criteria are checked by pytest selectors, so they show the internal state, not the observable close result. Not verifiable without running them.

## lens: adversary
- LOW (PLAUSIBLE) — plugin/lib/sampo/cli.py:7886-7891 — `_baseline_forgiven` claims a diff that can't be listed "forgives nothing (fail closed)", but only a raised exception reaches that path. `_OwnView.files` (cli.py:9161-9166) calls `smap.changed` (map.py:1079-1083), which falls back to `_git(...)` with the default `fail=""`. A git failure or 2 s timeout gives `changed = []`, so `own_test_modules([])` is an empty set and a red in a test the baseline changed is forgiven. Repro path: make the `git diff` fail, with the test already red on base, then call `_baseline_forgiven(p, b, output)`. Fix: treat an empty or None listing as unknown and return `[]`, or pass `fail=None` and check for None. Confidence: medium. siblings: none found (grepped `own_test_modules(`).
- Destructive sinks cleared:
  - cli/lanepilot.py:2207 `os.remove`: guarded by `islink`, a realpath equal to the aside folder, and `held == [tip]`. A `..` or empty `b.id` either fails the check or removes nothing (a directory).
  - release.py:711 `rmtree(tmp)`: `tmp` is a fresh `mkdtemp`, never input-derived.
  - release.py:1999 `reset --hard head`: `head` is a commit made one line earlier. The origin of `wt` was not read, so this is cleared only if `wt` is Sampo's own ship worktree.
  - release.py:2326 `os.remove(state_path)`: `p.dir` is a project path. An empty `p.dir` would remove `release.json` in the cwd; not checked.
  - serve.py:1566, 1570, 2329 `kill_group`: `killsafe` refuses stub, Mock, None, 0, 1 and -1, and kills only pids this process started or children of it.
  - serve.py:455 `os.remove(path)`: the unit file just written, under the same name.
  - serve.py:498 `os.remove(path)`: not cleared. `path` comes from `_fragment` (systemd) and is not checked by `_run_unit_ours` in `_remove_run_units`. Pre-existing, outside the diff.
  - serve.py:1802 `os.unlink(path)`: not read.
- LEAD (not verified, no reproducer) — plugin/lib/sampo/serve.py:1843-1846 and 2328-2329 — `_Adopted.kill` and `_stop` killpg a recorded pid with no start-tick check. The new reuse check in `wait()` (serve.py:1826) does not cover this path. A reaped session whose pid is reused by a child this process started would get its group killed. siblings: serve.py:1943, 2113, 2275, 2835.

## lens: edge
- LOW (PLAUSIBLE) — plugin/lib/sampo/cli.py:3909-3910 — for a guessed-branch lane (no `lane_branch` recorded), a `_git(lane, "rev-parse", ...)` that times out (default 2 s, `fail=""`) returns "", so `task_root` returns `p.root`. The task's evidence then runs in the main checkout. Fix: pass `timeout=10, fail=None` and return `p.root` only on an explicit mismatch. siblings: not grepped.

## Implicit decisions
- A guessed `foreman/<id>` branch is trusted only while the lane folder has it checked out.
- A baseline's own changed test module is refused by `own_test_modules`, and an unlistable diff is treated as the caller's own tests.
- `_Adopted` treats an unreadable start tick as "still alive".
- The `ExcuseSitesKnownRed.ALLOW` reasons are hand-written claims; the test checks only that they exist.

## Not checked
- The four acceptance commands (not run).
- `EveryPathToTrunkIsReviewed` and `_pm_revert` (lanes.py:10228, the registry claim).
- The `test_ship` fixture change (`env -u #x rm -rf`) against the release.py guard.
- `serve.py:1802`.
- The CHANGELOG.md deletions, which look like a stale base.
- Screenshots and the threat-model questions beyond the subprocess and kill surfaces.

Noticed: serve.py:498 `_remove_run_units` removes a systemd `FragmentPath` without the `_run_unit_ours` check that `run_service_off` makes; pre-existing, outside this diff.
