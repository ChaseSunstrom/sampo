# Brainstorm — lens: reliability

- **Run the pipeline from a pinned stable channel, apart from trunk** — FEATURE — value 5 — effort L — risk med — category: control plane
  Why: lanes edit the pilot, auditrun, ship and the hooks while those same pieces run the pipeline. One parser bug lost every pilot verdict for hours, and a ship runs from the trunk it is judging. Replaces: one shared tree for the orchestrator and the code under change. The orchestrator would run from a released snapshot that is promoted only after the ring soak below.
  Done when: a lane that deliberately breaks `auditrun.parse` on trunk leaves the running pilot's verdicts intact, and the stable snapshot only advances through promotion.

- **Soak control-plane changes in a shadow ring before they bind** — FEATURE — value 5 — effort M — risk low — category: control plane
  Why: the contradictory reviewer formats went live at once and the lead found them, not Sampo. A candidate pilot, parser or gate would run in shadow on live traffic. Promotion needs N lanes with zero unexplained verdict differences against the stable version.
  Done when: a seeded bad parser is caught as a "no verdict" rate divergence before promotion, with no lane affected.

- **Run a synthetic heartbeat lane through the whole pipeline every 15 minutes** — FEATURE — value 5 — effort M — risk low — category: liveness
  Why: the 2-day push stall and the unverified-merge backlog were found by people. A no-op lane that goes brief → build → review → accept → land → verify → ship (to a scratch remote) gives per-stage latency and a page on breach. This is a continuous end-to-end transaction, not a unit canary.
  Done when: freezing any stage makes a stage-named breach appear within 20 minutes, and the heartbeat's done→pushed time is a Board number.

- **Propagate an end-to-end deadline with each task and degrade by plan** — FEATURE — value 4 — effort M — risk med — category: latency control
  Why: the caps today are per-stage and blind to each other (hold 3600 s, suite 7200 s). They stacked to a 66 min re-judge, then a suite wait, then a cap hit. Each task would carry a budget, and stages would choose a cheaper path as slack shrinks, such as dropping an optional lens or taking the memoized self-gate. Replaces: independent timeouts.
  Done when: a task with an artificially tight deadline lands via the declared degraded path, and the receipt names what was skipped.

- **Join every gate refusal to its eventual outcome and demote gates that cry wolf** — FEATURE — value 4 — effort M — risk med — category: gates
  Why: ~49 hand closes followed refusals for missing audit lines or a bare docs-impact file. Plan gates refuse wording ("publish", "merge"). Treat each gate as a classifier. Log refusal → what happened next (override, hand close, later green). A gate whose refusals are mostly overridden falls to advisory automatically, except Ward guards, which are exempt.
  Done when: the Board shows precision per gate and a seeded noisy gate is demoted within one week of traffic, with a ledger entry.

- **Move advisory hooks off the tool-call path onto an async consumer** — PERFORMANCE — value 4 — effort L — risk med — category: hooks
  Why: hooks run on every tool call, the push hold re-benches them for minutes, and a state walk covers 3,500 files. Split a tiny synchronous safety guard (fail closed) from advisory work that consumes a tool-event stream and writes notes. An advisory crash can then never block a tool call.
  Done when: killing the advisory consumer leaves tool-call p95 latency unchanged, and the hook bench gates only the guard.

- **Hedge tail-latency children** — PERFORMANCE — value 3 — effort M — risk low — category: tail latency
  Why: the median is 67.5 min from builder done to landed, but the pain is the tail (hung reviewers, resolvers that give up 18 times a day). Launch a hedge (a local model or a second attempt) only after a stage passes its p95 and take the first valid result. This applies to ~5% of runs, so the cost stays small.
  Done when: p99 review time falls at least 40% in a replay and the hedge's added tokens stay under 3% of total.

- **Put a fleet-wide retry budget on every retry loop** — FIX — value 4 — effort S — risk low — category: amplification
  Why: ~100 agents, two-try resolvers, plan-gate re-plans and fix rounds all retry independently. Retries spike under load, and the machine already sits at 15.5/16. A token bucket per stage, refilled by successes, turns a retry storm into a parked item with a typed reason.
  Done when: an injected 50% failure rate shows bounded retries per hour, with surplus items parked and named.

- **Cache review verdicts by diff hash, lens and prompt version** — PERFORMANCE — value 3 — effort S — risk low — category: determinism
  Why: review rounds are 1.64 per lane. Re-reviewing an unchanged diff, or one a rebase did not alter, spends tokens and can flip the answer. A content-addressed verdict makes re-review idempotent. A prompt-version bump invalidates it.
  Done when: re-running pilot on an unchanged tip makes zero model calls and returns the identical verdict.

- **Version every on-disk and child-protocol format with an N-1 read contract** — CLEAN — value 4 — effort M — risk low — category: compatibility
  Why: lanes in flight run older code than trunk, and ledger, brief, PLANS and report formats evolve under them (parser contradiction, pins that went red after T-5974). Each format carries a version, and the writer must emit one that the previous reader accepts. A CI check replays last week's real files through the current reader.
  Done when: a format change that breaks the N-1 reader is red in CI, and last week's artifacts all parse.

- **Wild — Add an independent watchdog in a different language with no shared code** — SECURITY — value 4 — effort S — risk low — category: N-version
  Why: assumption: a 200-line shell or Go watchdog with its own vital-signs checks (push age, land-lock age, parser no-verdict rate, free disk) survives bugs in the 197k-line Python. Its only powers are to page, to freeze new launches, and to pin the stable channel.
  Done when: with the Python pipeline killed, the watchdog still raises an alert within 10 minutes and freezes launches.

- **Wild — Drill a nightly restore of the whole pipeline onto the LAN box** — FEATURE — value 4 — effort M — risk low — category: disaster recovery
  Why: the pack shows hand `sampo recover` after reboots, tight disk (~20 GB), and single-machine state, with no evidence that a restore works (assumption). A nightly job rebuilds state from backup elsewhere and lands a heartbeat lane there.
  Done when: the drill's last pass is under 24 h old on the Board, and a deliberately corrupted backup fails it loudly.

- **Wild — Index incidents and have a reviewer ask "which past incident does this recreate?"** — FEATURE — value 3 — effort M — risk low — category: institutional memory
  Why: the same classes recur (priority inversion, fail-open fallbacks, prompt/parser mismatch, unexpanded `~`). The lessons exist, but nothing retrieves them at review time. For control-plane lanes, a reviewer lens receives the three nearest past incidents by diff signature.
  Done when: replaying the T-6028 diff surfaces the T-6011 incident as a top-3 match.

- **Wild — Run a monthly pipeline-removal drill** — CLEAN — value 3 — effort S — risk med — category: simplicity
  Why: the cards show 32 calls ever across 123 cards, and every stage adds a failure mode. Each month, one non-Ward stage is switched off for a week. If first-pass rate, red rate and push lag do not worsen, it stays removed.
  Done when: the drill produces a keep-or-delete decision with before and after numbers for the stage.

Next question: which failures in the last 30 days were detected by Sampo itself rather than by the user or lead, and what would the heartbeat lane have needed to catch the rest?
Next question: what is the maximum tolerable push age and unverified-merge age, so the watchdog and deadlines have numbers to enforce?
