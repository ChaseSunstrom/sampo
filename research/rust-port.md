# Rust port ranking: Sampo's hot paths (T-8461, T-8199, T-8206)

Question: which Python hot paths are worth porting to Rust (the `plugin/native` layer), ranked by CPU seconds, PSS and
wall time. Method: cProfile of one warm SessionStart and one warm PreCompact in a scratch project (caches filled by an
unprofiled run first), plus the interleaved hook bench (`hook_bench.py`). The box was loaded (load average ~40 on 13
cores) while these ran, so the wall numbers are relative, not absolute.

## Measured

| Path | CPU (profiled, warm) | Wall share | PSS | Note |
|---|---|---|---|---|
| Python import of ~100 sampo modules (marshal.loads 0.080 s; lanes 0.050, cpu 0.032, lane_preview 0.016, mandate 0.015, py regex load 0.011, outcomes 0.007) | ~0.15 s | largest single share | not measured | Not a port: Rust does not remove the import. Fix is lazy import of modules SessionStart does not use. |
| `core.next_for` (the next action) | 0.110 s | ~1/3 of session_context | not measured | Pure state reading. Port only after the state model is stable; high cost. |
| `hooks._cards_line` → `callcards.cards` / `_load` (card digests, 44 loads) | 0.040 s + 0.017 s | medium | not measured | Hashing card folders. Good port candidate: file walk + sha256 is what Rust does well. Expected save ~0.03 s. |
| `cpu._scan` (the /proc walk for the CPU goal) | 0.045 s per scan, 3 scans (0.135 s) | only on a stale selfcheck cache (every 300 s) | not measured | Best port candidate by CPU per call: a /proc walk is the Rust case. Expected ~5 ms per scan. |
| `regen_views` / `state_dict` | 0.039 s each | small | not measured | Skip rewrites when unchanged (already done); not a port. |
| git forks (`core._git`, 2 calls warm, 6 cold) | 0.011 s warm, 0.081 s cold | cold only | not measured | The cost is the fork, not the code. Port is pointless; batch or skip instead. |
| `fsync` on rebuildable session markers | ~0.104 s before the cut, ~0.008 s after | removed | n/a | Done (durable=False on pid map, title marker, skill list). Not a port. |

Hook bench, interleaved (base = d566f9daa, lane = this branch, same load):
- SessionStart p50: base 693 ms vs lane 613 ms (one 10-round run; see `task log` for the earlier 5-round pairs).
- PreCompact p50: base 203 ms vs lane 288 ms (noisy; the earlier pairs showed no difference).

## Ranking (port value = measured CPU saved per call, then PSS, then wall)

1. `cpu._scan` → Rust /proc walker. Largest CPU per call, cleanly separable, parity testable against the Python `_scan`
   on a fixture /proc tree. Footprint: a short-lived helper is not the risk; a long-lived one would be.
2. Card digest (`callcards._load` / `_digest`) → Rust folder hash. Small, deterministic output: parity is a byte
   comparison of the digest against Python on the same tree.
3. `core.next_for` → Rust. Large, but it depends on the state model; port last.
4. Import cost: not a port (lazy imports first).

Not ported in T-8461. The `native` layer already has `sampo-fast` with a parity harness (`tests/test_fast_equiv.py`)
and a decision ledger (`plugin/native/DECISIONS.json`). The `test_native -k Parity` and `-k Footprint` verifies name a
module (`test_native.py`) that does not exist yet; creating it is part of the port work, not done here.

## Next steps (ordered)

1. Lazy-import `lanes`, `cpu`, `lane_preview`, `mandate`, `outcomes` on the SessionStart path (≈0.12 s CPU).
2. Port `cpu._scan` to `sampo-fast` with a parity test against the Python scan; add a footprint test.
3. Port the card digest; parity by byte comparison.
4. Re-measure the interleaved bench on an idle box and record the SessionStart p50 against the 300 ms target.

# Second measurement, 14 December: where Sampo's CPU, memory and wall time go (T-8206 step 1)

Older code than today's and a loaded machine: read it as a ranking, not as today's times. The first section is the narrower
profile of SessionStart and PreCompact.

Measured 2026-12-14 ~09:00–09:10 CST (15:00–15:10 UTC) on this box, 16 CPUs. **The box was under heavy load while measuring: load average 35–38 against 16 CPUs** (the test suite was running). Hook timings from the event log were taken at load ~2–3, so they are close to normal. The probes and the bench were taken at load 35, so they are inflated. The bench reports its own inflation factor of about 1.36 at load 2.6. Treat every number below as relative. Read the ranking first, and the absolute numbers second.

