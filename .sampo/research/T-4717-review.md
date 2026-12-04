**Verdict: changes needed.** One finding blocks the merge (F1). The rest are non-blocking and ranked below.

## lens: adversary / edge

- HIGH — `plugin/lib/sampo/lanes.py:4129-4141` (`drop_lane_target`) — It deletes any real `target/` directory in a lane that has a root `Cargo.toml`. It never checks that the folder is cargo output, so a tracked `target/` holding sources is deleted too. Every guard passes for that layout, and the `rmtree` runs from `merge()` at 2874. The merged lane is then left with tracked files deleted, and a later `git add -A` in it would commit the deletion. — Require evidence that it is cargo's: `target/CACHEDIR.TAG` containing cargo's signature, or `git ls-files -- target` empty plus `git check-ignore -q target`. Apply the same test in `_lane_targets` so the INFO line doesn't call such a folder "build output". — high. **Blocks the merge.**
- MEDIUM — `lanes.py:4077-4106`, `4059`, `3959-3982` — The "held" rule protects an `incremental` or `deps` entry only if a process has a file open inside it.
  - rustc reads dependency rlibs by mmap and closes them, and cargo's own lock fd (`<profile>/.cargo-lock`) is not inside `deps/`.
  - So an old, unchanged rlib that a running build still needs can be removed (stages A and C).
  - On noatime mounts nothing reads ever refreshes `used`, so the hottest dependencies look oldest and go first. Relatime refreshes at most daily.
  - `held` is also read once before a prune that may run for minutes, so a build that starts mid-prune is unprotected.
  - Fix: skip any profile folder whose `.cargo-lock` is held, or probe it with a non-blocking `flock`, for all three stages. Re-read `held` before each stage. Add a test against real cargo for "a file deleted from `deps/` while its `.fingerprint` stays". I couldn't verify from the code that cargo's freshness check notices a missing output. — medium. Non-blocking, but the lock check is cheap and worth adding before merge.
- MEDIUM — `core.py:1695-1711` — `info/exclude` is shared by the main checkout and every lane. `/.cargo/config.toml` is added there for good, so a user's own untracked, non-ignored `.cargo/config.toml` in the main checkout stops showing in `git status`. — For `<repo>.lanes/` lanes, write one config in the `.lanes` parent folder instead (no git involved). Otherwise name this effect in the docs. — high. Non-blocking.
- LOW — `core.py:1733-1741` — Cargo reads parent configs, so a `target-dir` set above `main` (for example `<main>/../.cargo/config.toml`) is shadowed by the lane config. `cargo_target` only reads `main`, `root` and cargo home. Also, `json.dumps` of a path containing a character outside the basic plane writes a TOML string that doesn't parse. — walk the ancestors; write the path as a literal. — medium.
- LOW — `lanes.py:4139-4141` — The synchronous `dir_bytes` plus `rmtree` of a target of 15 GB or more has no deadline, and it runs inside `merge()` before `pm_record`. — drop the sizing, or run the removal after `pm_record`. — medium.
- LOW — `lanes.py:4162-4166` — If the dry run's sizing runs out, `before` is 0 and tidy shows no finding and no reason. Hard-link accounting is also order-dependent, so a removed `deps/` file can be reported as freed when a hard link elsewhere keeps the blocks. — emit a "could not size" INFO item. — medium.

## lens: operator / cost

- MEDIUM — `core.py:1736-1737`, `hooks.py:2758-2762` — For a Rust lane that gets no config (a tracked `.cargo/config*`, or a user `target-dir`), every Bash call pays full cost, and nothing is cached across hook processes.
  - `lane_cargo_config` runs `main_worktree` (a git spawn), then `cargo_target` runs `main_worktree` again, `find_project` (git) and parses up to four TOML files.
  - The `lexists` check that would short-circuit this comes after `cargo_target`.
  - That is roughly 3–5 git spawns, about 15–40 ms by my estimate (not measured), per Bash call.
  - The common paths are cheap: a lane that is already configured costs one file read, and a lane that isn't Rust costs three stats.
  - Fix: move the `lexists` test first, and write a small negative sentinel in the lane's git dir. — medium. Non-blocking.
- LOW — `core.py:1736`, `lanes.py:2954-2959` — The serialisation trade ("a build may wait on another lane's build") appears only in the T-4575 builder brief, not in the T-4717 changelog or docs. Switches are the existing `CARGO_TARGET_DIR` or config. Nothing Sampo-specific turns it off, so the cap env var is the only Sampo knob. Builder commands that run `./target/...` in a lane now break silently. — add an off switch such as `SAMPO_CARGO_SHARED=0`, and state both effects. — high. Non-blocking.

## Acceptance criteria

The brief gave no itemised criteria; I used the stated purpose.
- Lanes build into the shared target: met, with caveats (the ancestor-config shadow, and the `src-tauri`-style layout with no root `Cargo.toml`, gets nothing).
- Cap is min(10% of disk, 40 GB): met (`core.py:1666-1683`).
- Prune stays inside Sampo's cache: met. It uses `lstat`, never follows links, and checks `realpath` and the `base` directory before each removal.
- Landed-lane cleanup stays inside the lane: not met for a tracked `target/` (F1). Links are refused.
- Doctor and tidy name sizes: met.
- `lane_build_output` 3-tuple callers: met. The only caller is `doctor.py:2072`, which handles `len > 2`.
- In-use entries are never pruned: partly met (F2).

## Implicit decisions

- 1 hour is "fresh".
- Missing `/proc` means nothing is removed.
- Stage order: incremental, then `deps` files, then profile folders.
- The config marker is the first line of the file.
- The `info/exclude` entry is permanent.
- `fm night` is no longer a safe place to run the prune, since `cargo_cache_findings` runs a dry prune (a full walk, up to 60 s) on every non-apply tidy.

## Not checked

I did not run any tests and did not run cargo, so nothing here is confirmed by running it. Only the Linux `/proc` path was read.

**Noticed:** `docs/map` and the CHANGELOG have no T-4717 line.
