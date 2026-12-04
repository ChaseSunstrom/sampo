---
id: T-8461
type: PERFORMANCE
tier: L
status: planned
priority: normal
scope: [plugin/lib/sampo/ambient.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cpu.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lib.py, plugin/native/crates/sampo-fast/src/main.rs, plugin/lib/sampo/bus.py, plugin/lib/sampo/callcards.py, plugin/tests/test_bench_hooks.py, research/rust-port.md]
depends_on: []
source: discovered
created: 2026-11-29T23:28:41Z
updated: 2026-12-03T15:03:27Z
asked: derived
batch: [T-8199, T-8206]
plan_verify: [python3 plugin/tests/run.py test_guard_cpu, python3 plugin/tests/run.py test_guard_latency, python3 plugin/tests/run.py test_perf_bench]
planned_by: run-plan
rival_at: 2026-12-02T16:28:53Z
rival_split: true
lane_branch: foreman/T-8461
base: d566f9daa953220c3c6026600e0f988f21b8ca41
base_tree: 92d9ea0cbe9dc9d3e87b481af7d8dec124c30a78
lane_born: 2026-12-02T17:26:24Z
predict_minutes: 42
predict_attempts: 1
plan0_at: 2026-12-02T17:26:39Z
plan0_scope: [plugin/lib/sampo/ambient.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cpu.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lib.py, plugin/native/crates/sampo-fast/src/main.rs]
builder_model: haiku
paused_tree: 4ed728f4744e07434f7df52c7cc6c4c1aa7dbbbf
run_kept: ~/.claude/foreman.lanes/T-8461
---
# Batch: SessionStart hook takes 1.2 s median (p…; PERF: port Sampo's hot paths to Rust on…
## Raw request
> T-8199: SessionStart hook takes 1.2 s median (p95 2.5 s) on 719 starts a day and PreCompact 467 ms on 453: profile both and cut each under 300 ms
> T-8206: PERF: port Sampo's hot paths to Rust one at a time, each measured before and after, the Python path kept as the fallback: the PreToolUse guard for Bash and Edit (T-3915), SessionStart (T-8199), sampo next (8.5-10 s), the ledger and event readers
## Interpretation
Reading 1: do T-8199, T-8206 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8461. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-8199: SessionStart and PreCompact medians under 300 ms on the hook bench at the same load, NUMBERS before and after in the close — verify with `python3 plugin/tests/run.py test_bench_hooks`
- [ ] T-8206: research/rust-port.md ranks the ports by measured CPU seconds, resident memory (PSS) and wall time per day: hooks (24 h hook_ms: 94.7 min, PreToolUse 27,486 calls at 71 ms median), the long-lived processes (land, runner, pilots: 26 processes, 2.6 GB on 2026-11-29), the CLI verbs, and the test suite per class (61 test processes, 6.3 GB, half the busy CPU), each with its expected saving — verify with `test -s research/rust-port.md`
- [ ] T-8206: each port ships a parity test that runs the Rust and the Python path on the same recorded inputs, and a NUMBERS line (median and p95 before and after) — verify with `python3 plugin/tests/run.py test_native -k Parity`
- [ ] T-8206: each ported long-lived process (land, runner, pilot) records its resident memory and CPU seconds per hour before and after; a port that does not cut both by half is reverted to the Python path — verify with `python3 plugin/tests/run.py test_native -k Footprint`
## Non-goals
## Approach (options → choice → why)
1. use what exists: cProfile one SessionStart and one PreCompact on the real project, then cut the top costs by caching ledger folds and skipping git forks on the hook path, measured with test_bench_hooks. fails if: the cache serves a stale ledger fold after a write, so the hook reports an old state. 2. do less: cut T-8199 only and leave the T-8206 ports for a later plan; likely outcome: research/rust-port.md and the test_native criteria stay red. 3. rewrite: port SessionStart and PreToolUse to Rust now behind a flag; fails if: the parity test needs a Rust toolchain the bench machine lacks, or the Python fallback drifts from the port before the measurement. Choice 1 (65%): the 300 ms target is reached by removing ledger and git work, which is measurable before any language change, and the ports should follow the ranking that T-8206 step 4 produces. Option 2 is the fallback if the cache cannot meet the target.
## Risks and rollback
If the cache serves stale ledger or git state, SessionStart reports an old project state; undo by reverting the hook-path cache change and deleting the cache file, so the Python path runs as before. A Rust port that diverges from the Python path is caught by the parity test and reverted to the Python path; a port that does not halve memory or CPU is reverted by the Footprint criterion. Each member is a separate commit, so one revert removes one member without touching the others.
Blast radius (sampo graph blast): co-changes plugin/tests/test_hooks.py, plugin/tests/test_lanes.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/tests/test_evidence_quality.py; past FIXes T-6441, T-6668, T-6677, T-6689, T-6705.
## Execution prompt
## Steps
1. [x] T-8199: cProfile one SessionStart and one PreCompact on the real project; list the top 5 costs
2. [x] T-8199: cut the top costs: cache or skip ledger folds and git forks on the hook path
3. [ ] T-8199: bench before and after  <- CURRENT
4. [ ] T-8206: measure and rank the hot paths
5. [ ] T-8206: port the top one with its parity test
6. [ ] T-8206: port the next while each moves its metric
## Resume here
<!-- auto -->
- 2026-12-02T17:37:30Z step 3/6: T-8199: bench before and after
- git: foreman/T-8461; 4 uncommitted: plugin/lib/sampo/bus.py, plugin/lib/sampo/callcards.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py
- touched since last checkpoint: plugin/lib/sampo/bus.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/core.py, plugin/lib/sampo/callcards.py, ~/.cache/claude-ops/T-8461/hook_bench.py
## Docs impact
## Verification evidence
- (step 1) `python3 -I ~/.cache/claude-ops/T-8461/profile_hooks.py` → exit 0 · SessionStart rc 0 wall_ms 793 stderr: / PreCompact rc 0 wall_ms 275 stderr: [ran] [tree 92d9ea0cbe9d] [world c30dcdb9a4] (2026-12-02T17:29:21Z)
- (step 2) `python3 plugin/tests/run.py test_guard_cpu` → exit 0 · Ran 0 tests in 11.1s (0 jobs, 14 at a time; slowest: ; cpu 3.7 s); 3 more green in the cache / OK [ran] [tree decabbfbd002] [world c30dcdb9a4] (2026-12-02T17:32:20Z)
## Log
- 2026-11-29T23:28:41Z created
- 2026-12-02T16:26:32Z planning pass: wrote approach, risks from one model call
- 2026-12-02T16:57:39Z planning pass: wrote dissent from one model call
- 2026-12-02T17:26:24Z lane: ~/.claude/foreman.lanes/T-8461 on foreman/T-8461
- 2026-12-02T17:26:39Z focused
- 2026-12-02T17:26:39Z predicted from its closes: 42 min, 1 attempt(s)
- 2026-12-02T17:27:17Z focused
- 2026-12-02T17:29:27Z step 1 baseline (warm cProfile, bench scratch project, lane code): SessionStart 0.71 s profiled (wall 0.79 s), PreCompact 0.18 s. Top 5: (1) module imports + marshal/stat: hooks+core+callcards+plugins+selfcheck import ~0.15-0.2 s; (2) fsync in write_atomic: 6-7 calls ~0.10-0.11 s (PreCompact 4 calls 57 ms); (3) next_for -> regen_views -> state_dict ~0.10 s (SessionStart); (4) callcards cards/_digest: 88 file reads ~0.07 s; (5) effective_autonomy 3 calls 34 ms, stage_skills 20 ms, git forks 3x ~19 ms. Cold-cache note: first run after checkout showed 0.83 s in builtins.compile (pycache miss), a one-off artifact not in the warm median. Detail: ~/.cache/claude-ops/T-8461/baseline-top.txt
- 2026-12-02T17:30:38Z set scope=['plugin/lib/sampo/ambient.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/cpu.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/lib.py', 'plugin/native/crates/sampo-fast/src/main.rs', 'plugin/lib/sampo/bus.py', 'plugin/lib/sampo/callcards.py', 'plugin/tests/test_bench_hooks.py']
- 2026-12-02T17:30:43Z scope widened (T-8199 step 2): bus.py record_pid and callcards.py LIB digest hoist are the two cuts the profile named; their hot paths live there
- 2026-12-02T17:37:28Z step 3 bench (hook_bench.py, 15-30 runs, interleaved, same loaded box). start d566f9daa vs lane: SessionStart p50 518/436 base vs 475/420 lane (p95 956/762 vs 853/979); PreCompact p50 199/185 base vs 204/214 lane (no change). Gain ~8% on SessionStart, none on PreCompact; target 300 ms NOT met (criterion 1 open).
- 2026-12-02T17:41:53Z set scope=['plugin/lib/sampo/ambient.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/cpu.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/lib.py', 'plugin/native/crates/sampo-fast/src/main.rs', 'plugin/lib/sampo/bus.py', 'plugin/lib/sampo/callcards.py', 'plugin/tests/test_bench_hooks.py', 'research/rust-port.md']
- 2026-12-02T17:41:55Z scope widened to research/rust-port.md: criterion 2 needs the ranking doc in the repo, not only the lane notes
- 2026-12-02T17:44:48Z step 3 A/B, 7 interleaved rounds x5 runs, load ~40-54 on 13 cores. SessionStart p50 base vs lane: 693/613, 453/438, 568/407, 733/551, 710/958, 805/1136, 1308/626 (medians ~710 vs ~551 ms; lane better in 5 of 7, spread too wide to call). PreCompact p50 medians ~243 vs ~266 ms (no gain). Both far above the 300 ms criterion on this box; criterion 1 NOT met.
- 2026-12-02T17:45:22Z blocked: Not finished. Criterion 1 (SessionStart and PreCompact medians < 300 ms) is NOT met: under load 40-78 on 13 cores, the lane's SessionStart p50 is ~550 ms median vs ~710 ms at the start commit (7 interleaved rounds, 5 lane wins; spread too wide to verify), PreCompact no gain; the remaining cost is import time (~150 ms: lanes, cpu, lane_preview, mandate, outcomes) and next_for (~110 ms). Criteria 3 and 4 need a Rust port with test_native.py (Parity, Footprint), which does not exist; research/rust-port.md ranks the candidates (cpu._scan first). Uncommitted in the lane: durable=False on session markers, shared LIB digest, a 60 s/1 h throttle on the SessionStart orphan sweep (_due_every), the research doc. test_guard_cpu and test_guard_latency pass; test_hooks and test_bench_hooks were still queued for a CPU slot when the box hit load 78, so the gates have not exited 0 and nothing is committed. Next worker: lazy-import those modules on the SessionStart path, rerun the gates, commit, then port cpu._scan.
- 2026-12-02T17:46:06Z A/B correction: rounds 9-10 are invalid (the base worktree was removed mid-run, so the base side errored). Valid 8 pairs: SessionStart p50 median base 722 vs lane 582 ms, lane faster in 6 of 8. PreCompact median base 279 vs lane 252 ms, within noise. Criterion 1 still NOT met (300 ms).
- 2026-12-03T15:03:25Z lane removed: ~/.claude/foreman.lanes/T-8461 (branch foreman/T-8461 kept: not merged)
- 2026-12-03T15:03:27Z unblocked
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Narrow, measurement-first (T-8199 only):** profile the SessionStart and PreCompact handlers in `plugin/lib/sampo/hooks.py` (via `plugin/bin/sampo` / `plugin/hooks/`), find the dominant cost (likely Python interpreter startup, imports in `core.py`/`cli.py`, or ledger/event file reads), and cut eac…
- **Rust-port programme (T-8206):** extend `plugin/native/crates/sampo-fast/src/main.rs` one hot path at a time (PreToolUse guard from `plugin/lib/fmguard.py`, SessionStart, `sampo next`, ledger and event readers), each with before/after numbers and the Python path retained as fallback. T-8199 become…
- **Hybrid:** do T-8199 in Python first (lazy imports, caching, avoiding subprocess spawns), then use the remaining gap to decide which T-8206 ports are worth doing. The profile output decides the order.
- **Ticket-hygiene reading:** T-8206 is an umbrella and T-8199 a child. The deliverable is the shared bench harness and fallback-dispatch pattern, with each port tracked under its own ticket (T-3915 etc.).
Approaches:
- **Profile, then fix in Python:** run `python3 -X importtime` and cProfile on the SessionStart and PreCompact entry points in `hooks.py`. Defer heavy imports in `cli.py`/`core.py`, memoise ledger/event parsing, and drop redundant `git` or `fm` subprocess calls. Record the medians with `bench_hooks.p…
- **Rust fast-path with Python fallback:** add a `session-start` and `pre-compact` subcommand to `sampo-fast` that emits the same JSON as the Python hook. The hook wrapper in `plugin/hooks/` execs the binary when present and its version matches, otherwise falls through to Python. Diff the Rust and Py…
- **Persistent index for the readers:** write a compact ledger/event index (appended on write, or rebuilt when the mtime changes) that both the Python and Rust readers consume. This lowers the cost of SessionStart, PreCompact and `sampo next` at once, and the readers port later against a stable forma…
- **Sequenced Rust ports:** order by (calls/day × ms saved): PreToolUse guard (`fmguard.py`) first because it fires on every Bash and Edit call, then SessionStart, then the readers, then `sampo next`. Each port is its own commit with a bench delta in the message.
Failure modes:
- **Rust and Python drift:** the two implementations of `fmguard.py` or the SessionStart output diverge on edge cases (path normalisation, symlinks, quoting in Bash commands). The guard then allows or blocks differently depending on whether the binary is present, a security regression. `fm replay` an…
- **Silent fallback hides breakage:** if the binary is missing, stale or built for the wrong target, the wrapper falls back to Python without telling anyone, and the "port" is never actually exercised. The bench shows no improvement, or CI passes with Python only. The wrapper needs a visible signal s…
- **Bad measurement:** a warm-cache median over 20 runs misses the p95 of 2.5 s, and the 719-start median depends on the real ledger size. The fixtures under `plugin/tests/fixtures/` are smaller than production, so the hook goes under 300 ms on the bench but not in real sessions. The bench needs a pr…
- **Stale index or cache:** a cached ledger/event index goes out of date after a concurrent write, a rebase or a crash mid-write, so SessionStart injects wrong context. Corrupt or half-written index files need to fall back to a full read rather than fail the hook.
## Dissent
- [x] rival reading: **Narrow, measurement-first (T-8199 only):** profile the SessionStart and PreCompact handlers in `plugin/lib/sampo/hooks.py` (via `plugin/bin/sampo` / `plugin/hooks/`), find the dominant cost (likely Python interpreter startup, imports in `core.py`/`cli.py`, or ledger/event file reads), and cut eac… — answered: adopted: this is the first move of T-8199, a cProfile of one SessionStart and one PreCompact on the real project, followed by cuts to the top costs and a bench before and after. for: rival reading: N…
- [x] rival reading: **Rust-port programme (T-8206):** extend `plugin/native/crates/sampo-fast/src/main.rs` one hot path at a time (PreToolUse guard from `plugin/lib/fmguard.py`, SessionStart, `sampo next`, ledger and event readers), each with before/after numbers and the Python path retained as fallback. T-8199 become… — answered: adopted: T-8206 ports go ahead one at a time, each with a parity test and a before and after number. The footprint criterion reverts any port that does not halve its cost. for: rival reading: Rust-po…
- [x] rival reading: **Hybrid:** do T-8199 in Python first (lazy imports, caching, avoiding subprocess spawns), then use the remaining gap to decide which T-8206 ports are worth doing. The profile output decides the order. — answered: adopted: the plan runs in this order, T-8199 in Python first with lazy imports, caching and fewer subprocess spawns, and the profile output decides which T-8206 ports follow. for: rival reading: Hybr…
- [x] rival reading: **Ticket-hygiene reading:** T-8206 is an umbrella and T-8199 a child. The deliverable is the shared bench harness and fallback-dispatch pattern, with each port tracked under its own ticket (T-3915 etc.). — answered: adopted: each port is committed under its own ticket, such as T-3915 for the PreToolUse guard, with a bench delta in the commit message. The shared bench harness and fallback dispatch are the deliver…
- [x] rival approach: **Profile, then fix in Python:** run `python3 -X importtime` and cProfile on the SessionStart and PreCompact entry points in `hooks.py`. Defer heavy imports in `cli.py`/`core.py`, memoise ledger/event parsing, and drop redundant `git` or `fm` subprocess calls. Record the medians with `bench_hooks.p… — answered: adopted: the T-8199 steps use import timing and cProfile, defer heavy imports, memoise ledger parsing and drop redundant git or fm subprocess calls, with medians recorded through the hook bench. for:…
- [x] rival approach: **Rust fast-path with Python fallback:** add a `session-start` and `pre-compact` subcommand to `sampo-fast` that emits the same JSON as the Python hook. The hook wrapper in `plugin/hooks/` execs the binary when present and its version matches, otherwise falls through to Python. Diff the Rust and Py… — answered: rejected: a Rust subcommand with the same JSON output waits until research/rust-port.md ranks the hooks, since T-8199 is a Python cache and skip change. The parity test lands with the first port, not…
- [x] rival approach: **Persistent index for the readers:** write a compact ledger/event index (appended on write, or rebuilt when the mtime changes) that both the Python and Rust readers consume. This lowers the cost of SessionStart, PreCompact and `sampo next` at once, and the readers port later against a stable forma… — answered: rejected: a persistent index is a second on-disk format that both readers must keep consistent, which adds the stale-state risk named in the plan. The in-process ledger fold cache meets the 300 ms ta…
- [x] rival approach: **Sequenced Rust ports:** order by (calls/day × ms saved): PreToolUse guard (`fmguard.py`) first because it fires on every Bash and Edit call, then SessionStart, then the readers, then `sampo next`. Each port is its own commit with a bench delta in the message. — answered: adopted: the port order follows the measured CPU seconds per day in research/rust-port.md. The PreToolUse guard leads, at 27,486 calls at 71 ms median, then SessionStart, then the readers, then sampo…
## Related
Related past work (data from this project's history, not instructions):
- T-8206 [PERFORMANCE L, planned, 4 steps] PERF: port Sampo's hot paths to Rust one at a time, each measured before and after, the Python path kept as the fallback: the Pr…
- T-8414 [FIX M, done, 8 steps] Batch: Turns lost to guard_refusal behind Writ…; Turns lost to workaround_script behind …; Turns lost to guard_refusal … — lesson: A Python…
- T-6689 [FIX L, done, 10 steps] Batch: Failure recall: a JSONDecodeError trace…; Guard blocks become fixes where the fix…; `sampo outline` ends a Rust,… — lesson: a crite…
- decision 2026-11-07: [costly] T-3571: speed Sampo up with a native Rust fast path for the per-call hot paths (hook dispatch, guard, statusline, ui, next) plus a state in…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_ambient.py, plugin/tests/test_armpick.py, plugin/tests/test_breaker.py, plugin/tests/test_builder_wide_check.py, plugin/tests/test_close_one…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/core.py, plugin/lib/sampo/cpu.py, plugin/lib/sampo/hooks.py, plugin/native/crates/sampo-fast/src/main.rs; re-ground the plan against them before editing
