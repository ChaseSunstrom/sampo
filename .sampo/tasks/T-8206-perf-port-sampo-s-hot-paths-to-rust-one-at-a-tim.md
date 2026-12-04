---
id: T-8206
type: PERFORMANCE
tier: L
status: blocked
priority: normal
scope: [plugin/native/crates/sampo-fast/src/main.rs, plugin/lib/sampo/hooks.py, plugin/lib/sampo/ambient.py, plugin/lib/sampo/cpu.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lib.py]
depends_on: []
source: discovered
created: 2026-11-29T20:11:58Z
updated: 2026-12-03T12:51:05Z
asked: derived
rival_at: 2026-11-29T20:41:15Z
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_perf_bench, python3 plugin/tests/run.py test_guard_latency, python3 plugin/tests/run.py test_guard_cpu]
batched_in: T-8461
---
# PERF: port Sampo's hot paths to Rust one at a time, each measured before and after, the Python path kept as the fallback: the PreToolUse guard for Bash and Edit (T-3915), SessionStart (T-8199), sampo next (8.5-10 s), the ledger and event readers
## Raw request
> PERF: port Sampo's hot paths to Rust one at a time, each measured before and after, the Python path kept as the fallback: the PreToolUse guard for Bash and Edit (T-3915), SessionStart (T-8199), sampo next (8.5-10 s), the ledger and event readers
## Interpretation
Reading 1 (chosen): measure and rank the hot paths by CPU seconds, resident memory (PSS) and wall time (steer 2026-11-29), then port one path at a time, each with a parity test against the Python path, a NUMBERS line and a footprint check, Python kept as the fallback. The guard is partly ported already: plugin/native/crates/sampo-fast/src/main.rs:78 MIRRORS lists 32 mirrored Python functions (T-3571), so its port is the gap between what it mirrors and what the guard decides, not a port from zero. Reading 2 (ruled out): port the whole listed set in one change. It is ruled out because the steer asks for one port at a time, each measured before and after, and a single change would not show which path moved which metric; the native ledger plugin/native/DECISIONS.json (T-5030) records one row per path, so each port needs its own row.
## Assumptions (confidence)
## Acceptance criteria
- [ ] research/rust-port.md ranks the ports by measured CPU seconds, resident memory (PSS) and wall time per day: hooks (24 h hook_ms: 94.7 min, PreToolUse 27,486 calls at 71 ms median), the long-lived processes (land, runner, pilots: 26 processes, 2.6 GB on 2026-11-29), the CLI verbs, and the test suite per class (61 test processes, 6.3 GB, half the busy CPU), each with its expected saving — verify with `test -s research/rust-port.md`
- [ ] each port ships a parity test that runs the Rust and the Python path on the same recorded inputs, and a NUMBERS line (median and p95 before and after) — verify with `python3 plugin/tests/run.py test_native -k Parity`
- [ ] each ported long-lived process (land, runner, pilot) records its resident memory and CPU seconds per hour before and after; a port that does not cut both by half is reverted to the Python path — verify with `python3 plugin/tests/run.py test_native -k Footprint`
## Non-goals
## Approach (options → choice → why)
Option 1: use what exists: extend the sampo-fast binary (main.rs defer() at main.rs:131 already execs hooks/hook for every unported call) with one mirrored path per subcommand, and reuse the test_fast_equiv.py harness (Base, fast_bin) and the DECISIONS.json ledger; fails if: a mirrored path reads more state than the fast path mirrors, so it defers to Python on every call; likely outcome: the port measures no gain and is reverted. Option 2: do less: measure and rank only, and port nothing in this task, writing the ranking into research/rust-port.md and the ledger rows; likely outcome: criteria 2 and 3 stay red and the ranking goes stale before a port starts. Option 3: new crate per hot path, each with its own build and its own Python fallback; fails if: each crate repeats the build and packaging cost, which the measurements then count against the ports; likely outcome: packaging cost cancels the gain on the small paths. Choice 1 (65%): the crate builds today and its defer path hands each unported call to Python, so one subcommand per path adds no build step.
## Risks and rollback
The fast path only allows: a Rust allow that Python would deny lets a guarded Bash or Edit call through, which is worse than a crash. The parity test must therefore cover deny-shaped inputs as well as allowed ones, and any doubt defers to hooks/hook. A stale or wrong-arch binary makes Python run silently every time, so each benchmark states which path ran. Measurements on a warm cache or without interpreter startup mislead; the NUMBERS line uses cold runs with the interpreter start included. Undo: remove the mirrored branch so the call defers to hooks/hook again; the footprint rule reverts any long-lived port that does not halve CPU and PSS.
## Execution prompt
## Steps
1. [ ] Measure and rank the hot paths: write research/rust-port.md from the measured CPU seconds, PSS and wall time per day for hooks, the long-lived processes, the CLI verbs and the test classes; add one row per path to plugin/native/DECISIONS.json before any port is built.  <- CURRENT
2. [ ] Red first: create plugin/tests/test_native.py with class Parity (each ported path against the Python path on recorded inputs, deny-shaped inputs included, reusing test_fast_equiv.py's Base and fast_bin) and class Footprint (resident memory and CPU seconds per hour before and after, with the halving rule); run each with its -k and confirm it fails.
3. [ ] Port the top-ranked path with its parity test: the PreToolUse guard for Bash and Edit first, closing the gap between main.rs MIRRORS and what the guard decides; record its NUMBERS line in research/rust-port.md and its DECISIONS.json row; per the 2026-11-29 steer a ported module gets its cargo tests and its Python tests retire with it.
4. [ ] Port the next ranked path (SessionStart, then the ledger and event readers, then sampo next) while each one moves its metric; a long-lived port that does not cut CPU and PSS by half is reverted to the Python path.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T20:11:58Z created
- 2026-11-29T20:17:36Z criterion 1 text: research/rust-port.md ranks the ports by measured hook_ms and CLI wall time (24 h of events), each with its expected saving → research/rust-port.md ranks the ports by measured CPU seconds, resident memory (PSS) and wall time per day: hooks (24 h hook_ms: 94.7 min, PreToolUse 27,486 calls at 71 ms median), the long-lived processes (land, runner, pilots: 26 processes, 2.6 GB on 2026-11-29), the CLI verbs, and the test suite per class (61 test processes, 6.3 GB, half the busy CPU), each with its expected saving
- 2026-11-29T20:17:38Z steer (user, 2026-11-29): Rust is for CPU and memory too, not only latency: rank ports by CPU and PSS as well as wall time; tests move with the code they test (a ported module gets cargo tests, its Python tests retire)
- 2026-11-29T20:39:01Z planning pass: fill refused: the reply has no entry for it
- 2026-11-29T21:11:25Z planning pass: wrote interpretation, approach, risks, dissent from one model call
- 2026-11-29T21:11:41Z planning pass: scope plugin/native/crates/sampo-fast/src/main.rs, plugin/lib/sampo/hooks.py, plugin/lib/sampo/ambient.py, plugin/lib/sampo/cpu.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lib.py
- 2026-11-29T23:28:41Z batched into T-8461
- 2026-12-03T12:51:05Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
- [ ] CLEAN: T-6891 LOW notes left open: targets.turn_waste and selfcheck.turn_waste_fix re-sum the same count; turn_waste sits in the HEAVY table though it needs no transcript walk; selfaware.cmd_misses repeats the --days 30 default; main.rs fresh() r… (f-e1c1369f discovered) — whole text: audits/T-8206.finding-e1c1369f.md
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Extend the existing `plugin/native/crates/sampo-fast` binary with subcommands for each hot path (PreToolUse guard for Bash/Edit, SessionStart, `sampo next`, ledger/event readers). `plugin/bin/sampo` / hook entry points try the Rust binary first and fall back to `plugin/lib/sampo/hooks.py`, `fmguard…
- Port only the shared readers (ledger, events) to Rust as a library exposed through PyO3. The Python hooks and `sampo next` keep their logic and call native parsing. The "fallback" is then a pure-Python import path in `core.py`.
- A measurement-first task. Profile each path (where does `sampo next`'s 8.5–10 s go: interpreter startup, imports, ledger scans, `lanes.py`?). Port only what profiling proves is hot, and the per-step before/after numbers are the deliverable.
- Treat T-3915 and T-8199 as the specs for the guard and SessionStart ports. Their acceptance criteria in `.sampo/tasks/` define parity, and the remaining items (next, readers) follow the same pattern without a task ID.
Approaches:
- One Rust subcommand per path in `sampo-fast/src/main.rs`, ported in this order: event/ledger reader → guard → SessionStart → `next`. The shell shims (`plugin/bin/sampo`, the hook command in `plugin/hooks/`) `exec` the binary when present. On a nonzero "fallback" exit code they rerun the Python. A p…
- Port the readers first as a shared crate module, since guard, SessionStart and `next` all read the ledger and events. Later ports reuse it and each one only adds its own decision logic. Python stays canonical, and Rust declines any input shape it doesn't recognise.
- For `sampo next`, first cut Python cost itself: lazy imports in `cli.py`, an index or cache over `.sampo/tasks/` (2418 files) and `.sampo/archive/`. Port to Rust only the scan/rank kernel that is still hot after that.
- Gate each step on `bench_hooks.py` (extended with `next` and reader cases if they are absent) together with `run.py`, `roundtrip.py` and `fm replay`. Record before/after in CHANGELOG/MASTER for each port.
Failure modes:
- Guard semantics drift. The Rust Bash/Edit matcher (the regex/glob rules in `fmguard.py`, the most-changed file) disagrees with Python on edge cases, such as quoting, heredocs, path normalisation and symlinks. The result is that it allows what Python would deny. Fail-open on error inverts the fallba…
- The fallback never runs or always runs. A stale or missing binary, a wrong-arch build, or a shim that swallows the exit code leaves Python running silently every time. Benchmarks then show no gain, or hooks break on machines that have no Rust toolchain. `fm doctor` should report which path is activ…
- Measurement misleads. A warm cache versus a cold one, or a benchmark that excludes Python interpreter startup (the real SessionStart cost), gives misleading numbers. So does `next` being measured on the fixture repo instead of a real `.sampo/` with thousands of tasks.
- Ledger/event format coupling. Rust readers hard-code a schema that `core.py`/`hooks.py` keep evolving (high churn). Partial or concurrent writes, mid-append lines, or new event types then make Rust error or return different results than Python.
## Dissent
- [x] rival reading: Extend the existing `plugin/native/crates/sampo-fast` binary with subcommands for each hot path (PreToolUse guard for Bash/Edit, SessionStart, `sampo next`, ledger/event readers). `plugin/bin/sampo` / hook entry points try the Rust binary first and fall back to `plugin/lib/sampo/hooks.py`, `fmguard… — answered: adopted: one extended binary avoids a build per path, and the shims can fall back to Python. Rival reading: Extend the existing `plugin/native/crates/sampo-fast` binary with subcommands for each hot …
- [x] rival reading: Port only the shared readers (ledger, events) to Rust as a library exposed through PyO3. The Python hooks and `sampo next` keep their logic and call native parsing. The "fallback" is then a pure-Python import path in `core.py`. — answered: rejected: a PyO3 library keeps the interpreter start that each hook call pays, so the hook ports would not cut the per-call cost the ranking measures. Rival reading: Port only the shared readers (led…
- [x] rival reading: A measurement-first task. Profile each path (where does `sampo next`'s 8.5–10 s go: interpreter startup, imports, ledger scans, `lanes.py`?). Port only what profiling proves is hot, and the per-step before/after numbers are the deliverable. — answered: adopted: measurement comes first; step 1 is the ranked profile, and each port's NUMBERS line depends on it. Rival reading: A measurement-first task. Profile each path (where does `sampo next`'s 8.5–1…
- [x] rival reading: Treat T-3915 and T-8199 as the specs for the guard and SessionStart ports. Their acceptance criteria in `.sampo/tasks/` define parity, and the remaining items (next, readers) follow the same pattern without a task ID. — answered: adopted: the T-3915 and T-8199 acceptance criteria define guard and SessionStart parity, so they are the specs for those two ports. Rival reading: Treat T-3915 and T-8199 as the specs for the guard a…
- [x] rival approach: One Rust subcommand per path in `sampo-fast/src/main.rs`, ported in this order: event/ledger reader → guard → SessionStart → `next`. The shell shims (`plugin/bin/sampo`, the hook command in `plugin/hooks/`) `exec` the binary when present. On a nonzero "fallback" exit code they rerun the Python. A p… — answered: adopted: the port order of readers, guard, SessionStart and next is the one the steps follow; the shims exec the binary and fall back to Python on a nonzero exit code. Rival approach: One Rust subcom…
- [x] rival approach: Port the readers first as a shared crate module, since guard, SessionStart and `next` all read the ledger and events. Later ports reuse it and each one only adds its own decision logic. Python stays canonical, and Rust declines any input shape it doesn't recognise. — answered: adopted: the readers go first in the crate, since guard, SessionStart and next all read the ledger; Python stays canonical and Rust declines inputs it does not recognise. Rival approach: Port the rea…
- [x] rival approach: For `sampo next`, first cut Python cost itself: lazy imports in `cli.py`, an index or cache over `.sampo/tasks/` (2418 files) and `.sampo/archive/`. Port to Rust only the scan/rank kernel that is still hot after that. — answered: rejected: lazy imports are a useful baseline, but a Python fix would lower the before-number the footprint criterion measures and leave no port behind; the task is the ports. Rival approach: For `sam…
- [x] rival approach: Gate each step on `bench_hooks.py` (extended with `next` and reader cases if they are absent) together with `run.py`, `roundtrip.py` and `fm replay`. Record before/after in CHANGELOG/MASTER for each port. — answered: adopted: each step is gated on bench_hooks.py together with run.py, roundtrip.py and fm replay, with before and after recorded in CHANGELOG/MASTER for each port. Rival approach: Gate each step on `be…
