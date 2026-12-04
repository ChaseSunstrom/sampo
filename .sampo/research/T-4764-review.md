## Verdict
Changes needed. Removal safety is sound. The gaps are disk growth from gate worktrees and a host without `/proc`.

## Findings

## lens: adversary
No finding. Every removal I read stays inside `cache/cargo-lanes/SLUG` or the exact retired `cache/cargo-target/SLUG`. A live build's folder is protected by the process cwd, exe and fd scan, plus the flock probe. A pre-change session still exporting the old shared folder is refused by the guard.

## lens: edge
- MEDIUM — lib/sampo/lanes.py:4318-4341 — `_held_paths` returns None without `/proc` (macOS), so `_lane_folder_blocker` always blocks. Lane removal (3872, 4770), `orphan_lane_folders` (silent `continue`), `prune_cargo_cache` and `retire_cargo_shared` then never free anything. Per-lane folders hold more disk than the old shared one. — Reuse the `lsof -Fn -d cwd` fallback already in `_busy_dirs` (4042-4057), and say so when a removal can't free the folder. — high
- LOW — lib/sampo/lanes.py:4529-4530 — A lane with a missing `.sampo-lane` marker can't be checked for a cwd hold, so prune could remove an idle live lane's folder. `cargo_mark_lane` swallows write errors. — Skip unmarked folders in prune, or fall back to the age check only. — medium
- LOW — lib/sampo/lanes.py (between the `_held_paths`/`_build_running` check and `rmtree`) — A build can start in that gap. This is narrow for lanes because of the cwd hold, wider for the retired shared folder. — Accept it, or re-check the flock right before `rmtree`. — low

## lens: operator
- MEDIUM — lib/sampo/core.py:1925-1928, lib/sampo/train.py:762,862 — `run_command` gives any linked worktree a lane folder. Each train or gate run uses a `mkdtemp` path (`lanes.py:3465/3694/3718` and `train.py:158/474` are the same pattern), so each run creates a new folder and does a cold 8-15 GB build. Nothing in `train.py` removes it. The orphan sweep and the cap prune run only in `sampo tidy --apply` (`tidy.py:354`), which is dry-run by default, and I found no schedule for it. This can refill the disk, which is the original problem. `test_cargo_disk.py:985` shows the author knows gate worktrees leave orphans. — Key throwaway gate worktrees to one stable folder per project, or drop the folder at train teardown. — high
- MEDIUM — lib/sampo/core.py:1889-1890 — `lane_cargo_config` returns "" when git doesn't ignore `.cargo/config.toml`, so a bare `cargo build` goes to `./target` with no explanation. The `lane_target` finding (lanes.py:4738-4743) lists three causes but not this one, and gives no `.gitignore` fix. Doctor (doctor.py:2072) shows sizes only. — Name this cause and the `.gitignore` line in doctor and focus. — high
- LOW — lib/sampo/lanes.py:4484-4542, 4721-4724 — Prune skips only folders with a live process or use within 1 h. A lane awaiting review with its builder exited is pruned oldest-first once over the cap, forcing a 10 GB rebuild. The cap is per project, up to min(10% of disk, 40 GB), and enforced only at manual tidy. — Skip lanes whose task is still open, and state the per-project cap. — medium

## Acceptance criteria
- Each lane builds into its own folder: met (`core.py:1663-1721`, `TheFolderEachLaneGets`).
- Folder removed with its lane: met on Linux; not met without `/proc`.
- Cap and oldest-first prune: met, but only at manual tidy.
- Guard lets a lane write only its own folder: met (`fmguard._cargo_assigned`, `core.cargo_assigned_dir`).
- Old shared folder retired: met.
- User's own target-dir kept: met (`cargo_choice`, `cargo_owned`).
- Main checkout stays separate: met.
- Disk stays bounded for gate runs: not met (finding 1).
- I did not run the real-cargo test (`RealCargo`), which skips when cargo is absent.

## Implicit decisions
- The folder name is sha1 of the realpath, cut to 10 hex characters.
- The cap is 10% of the disk, at most 40 GB, per project (`SAMPO_CARGO_CAP_BYTES`).
- The freshness window is 1 h (`CARGO_FRESH_S`).
- The orphan sweep runs only at tidy.
- The lane marker file is `.sampo-lane`.
- sccache is used as the rustc wrapper when found.
- `SAMPO_CARGO_SHARED=0` stays as the off switch.
- The lane cargo config is written only when git already ignores it.
- Prune removes whole folders only.

## Not checked
- The 2730-line diff itself.
- `cli.py` `cmd_focus`.
- `tidy.py` beyond the prune call.
- Docs and map files.
- `test_lane_cargo_target.py` and `test_risk_collisions.py` beyond the greps.
- Whether tidy or drive runs on a schedule.
- Windows.
- I ran no code.

**Noticed:** `_held_paths` (lanes.py:4318) ignores the `PROC` constant at line 113 and duplicates the `/proc` logic that `_busy_dirs` already handles for macOS. A single shared helper would fix both.
