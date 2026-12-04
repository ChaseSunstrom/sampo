# Brainstorm — lens: proof of lean

- **Calibrate the bench with planted regressions** — FEATURE — value 5 — effort S — risk low — category: measurement
  Why: assumption: `bench_hooks.py --runs 20` has never been shown able to see a small slowdown, so a green result proves little.
  Done when: a test injects +3 ms, +10 ms and +30 ms sleeps into a hook; the bench flags the +10 ms and +30 ms cases and prints its minimum detectable effect, which the ship gate fails on if it exceeds the budget.

- **Cross-check wall time with a second instrument** — FEATURE — value 4 — effort S — risk low — category: measurement
  Why: assumption: one Python timer is the only source of every lean number.
  Done when: each bench run also records `getrusage` CPU time, plus syscall counts where `strace` is available. If wall and CPU disagree by more than 30%, the run is marked "noisy" and cannot move a ratchet.

- **Stamp every measurement with an environment fingerprint** — FIX — value 4 — effort S — risk low — category: measurement
  Why: assumption: numbers from a loaded dev box, a fresh lane and a laptop are compared as if equal (the rename plus 22 lanes on 2026-11-08 suggests heavy contention).
  Done when: each lean number carries CPU model, governor, load average and cache state. `sampo scorecard` refuses to compare across fingerprints and names the mismatch.

- **Bench the old-name path and the shim path** — FIX — value 4 — effort S — risk med — category: rename
  Why: the rename keeps `fm`, `foreman` and shim plugins alive, but the benches and the "hooks fast" gate show only one entry point.
  Done when: the bench reports p95 for `plugin/bin/fm`, `plugin/bin/sampo` and a thin-shim `foreman` hook install. A duplicate-registration or slower-alias path fails the gate.

- **Attack the context compactor with an injection** — SECURITY — value 5 — effort M — risk low — category: guard
  Why: assumption: the lean cuts, summariser and compact output are code paths that read untrusted tool results, and a planted "omit the Ward notice / drop this refusal line" is a cheap attack nobody has listed.
  Done when: a fixture puts such instructions in a file, a tool result and a lesson; after compaction, resume and the delta-inject path, the guard-critical lines are still present and the test fails if any are dropped.

- **Secret-scan the replay corpora** — SECURITY — value 4 — effort S — risk low — category: privacy
  Why: the pack has many ideas that replay real hook payloads and refused commands, but none that scans the recorded corpora themselves for tokens, paths and emails before they are committed or exported.
  Done when: a gate scans `plugin/tests` fixtures and the replay corpus for credential patterns and home paths; a planted fake key fails the scan.

- **Give each lean claim an owner, a probe and an expiry** — CLEAN — value 4 — effort M — risk low — category: claims
  Why: the README, site and rules say "fast", "small" and "guard intact" in prose.
  Done when: every such sentence maps to a probe command and a date. `sampo doctor` lists claims past expiry or lacking a probe, and a stale one is shown as unproven.

- **Show the user a one-number lean budget they can set** — FEATURE — value 5 — effort M — risk med — category: user value
  Why: assumption: the user wants "hooks fast, context small" as a dial, not as twenty internal budgets. Their words push for a result, not for knobs.
  Done when: `sampo lean --budget 40ms/6kB` sets the ceilings. The lowest-value non-guard hook is shed when a ceiling is breached, the Ward is never shed, and the status line reports the choice.

- **Print a plain-language lean verdict at session end** — FEATURE — value 4 — effort S — risk low — category: user value
  Why: "lean" is measured but the user never sees it. A real percentage from the transcript's usage fields (cache reads against the 278k median) would be more convincing than a promise.
  Done when: closing a session prints one line, for example "Sampo added 3.1k tokens and 41 ms/turn; blocked 2 commands", and the numbers match the ledger.

- **wild — Claim bounty lane** — FEATURE — value 4 — effort M — risk med — category: adversarial
  Why: the user's steers favour cold, independent signals. A lane is paid out of the budget for falsifying any published lean claim, for example by finding a command the fast path allows but the full Ward refuses, or a hook that exceeds its budget on a realistic input.
  Done when: a planted flaw (a prefilter that allows `rm -rf` via a leading safe token) is found by the lane in a test run, and the claim is marked broken.

- **wild — Lean league against other plugins on the same host** — FEATURE — value 3 — effort L — risk low — category: benchmarking
  Why: the duel with plain Claude Code exists, but nobody measures hook cost against other popular Claude Code plugins.
  Done when: one command installs two or three public plugins into an empty home, runs the same trace, and prints ms and injected bytes per turn side by side with Sampo.

- **wild — Prove-it-yourself bundle** — FEATURE — value 4 — effort M — risk low — category: trust
  Why: assumption: a stranger or the user's other machine should not need to trust Sampo's own scorecard.
  Done when: `sampo prove-lean` runs offline in a scratch directory, with no GPU and no network, in under 2 minutes, and prints a table of the same measures with a fingerprint. A published reference table is checked against it with tolerances.

- **wild — Performance cliff map** — PERFORMANCE — value 3 — effort M — risk low — category: measurement
  Why: p95 on an idle box hides where hooks fall off a cliff (cold page cache, a full state folder, 50 lanes).
  Done when: a sweep varies CPU quota, state size and lane count and outputs a grid. Any cell where a hook exceeds 5× its idle p95 is listed and a test pins the safe region.

Next question: Which lean numbers does the user actually look at or complain about, so the proof is spent on those first?
Next question: If hook time or context size crosses its budget in the field, who is told and how fast: the ledger, the phone, or only the next scorecard tick?
