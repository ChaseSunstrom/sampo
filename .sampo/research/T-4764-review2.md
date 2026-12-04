## Re-check of T-4764 at fed34cd1b

**Verdict: changes needed.** Finding 3 must be fixed before landing. I ran no code; this is from reading the paths you listed.

### 1. Earlier findings
- **Gate and train worktrees:** fixed in `core.py:1705-1723` and `core.py:1822`. One stable `gate` folder, no marker, and its name can't match `LANE_FOLDER`. Fixing the cold-build problem opened finding 3.
- **Prune at lane new, focus, rm and land:** fixed (`lanes.py:836`, `3873`, `4757`, `cli.py:4565`).
- **`.gitignore` cause:** named in the focus line and the `lane_target` tidy item (`core.py:1837`, `lanes.py:4830`). Doctor does not name it, which I accept as a nit.
- **Open-task lanes pruned last:** fixed (`lanes.py:4545-4547`).
- **Lock re-check before the shared folder is removed:** fixed (`lanes.py:4631`).
- **lsof fallback:** present, but it has a hole (below).
- **Unmarked folders:** only accepted. They are pruned like any other when nothing holds them (test_cargo_disk.py:629), so the lane-cwd check is skipped for them (`lanes.py:4559-4562`). That is LOW, a design choice.

### 2. Removal paths
Every removal goes through `_lane_folder_blocker` (`lanes.py:4455`): no link, direct child of the lanes root, `LANE_FOLDER` name, no holder, no `.cargo-lock`. `gate` and `.pruned` can't match. `auto_prune` and `orphan_lane_folders` can only delete inside the cargo cache. One exception:
- HIGH — `lanes.py:4067-4069` — On a host without `/proc`, `_lsof_paths([], 30)` accepts exit code 1 with empty output as "nothing held". For `_held_paths` that reads as an empty held list, so every folder looks free. This breaks "removes nothing when it cannot see open files". — Accept rc 1 only with non-empty output for the unfiltered call, otherwise return None. — medium. It affects macOS only, so this is not a Linux blocker, but fix it.

### 3. Shared gate folder
- HIGH — `core.py:1677-1686`, `lanes.py:3636`, `train.py:686` — The docstring says "the gate and the train serialise their runs", but only train against train is serialised (`train_lock`). The post-merge verify (`pm_run`, `pm_verify`, `_pm_green_at`) runs as a detached process outside that lock. T-4718 already says the verify and ship runs overlap. A verify and a train gate therefore overlap in the same folder with different code. The wrong-code paths:
  - **Fingerprint reuse:** the later checkout's file mtimes are older than the earlier run's fresh build output, so cargo sees the crate as up to date and reuses the other run's artifact. Cargo issue 12516 gives the same hash for the same crate in two worktrees.
  - **Binary replacement:** run B relinks a same-hash test binary in `deps/` while run A, partway through a 30-60 min suite, has not yet run it. A then runs B's code. Cargo's build lock covers only compilation, as I recall.
  - Likelihood is moderate to high with a busy queue, since each train spawns a deferred verify. Sequential runs are safe because fresh checkouts always have newer mtimes.
  - Fix before landing: take a non-blocking flock in `run_command` (`core.py:2000`) around any command using the gate folder. If it is busy, build in a private `gate-<pid>` folder that is removed afterwards. Or give train, verify and ship separate folders.
- MEDIUM — `core.py:1684-1685` — The docstring says nothing removes the gate folder "but its own `sampo tidy` line". I found no such line; `lanes.py:4308` only sizes it. It is outside the cap and nothing removes it, so stale hashes accumulate. — Add a tidy age or size rule, or fix the docstring. — high

### 4. `auto_prune` cost
- With the stamp fresh, a call costs one `stat`.
- Otherwise it sizes every lane folder by a full walk, with the deadline checked once per directory (`lanes.py:4381`). A `deps` directory of tens of thousands of files can overrun 8 s by a second or more.
- MEDIUM — `lanes.py:4567,4475` — `rmtree` of a 10 GB folder and `_held_paths` are outside the budget. When over cap, a focus or a `force=True` rm/land can block well past 8 s. `lanes.py:3123` runs this inside `merge`, which a train calls under its lock. — Apply the budget to the removal phase, or prune detached. — medium
- On macOS each `_held_paths` call can wait up to 30 s, and it is re-run per candidate (`lanes.py:4555`). — Take one snapshot per prune. — medium
- With the stamp, expect at most one sizing pass per 10 min per project in steady state. A simultaneous focus can double it, because the stamp write is not atomic.

**Noticed:** `cargo_throwaway` (`core.py:1705`) also matches any user-made detached worktree outside the lane homes, which then shares the gate folder.
