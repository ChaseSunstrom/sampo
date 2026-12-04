# Brainstorm — lens: hook latency

Answering a left-over question first: set the hook p95 budgets by event, not as one number: PreToolUse ≤ 40 ms, UserPromptSubmit ≤ 120 ms, SessionStart ≤ 400 ms blocking. A session makes hundreds of tool calls, so the per-call hook cost is multiplied by how many calls the session makes. These figures are assumptions to confirm with `bench_hooks.py`.

- **Detach the auto-update check from SessionStart** — FIX — value 5 — effort S — risk low — category: performance
  Why: T-3874 part 2 runs `sampo update` (a `git fetch origin`) "from SessionStart or the drive's idle tick". A slow or blackholed network would stall every session start.
  Done when: a test that blackholes the network shows SessionStart p95 unchanged with auto-update on. The check runs detached, with a hard timeout, and writes its result for the next session.

- **Make shim plugins register zero hooks, and flag duplicates in doctor** — FIX — value 4 — effort S — risk low — category: performance
  Why: the thin `foreman` and `foreman-ui` shims depend on `sampo`. If both register the same hook, every event runs twice during the rename window. Assumption: shim manifests are not yet checked for hooks.
  Done when: `sampo doctor` fails if one command is registered by two enabled plugins, and a test asserts the shims' `hooks.json` is empty.

- **Prove .pyc caching works for the installed plugin** — FIX — value 4 — effort S — risk low — category: performance
  Why: assumption: the marketplace-cache plugin dir may be read-only or fresh per version, so each hook recompiles Python on every run.
  Done when: `install.sh` and `sampo update` precompile the hook modules. A bench row shows the second-run import time equals the warm baseline, with `__pycache__` untouched afterwards.

- **Put new hooks behind an admission gate** — FEATURE — value 4 — effort M — risk low — category: process
  Why: T-3857 to T-3867 add a hook-loaded problem-solving skill and a skill router, and each adds per-prompt work. A hook needs a bench row, a p95 under its event budget and a guard-intact check to be registered.
  Done when: the ship gate fails if `hooks.json` lists a command with no bench row, and a seeded slow hook is rejected.

- **Match skills with a precomputed trigger table, never a model** — PERFORMANCE — value 4 — effort M — risk med — category: skill routing
  Why: T-3858 wants "a hook offers the one matching pointer at the moment". The index is built offline, and the hook does one dict or trie lookup against the prompt.
  Done when: the skill-routing hook makes no model or network call (asserted by a syscall trace), and it adds ≤ 15 ms p95 at 1,400 indexed skills.

- **Add a deterministic syscall-count budget per hook** — PERFORMANCE — value 4 — effort M — risk low — category: gates
  Why: wall-time benches are noisy (the bench has `--runs 20`). A count of execve, openat and stat calls from `strace -c` is stable across machines. Assumption: `strace` is available in CI.
  Done when: the bench prints syscalls per hook, a committed budget file fails the gate on a 20% rise, and a deliberate extra `stat` loop trips it.

- **Lock waits in hooks are non-blocking and check whether the holder is alive** — FIX — value 4 — effort S — risk low — category: reliability
  Why: a funnel held the moons store (pid 354727) and refused jobs on 2026-11-07, so stale or long-held locks do occur. A hook waiting on one stalls the turn.
  Done when: a fixture holding the state lock from a dead pid and from a live one lets a hook finish in under 50 ms and note "skipped, lock held". Only the Ward path still decides.

- **Bench on slow filesystems and weaker machines** — FEATURE — value 3 — effort M — risk low — category: devices
  Why: Claude Code also runs on Mac, Windows and WSL, and homes can be on NFS or FUSE. Fork and stat costs differ there. Assumption: no bench row covers them.
  Done when: `bench_hooks.py --profile slowfs|lowcpu` runs with `cpu.max` throttling and a latency-injecting overlay. The budgets are published per profile.

- **Cap hook fan-out from subagents** — PERFORMANCE — value 3 — effort M — risk med — category: performance
  Why: assumption: every subagent and lane tool call fires the full hook chain, so a 50-lane fleet multiplies the cost. Count invocations per event in the ledger first.
  Done when: a census shows invocations per session by event. Read-only, repeated subagent calls take the cached-verdict path, and the Ward still sees every command.

- **wild — Run a latency lottery: fully trace 1% of real invocations** — FEATURE — value 3 — effort S — risk low — category: observability
  Why: always-on tracing costs the latency it measures. A 1% sample of real hook runs carries a phase breakdown (spawn, import, read, compute, write) into a ring file.
  Done when: `sampo hooks phases` prints a p95 breakdown from a week of real traffic, and the untraced 99% shows no overhead in the bench.

- **wild — Allow read-only tools optimistically and audit afterwards** — FEATURE — value 3 — effort L — risk high — category: security
  Why: for provably read-only tools (Read, Grep) the hook returns allow at once. The real check runs in the background and can revoke the session's bypass if it finds a violation. This is a latency-versus-guard tradeoff and needs a cold review.
  Done when: a fixture where a "read-only" tool touches a protected path is caught within one turn, the p95 for those tools falls to near the host floor, and Ward parity tests pass.

- **wild — Test that the guard still works with every Sampo hook but the Ward off** — FEATURE — value 3 — effort S — risk low — category: safety
  Why: it shows the Ward alone is the only blocking cost, and gives a proven minimal tier to fall back to when the budget is missed.
  Done when: a "ward-only" profile passes the full refusal corpus and measures within 10% of the host's empty-hook floor.

Next question: Which hooks run on the critical path before the model call (UserPromptSubmit, PreToolUse) and which could the host run asynchronously, and does Claude Code's current hook API expose an async option?

Next question: What is the per-session invocation count by event and hook in the real ledger, so the budget can be set from actual call counts rather than guessed?
