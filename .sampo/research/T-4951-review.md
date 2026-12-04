## Verdict
Approve with nits. I found no path by which `tidy --apply` removes a main-checkout, other-project or linked `target/`. The remaining findings are about a live session in a finished lane, a shared lane, and message accuracy. I had no shell, so I read the code and could not run the suites. Every finding below is from reading the code, not from a run.

## ## lens: adversary (deletion half)
- MEDIUM — `lanes.py:4498-4511`, `5325-5337` — A finished lane is never checked for a process standing in it. The sister deletion `finished_findings` (`lanes.py:5391,5402`) skips a lane when `_in_use(path, _busy_dirs())` is true. `drop_lane_target` (`lanes.py:5022`) only looks at paths inside `target/`. Failing input: lane L has `builder_returned` set and `accepted_at` after its last commit, and a `claude` session or shell has cwd = L. Between builds it holds nothing in `target/` and no `.cargo-lock`, so `tidy --apply` deletes L/target. The cost is a rebuild of up to 15 GB, not lost sources. — Fix: in `cargo_cache_findings`, read `_busy_dirs()` once and treat `_in_use(path, busy)` as a held row (DECIDE, "a process is working in it"). — confidence: high that the path exists, medium on how often it bites.
- MEDIUM — `lanes.py:4510` — `done` is built from any finished brief naming the lane. `finished()` refuses a lane if any brief naming it is open (`lanes.py:4417`). `cli.py:4922` rebinds `meta["lane"]` to whatever lane a task is focused in, so two briefs can name one lane. Failing input: T-1 (accepted, waiting on merge) and T-2 (active, focused in the same lane L). L is in `ids` through T-1, so L/target is an APPLY item even though T-2 is open. T-2's `lanes` filter in `finished_lanes` passes if its `builder_proc` is dead or absent. I did not run this. — Fix: drop a lane from `done` when any non-closed brief naming it is not itself in `ids`. — confidence: medium (PLAUSIBLE).
- LOW — `lanes.py:5335` with `lanes.py:5020-5021` — When the view of open files is unreadable, `_read_held` returns None. `held` stays None, so every later row re-runs the scan. `drop_lane_target` then re-runs it a second time because `held is None`. With 13 lanes on a host where lsof times out, that is up to 26 scans of 30-60 s each. — Fix: use a "read" sentinel so a failed read is not retried per lane. — confidence: medium.
- LOW — `lanes.py:5336-5341` — `drop_lane_target` also returns False when `_rmtree_until` hits its deadline, which leaves a half-removed `target/`. The warn text then says "kept: a process holds it, a cargo build runs…", which is wrong. — Fix: add "or removal ran out of time (partly removed)" to the message. — confidence: high.

Cleared by reading the code:
- **Main checkout:** `_lane_targets` iterates `_worktrees(main)[1:]` and requires a lane-home prefix. `drop_lane_target` re-checks the prefix and that `.git` is a file.
- **Links:** `_cargo_output` refuses a `target` link or a `CACHEDIR.TAG` link, and `real(target) != target` refuses a path through a link. `_rmtree_until` unlinks inner links without following them.
- **Another project:** only this repo's worktrees are candidates, and `cargo_lane_dir(p.slug, x)` is keyed to this project.
- **A lane still building:** the `lanes` filter in `finished_lanes` plus the `.cargo-lock` and `held` checks cover it. The test only covers "not accepted", not a live `builder_proc`.

## ## lens: operator
- LOW — `lanes.py:4533` (via `doctor.py:2153`) — Doctor counts a finished lane's `target/` as freeable even when apply would refuse it (held or building). `spent_lane_targets` also calls `finished_lanes`, whose git calls are not bound by `budget`. A cold cache costs about 2.5 s per 83 lanes (`core.py:7208-7211`). — Fix: say "up to" in the figure, or pass the deadline through. — confidence: low (PLAUSIBLE).

## Hook note (`hooks.py:3773-3820`)
No defect found. It never refuses and skips the main checkout, a non-Rust project, the lane's own folder, an outside path and a `cd` elsewhere. A quoted mention is also skipped.

## Acceptance criteria
- **Hook note criterion:** met by code reading. The `CargoNote` tests were not run.
- **`tidy --apply` criterion:** met by code reading, with the two gaps above. The dry-run APPLY item, the held DECIDE item, the lane-still-building keep and the doctor count are all implemented. `LaneOwnTarget` was not run.
- **Suites stay green:** not verifiable without running them.

## Implicit decisions
- "Finished" means `core.finished_lanes` with a 30-minute quiet period.
- The cargo folder only has to exist, not hold any build output.
- `held` is read once per tidy run, not once per removal.
- The new `lane_target` rows use the `action` and `warn` severities.

## Not checked
The test suites (no shell), the non-Linux `lsof` path, and the Stop-hook cost.

**Noticed:** `core.py:7220` — `finished_lanes` reads the raw `builder_returned`, while `lanes._builder_returned` (`lanes.py:4448`) handles a relaunch's stale mark. A relaunched lane can read as finished until the new builder's start hook clears it.
