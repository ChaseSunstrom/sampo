# Brainstorm — lens: hook latency

- **Narrow every hook matcher so nothing spawns for tools it ignores** — PERFORMANCE — value 5 — effort S — risk low — category: hook spawn
  Why: assumption: some hooks fire on every tool event, and each spawn pays the interpreter start even when the hook returns "nothing to say". A matcher that never spawns costs 0 ms. This is the cheapest cut and the pack shows no matcher audit.
  Done when: `sampo doctor` prints, per hook, spawns per 100 tool calls and the share that emitted nothing. Every hook above 80% empty has a narrower matcher, or a written reason it can't.

- **Move Ward pre-filters into the host's own rule syntax** — PERFORMANCE — value 5 — effort M — risk med — category: guard
  Why: assumption: Claude Code can evaluate permission-rule-style conditions (an `if` field, `permissions.deny`) in-process. The Ward hook would then spawn only for commands the host rules can't judge. Guard risk is the reason for the parity test below.
  Done when: a generated host rules file plus the full Ward corpus shows every command the Ward denies is also denied by the host rules or still reaches the Ward hook, and hook spawns for ordinary `ls`/`git status` drop to 0.

- **Fuzz the fast path against the full Ward before it ships** — SECURITY — value 5 — effort M — risk low — category: guard parity
  Why: the request says "guard intact", and the pack's candidate speedups (shell prefilter T-0832, native binary, verdict cache) each add a second decision path. A differential fuzzer that mutates real past commands (quoting, `$()`, unicode, env prefixes) keeps the fast path from ever allowing what the full path refuses.
  Done when: CI runs N≥50k mutated commands through both paths and fails on any case where fast allows and full denies. The seed corpus includes every past Ward block.

- **Replay recorded hook payloads against each new hook build** — FEATURE — value 5 — effort M — risk low — category: verification
  Why: `bench_hooks.py --runs 20` times synthetic runs. Real hook stdin from past sessions (redacted) gives byte-identical-output and latency checks on actual traffic, with no paraphrase set needed.
  Done when: `sampo hooks replay --since 7d` reports per-hook p50/p95 and lists any payload whose decision or output changed between HEAD and the previous build. Ship is blocked on a decision change.

- **Inject deltas only: hash each context block per session and skip repeats** — PERFORMANCE — value 5 — effort M — risk med — category: lean context
  Why: cache reads are about 70% of all tokens, and every re-injected block rides in all later turns. If a hook emits the same lesson, status or task block on turn N+1, it is pure growth.
  Done when: a session transcript shows no injected block byte-identical to one already present in context. Injected bytes per session fall by a measured percentage on the replay corpus, and no Ward or done-gate message is ever suppressed (those are exempt).

- **Replace per-hook state tree reads with one prebuilt snapshot file** — PERFORMANCE — value 4 — effort M — risk low — category: I/O
  Why: the project holds about 2,400 task files, 2,800 research files and a 2.4 GB state. A hook that globs or loads any of that pays far more than the interpreter does. The drive and `sampo task` write a small `hookstate.json` (open task id, flags, grants, rules hash) atomically, and hooks read only that.
  Done when: strace shows hooks on the hot path opening ≤3 files and no directory scans. A stale snapshot is detected by a version stamp and falls back to the slow path, so there are no wrong allows.

- **Spool non-decision work instead of doing it inline** — PERFORMANCE — value 4 — effort S — risk low — category: async
  Why: ledger writes, friction counters and telemetry do not change the verdict, yet they run before the hook returns. Each hook appends one line to a spool file with `O_APPEND`, and a drainer processes it. Redact command text before spooling, so secrets never sit in a second file.
  Done when: PostToolUse p95 falls to just interpreter start plus one append, the drainer produces the same ledger as before, and a SIGKILL mid-run loses no ledger line (verified by a kill test).

- **Add a lazy-import lint with an import-time budget** — CLEAN — value 4 — effort S — risk low — category: startup
  Why: assumption: hook modules import the large `sampo.*` tree at the top. `python -X importtime` snapshots committed per hook let CI fail when a change adds an import to a hook's cold path.
  Done when: each hook has a recorded import-time ceiling in ms, a test fails when it is exceeded, and a deliberately added `import json, re, subprocess` at module top trips it.

- **Bench hooks under load, not just idle** — PERFORMANCE — value 4 — effort S — risk low — category: measurement
  Why: the pack's 22-lane and 100-agent scale makes idle p95 misleading. Add `bench_hooks.py --load N` that runs N busy lanes (cpu-bound) and reports p95 and p99 per hook.
  Done when: the bench prints a table at load 0, 8 and 32 and fails the gate on a configured p95 ceiling at load 8. The ceiling number is recorded in `sampo doctor`, which closes the open "what is the p95 budget" question.

- **Wild: Measure hook latency as the user feels it, from transcript timestamps** — OBSERVABILITY (FEATURE) — value 4 — effort M — risk low — category: real-traffic signal
  Why: wild. The gap between a tool_use line and its result line in real transcripts, minus the tool's own time, is hook cost on real traffic. It needs no synthetic set and gives a first binding number within a week.
  Done when: `sampo scorecard` shows weekly hook-added ms per tool call (p50/p95) from transcripts, and a two-tick breach files a task like the other direction measures.

- **Wild: Pareto-rank hooks by milliseconds per useful byte, and retire the losers** — FEATURE — value 4 — effort M — risk med — category: hook diet
  Why: wild. For each advisory hook, log ms spent, bytes injected, and whether a later turn used them (the session cited the lesson or acted on the nudge). Sample a 5% randomized withhold to estimate lift. Guard hooks are exempt.
  Done when: a monthly report ranks advisory hooks by value per ms and per token, and the bottom one is off by default. A withheld-arm test shows no regression in first-time-pass rate.

- **Wild: Shadow-race the new hook build against the old for a week before promoting** — FEATURE — value 3 — effort L — risk med — category: safe rollout
  Why: wild. A candidate hook (native binary, warm daemon) runs beside the live one on real events. Its output is logged and discarded, and it is promoted only if decisions match 100% and p95 beats the old build.
  Done when: `sampo hooks shadow start NAME` records match rate and latency for N events, and promotion refuses below 100% decision agreement, with at least one Ward-deny event in the sample.

- **Wild: Hook-free mode proven on a self-test session** — SECURITY — value 3 — effort M — risk low — category: guard canary
  Why: wild. Once the host handles the cheap checks, run a nightly scratch session that issues ten known-bad commands. A guard that slipped when a prefilter or cache changed shows up as an allowed command, not as a silence.
  Done when: the nightly canary fails loudly if any of the ten reaches execution, and runs after every change touching a hook, matcher or rule file.

Next question: What fraction of hook wall time on a typical session is interpreter start, module import, state I/O or logic? Every ranking above assumes the answer and the pack has no profile split.
Next question: Which hooks emit context the model never acts on, and does the replay corpus hold enough usage signal to tell?
