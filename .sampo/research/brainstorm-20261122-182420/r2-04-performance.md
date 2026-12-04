# Brainstorm — lens: performance

- **Key test results by traced dependency closure, not tree hash** — PERFORMANCE — value 5 — effort M — risk med — category: test CPU
  Why: Replaces tree-hash evidence reuse. The same tests run in the lane, the land gate, verify and ship, and each run sees a different tree, so tree-hash keys miss. Today's 69.5 CPU-s per landed lane is mostly that duplication. A sys.addaudithook trace of each test's imports and file opens gives a closure hash that survives unrelated merges. Measured by the per-origin CPU meter.
  Done when: a seeded edit to one module reruns exactly the tests whose closure includes it, and a 7-day replay shows ≤20 CPU-s per landed lane.

- **Certify the push by a rotating slice window, with predicted-fail ordering** — PERFORMANCE — value 5 — effort M — risk med — category: ship latency
  Why: Replaces "full suite before every push behind one machine slot", which caused 2 days with no push. Each train runs impacted tests first, ordered by a learned fail predictor with abort at first red, plus 1/K of the rest. Main follows the newest sha whose every test has passed within the last K trains. Evidence: 66 min of hold plus a 2 h cap per ship.
  Done when: replaying 30 days of red merges shows ≥95% caught within 3 trains, and push lag is under 15 min.

- **Replace the wall-clock hook bench with an instruction-count bench** — PERFORMANCE — value 4 — effort M — risk low — category: gates
  Why: The minutes-long bench is wall-clock, so at 15.5/16 load it is noisy, needs re-judging, and queues behind other work. Counting instructions (perf stat) or bytecode calls is load-independent and runs in seconds at any load. Assumption: perf counters are available under the hardened kernel, otherwise sys.monitoring call counts.
  Done when: the same commit scores within 1% at idle and at load 16, and the bench takes <20 s.

- **Compose trains by graph-coloring touched-symbol sets** — PERFORMANCE — value 4 — effort M — risk low — category: land
  Why: Replaces FIFO batching of about 3.8 lanes per train. The resolver gave up 18 times today, and every conflict stalls its whole batch. Pack mutually disjoint lanes together and give overlapping lanes their own serial trains.
  Done when: replay of the day's 294 lanes yields ≤2 resolver give-ups and a lower median done→landed.

- **Evict stale tool results in cache-aligned blocks** — PERFORMANCE — value 5 — effort M — risk med — category: tokens
  Why: Lead cache reads are 180k per turn × 4,686 turns, and the builder averages 778k per lane. Most of that is old, already-acted-on tool output. Clearing it every N turns, at a deliberate cache-rewrite point, shrinks every later read. Different from output dieting, which only trims what enters the context. Measured in tokens per landed lane.
  Done when: builder tokens per lane drop ≥35% with first-pass rate unchanged.

- **Hedge stragglers at p90** — PERFORMANCE — value 3 — effort S — risk low — category: tail latency
  Why: Median done→landed is 67.5 min, so the tail is driven by a few stalled reviewers, builders and resolvers. Launch a duplicate (local model or cheaper tier) when a child passes its p90 runtime, take the first valid verdict and kill the other. Costs about 10% more calls.
  Done when: p95 stage time falls ≥30% in a 3-day A/B at <10% added spend.

- **Rank tests by fail-yield per CPU-second and demote the dead weight** — CLEAN — value 4 — effort M — risk med — category: test suite
  Why: 711 test files run on every gate. Tests that have never failed in thousands of runs, and whose lines a faster test also covers, move to a nightly tier. The suite becomes a portfolio rather than a pile.
  Done when: the gate tier is ≥40% cheaper and a 30-day mutation replay loses <2% detection.

- **Fix rounds run in a cold fixer, not a resumed builder** — PERFORMANCE — value 4 — effort S — risk low — category: review
  Why: Resuming a builder re-reads its whole transcript, and the cache has often expired by then. A fresh child needs only the findings, the diff hunks and the touched files. This is a design choice for T-5707 (the headless fix round in flight), which the pack doesn't show deciding it.
  Done when: fix-round tokens fall ≥60% at the same re-review pass rate.

- **Serve every CLI verb from one resident daemon** — PERFORMANCE — value 3 — effort M — risk med — category: startup
  Why: Prior ideas daemonize the guard only. `sampo task`, `lane` and `check` are invoked hundreds of times a day and each re-imports 229 modules; the state walk touches 3,500 files. A thin client over a unix socket would serve them from memory. Assumption: import cost is a few hundred ms.
  Done when: `sampo task show` p50 is <30 ms, with identical output.

- **Replace trains with a rolling candidate tree certified incrementally** — FEATURE — value 4 — effort L — risk high — category: land
  Why: Combines the closure memo with the dry-merge idea. Each accept appends to a candidate tree and tests only the increment, so "departure" is a ref move. This removes the per-batch compile smoke and bench fixed cost.
  Done when: median accept→trunk is <10 min at the same red-merge rate.

- **Wild: build a pipeline wind tunnel** — FEATURE — value 4 — effort M — risk low — category: simulation
  Why: Wild. A discrete-event simulator is fed the real arrivals, touched files and stage service times from the ledgers. It predicts done→landed for a candidate architecture before anyone builds it, which kills weak ideas among the hundreds listed.
  Done when: it reproduces today's 67.5 min median within 10% and ranks two candidate designs.

- **Wild: run lane worlds as RAM overlays** — PERFORMANCE — value 3 — effort M — risk med — category: I/O
  Why: Wild. A shared read-only base (repo plus prebuilt bytecode) with a per-lane tmpfs upper layer would give millisecond lane start, no fsync and no disk growth against ~20 GB free. Assumption: there is spare RAM.
  Done when: lane creation is <200 ms and disk growth per lane is ~0.

- **Wild: ping the cache so the lead's prefix stays warm** — PERFORMANCE — value 3 — effort S — risk low — category: cache
  Why: Wild. A cheap ping just before the cache TTL expires costs about 10% of a read, whereas rewriting 180k tokens after a quiet gap costs about 125%. Assumption: gaps over 5 min are common between polls.
  Done when: the share of cache-miss lead turns drops below 5%, with net cost down.

Next question: what share of the 1.5M tokens per lane is cache read versus fresh input versus output, by role, so the eviction and warmth ideas can be sized?
Next question: what do the closure hashes say about the biggest shared modules (cli.py), and would they invalidate nearly every test?