### Sources

- **Hook wall time, 24 h and 7 d:** `hook_ms` and `hook_slow` lines in `~/.claude/foreman/state/events.jsonl` (last 60 MB, aggregated by event and tool).
- **Hook CPU per call:** `sampo bench hooks --json --runs 5` (cpu_p50, cpu_p95, p50/p95 wall).
- **Interpreter floor:** `python3 -c pass` timed 5 times (median 30 ms wall, max 103 ms under load).
- **CLI wall:** `sampo task show T-8206` median 651 ms; `sampo next` median 14.1 s (max 44.9 s) over 3 runs at load 35. The plan's quieter figure was 8.5–10 s.
- **Live memory and CPU by family:** one `ps` snapshot. **PSS is not measured:** reading `/proc/PID/smaps_rollup` is blocked by the guard's credentials category. The table gives RSS only.

### Ranking

Estimated CPU is per day: calls per day × bench cpu_p50 per call. It is an estimate because the bench ran under load.

| rank | path | 24 h calls | wall p50 / p95 (ms) | 24 h wall (min) | est. CPU (min/day) | expected saving with a full port |
|---|---|---|---|---|---|---|
| 1 | **PreToolUse guard for Bash** (`fmguard` + `hooks.py`) | 29,225 | 202 / 1,795 | **230** | **~50** (cpu_p50 103 ms; `:block` 90 ms; `:script` 228 ms) | ~80–90% of its CPU, about 40 min/day. Only if the defer rate stays low (see below). |
| 2 | **PreToolUse guard for Edit / Write / Monitor** | 3,864 / 743 / 1,384 | 203 / 238 / 128 | 31 / 13 / 4 | ~6 / ~1 / ~2 | same shape as #1. It is the same code, so port it with #1. |
| 3 | **Stop hook** | 1,203 | 3,531 / 13,685 | **105** | ~1.6 (cpu_p50 80 ms) | **unknown.** The events log has no phase breakdown for Stop. Its wall time is large, so the cost is somewhere other than the process floor. Add phase timing first (a probe, not a port). |
| 4 | **sampo next** (CLI) | not counted in events | 14,108 median (probe, load 35); 8.5–10 s quiet | not counted | unknown | high per call. Frequency is not in the log. Cut the Python cost first; port only the scan and rank kernel that stays hot. |
| 5 | SubagentStartContext | 918 | 265 / 801 | 5.3 | ~0.8 | small |
| 6 | SessionStart | 130 | 184 / 4,317 | 2.4 (9.9 over 7 d) | ~0.2 | small per day, but a p95 tail of 4.3 s |
| 7 | UserPromptSubmit / PostToolUseValidate / Read / Grep | 1,137 / 4,348 / 2,052 / 726 | 33 / 27 / 24 / 22 | 7.5 / 5.1 / 3.5 / 0.6 | ~1.5 / ~4 / ~1.7 / ~0.5 | **do not port.** The per-call time is about the interpreter floor and its imports. A lazy-import cut in the Python hook is cheaper. |
| — | PreCompact | 35 | 4,016 / 5,726 | 2.2 | — | not a hot path by volume |

Totals: all hooks take about 411 wall-min/day (24 h). Estimated CPU is about 70 CPU-min/day, and the Bash guard is about 70% of that.

#### The guard is most of the hook time for guarded tools

Within the events log, the share of hook wall time spent inside the guard was: Bash 174 of 198 ms median (88%), Edit 260 of 319 (82%), Write 253 of 344 (74%), Monitor 124 of 153 (81%).

Slow calls (`hook_slow`, PreToolUse) split by phase, and no single phase dominates. The phases are roughly equal in both count and median ms:

| phase | calls | median ms |
|---|---|---|
| asks | 686 | 1,994 |
| parse | 577 | 1,898 |
| state | 742 | 1,765 |
| rules | 202 | 1,326 |
| after (post-check) | 246 | 4,565 |
| imports | 71 | 1,195 |

**Consequence:** porting only one phase (say the parser) saves little, because the other phases still run in Python and still pay the import cost. The guard has to be ported whole, or a Rust decision has to defer to Python. The deferral rate is then the number to watch.

#### The per-process floor is the cost of the cheap hooks

