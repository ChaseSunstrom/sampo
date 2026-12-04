**Verdict: changes needed.** All of H1, H2, H3, M and M are really fixed in the code. I found one new MEDIUM (a stale record can remove the user's later pause) and one MEDIUM (the process scan can miss a running land). Neither can lose uncommitted work.

I read the code only. I ran no tests.

## lens: adversary / edge / operator

- MEDIUM — `serve.py:262-280, 346` — The scan requires `/proc/PID/cwd` to equal main exactly. A land is unscoped in the other direction: `lanes.py:172` and `cli.py:55-67` let `sampo lane land` run from a subdirectory of main, or with `-p SLUG` from any directory. Such a land is not found, `stuck` stays empty, and the report says "Safe to restart" while a train may be mid-gate. Fix: match cwd equal to or under main, and after the SIGINT wait also check `train.landing(p)`, which is the per-project land flock. The scan never signals another project's process, because other projects' cwds don't match; the problem is only missed processes. — confidence high
- MEDIUM — `serve.py:416-433, 436-447` — Restore writes or removes PANIC without checking that PANIC is still the file `safe` wrote. Trigger: `sampo safe` (was None), then `sampo pause off` and carry on, then a later user `sampo pause`, then an unrelated reboot with no `safe`. The first SessionStart finds the old record with a different boot id. `safe_off` calls `set_panic(False)` and deletes the user's new pause. If `was` was a pause, it re-imposes a stale one. Fix: store the exact text `safe` wrote (`safe_pause`) and restore only when PANIC still equals it. Also have `pause off` consume the records. — confidence high
- LOW — `serve.py:429` — `if was:` treats an empty PANIC file as no pause, so restore deletes it. `panicked()` counts any existing file as a pause. Fix: `if was is not None`. — confidence medium
- LOW — `serve.py:313, 379` — `SNAP_DEADLINE` is checked only between worktrees. One in-flight snapshot can run up to four git calls at 10 s each, so the verb can exceed 15 s. The result is still honest, because a failed snapshot lands in `skipped` and the report says NOT safe. Fix: give each git call the time remaining. — confidence medium
- LOW — `serve.py:213` — SIGINT goes to the land's pid only. If it lands during `train.py:585` (`git merge --ff-only` in main), a killed git could leave `index.lock` and a half-updated main. The window is milliseconds and the 5 s wait before SIGINT makes it rarer. Uncommitted work is not lost, since git refuses to overwrite it. The report would show the lock. — confidence low
- LOW — `serve.py:364, 399` — A merge in main is reported "NOT safe" although `MERGE_HEAD` survives a reboot. A user mid-merge never gets "safe". This is conservative, not wrong.

## Verification of the first review's findings

- **H1:** `serve.py` has no `merge --abort`, reset, stash or checkout. A `MERGE_HEAD` in main is only read (`serve.py:363-364`) and reported.
- **H2:** `was` comes from the first existing record, else the raw PANIC text (`serve.py:344`). `write_atomic` (`core.py:1526`) restores it byte for byte. The restore happens only when `_records()` is empty, so a pause is lifted only after every project's record is consumed. Two holes remain: the stale-record case above, and a corrupt record (`serve.py:257`) that makes `others` empty, so Sampo's own hard text becomes `was`.
- **H3:** `skipped` and `errors` now make the report say NOT safe. No silent skips.
- **M, per-project record:** `state/safe/<slug>.json` (`serve.py:246`).
- **M, main's own work:** main is the first worktree in the list and is snapshotted.
- **L:** the ref name carries a path hash, snapshots chain onto the old ref, the argv match is on `sampo lane land|train`, and the boot-id fallback uses btime.

**Data loss:** `_snapshot` uses a temp `GIT_INDEX_FILE` and only `read-tree`, `add -A`, `write-tree`, `commit-tree` and `update-ref` on a new ref. It never touches the worktree's index or files. I found no path that loses uncommitted work. Ignored files are not saved.

## Acceptance criteria

- Criterion 1 (`sampo safe` stops, snapshots, checkpoints, reports): met, except for the missed-land case above. The 15 s bound is not guaranteed.
- Criterion 2 (reboot lifts the pause and names what to restart): met in the normal path. The stale-record case breaks the "exactly" requirement.
- Criterion 3 (rules and docs name the verb): met, per the diff to `plugin/rules/foreman.md` and `MASTER.md`.

## Implicit decisions

- Ignored files are not snapshotted.
- Snapshot refs are never pruned.
- Records from a same-boot `safe` are never auto-consumed.
- A record with an empty boot id is never consumed by the SessionStart note.

## Not checked

I did not run the tests, and I did not check `session.stop` or the `--now` sweep.

**Noticed:**
- `refs/sampo/safe/*` has no cleanup when a lane is removed, so the refs keep their objects forever.
- Nothing reads `refs/sampo/safe` in `lane recover`, yet the note at `serve.py:456` says `sampo next` lists the lanes to recover.
- No test covers a land started from a subdirectory or another project's land.