`sampo bench hooks` gives cpu_p50 of 50–100 ms for every hook, including the cheap ones (UserPromptSubmit 78 ms, PostToolUse 54 ms, SessionEnd 51 ms, TaskCompleted 51 ms). The bare interpreter is 30 ms wall. So each hook process pays a fixed 40–70 ms of imports and state loading before it does any work. The Rust fast path in `plugin/native/crates/sampo-fast` already removes that floor for the calls it allows (Read, Agent, outward tools). It does not touch the Bash, Edit or Write guards.

### Existing Rust fast path: what it covers and what it doesn't

`plugin/native/crates/sampo-fast/src/main.rs:185–225` (`allow`) answers "allow silently" only for Read, Agent/Task, the schedulers, the outward tools and the docs MCP tools. For **Bash, Edit, Write and Monitor it returns None and defers to Python**. The source comment gives the reason. Their allow path reads the user's rules, the lease and intent bus, the lane start, the ask and taint checks and the note builders. It writes the pause and last-command stamps. None of that is mirrored. T-3915 measured Bash at 66% of PreToolUse calls and 70% of the hook time on a 161k-row ledger. Today's 24 h numbers say the same thing (29,225 of about 45,000 hook calls, about 72% of hook CPU).

So the Bash guard port is not a tweak to the fast path. It is a new decision procedure for `fmguard` (the regex, quoting, heredoc and symlink rules, and the most-changed file in the repo). It needs its own parity oracle.

### Memory: live families (RSS, one snapshot, not PSS)

| family | processes | RSS (MB) | CPU sum (% of one core) |
|---|---|---|---|
| test-suite (run.py, unittest, forkcli, faulthandler workers) | 80 | 5,474 | 1,048 |
| claude CLI | 59 | 5,979 | 529 |
| pilot | 4 | 874 | 49 |
| hook | 4 | 345 | 223 |
| runner | 3 | 268 | 1 |
| other (git, rustc and misc) | 505 | 14,782 | 95 |

Total CPU at that instant was about 1,900% of one core on 16 CPUs. The test suite took more than half of it. The long-lived processes (pilot and runner, about 1.1 GB RSS together) are small next to the test suite and the claude CLI.

**Finding:** none of the hot paths measured is a long-lived process. The hooks and the guard are the hot code. The test suite is the largest CPU and memory consumer on the box, but porting it to Rust is not a plan. Its lever is the gates that already exist (the CPU cap and the memory cap). The plan's criterion 3 (the Footprint test for land, runner and pilot) would measure processes that are not the top cost, so it needs a decision. See below.

### Recommended port order

1. **Guard for Bash, Edit, Write, Monitor, as one port.** Shape: a Rust decision (allow, deny, or defer) that mirrors `fmguard` and the `hooks.py` guard path. It returns defer for every branch it does not mirror, so the Python fallback stays. Parity test: replay recorded payloads through the Rust and Python paths and compare decision and output. Verify per step with the bench (`sampo bench hooks`, PreToolUse:Bash and PreToolUse:Edit rows).
2. **Stop hook, phase timing first.** Add phase timing (a probe). Port only the phase that shows the cost.
3. **sampo next.** Cut the Python cost first (lazy imports, the index over `.sampo/tasks/`). Port the kernel that is still hot after that.
4. SubagentStartContext, then SessionStart (T-8199's spec).
5. The cheap hooks: no Rust port. Lazy imports in the hook entry point.

### Gaps and what would settle them

- **PSS** needs `smaps_rollup` access (the guard blocks it under the credentials category). Settle with `sampo task set T-8206 --allow credentials` if PSS is wanted, or accept RSS.
- **Per-hour footprint for land, runner and pilot** (criterion 3): not measured. A sampling loop at quiet load is needed, not one snapshot.
- **Stop phase breakdown:** not in the log. Add phase timing.
- **sampo next call frequency:** not in the log. Count it.
- **Quiet-load numbers:** every absolute number above that was measured under load 35 is inflated. Re-run `sampo bench hooks` when load is under about 4.

### Decision for review

Criterion 3 of T-8206 requires that each long-lived process ported (land, runner, pilot) cut CPU and RSS by half. The measurements say none of those is a hot path, so criterion 3 cannot be met by porting the processes that matter. The planning pass's `test_native -k Footprint` should either be scoped to a process that is ported, or dropped from this task. Recorded as a decision in the final report.
