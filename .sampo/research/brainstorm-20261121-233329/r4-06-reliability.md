# Brainstorm — lens: reliability

- **Add a global cards circuit breaker** — FEATURE — value 4 — effort M — risk low — category: safety net
  Why: assumption: per-card quarantine exists, but a bad runtime change (jail, scratch copy, apply path) hits every card at once. No design in the list trips all applying cards together.
  Done when: simulating 3 applied calls reverted or followed by red trunk inside 1 hour flips applying cards to fact-only and prints one line in `sampo doctor`. A cooldown or explicit `sampo card breaker reset` re-arms it.

- **Run every stored card against each plugin upgrade** — FIX — value 4 — effort M — risk low — category: compatibility
  Why: the 36 authored cards live in `state/callcards/cards`, outside `plugin/tests`. A change to `callcards.py` or the card.json schema could silently break them. Adding hundreds more cards makes this worse. Add a `card_api` version field too.
  Done when: `sampo card test --all-stores` runs built-in and authored cards after an install or upgrade. A deliberately incompatible schema bump fails it, naming the broken cards.

- **Make the card admission gate run the repo's cheap doc and cap checks** — CLEAN — value 4 — effort S — risk low — category: gate hygiene
  Why: trunk went red in test_docs (skill listing 2699/2600 chars, MASTER.md missing module names, index lines over 160 characters). A crap ton more cards will hit these caps first.
  Done when: `sampo card author` and `grow` refuse a draft whose addition breaks a docs cap, and say which cap and by how much.

- **Make `sampo card grow --drain` crash-resumable** — FIX — value 4 — effort M — risk med — category: long jobs
  Why: 92 card requests are waiting, and a long unattended drain will meet usage waits, killed sessions and reboots. Half-admitted cards are the failure to prevent.
  Done when: `kill -9` at a random point in a 10-request drain, then rerunning, finishes with every request either admitted or recorded as failed. No partial card directory remains, and no request is processed twice.

- **Bound the card scratch area and reap orphans** — FIX — value 3 — effort S — risk low — category: resources
  Why: assumption: calls copy in-scope files to scratch, and this machine's state and children directories sit under `/run/user/1000` (tmpfs). Timeouts and crashes may leave processes and copies behind, and a full tmpfs breaks everything.
  Done when: a call killed by timeout leaves no child process (process-group kill) and no scratch directory after the next call. A disk-quota test returns a typed `environment` result instead of crashing.

- **Add a global card-run semaphore with fair CPU quotas** — PERFORMANCE — value 4 — effort M — risk low — category: load
  Why: CPU complaints (sampo-ui at half a core, a 438-core peak on 16 cores) show concurrent sessions and lanes already oversubscribe the box. Mass card use multiplies the load, and model cards add engine contention.
  Done when: with 8 concurrent card calls on a 4-core limit, at most N run at once, the rest queue FIFO with a typed `queued` wait, and total CPU stays under the cap.

- **Detect cycles and depth in chain cards** — FIX — value 3 — effort S — risk low — category: correctness
  Why: chain kinds compose cards, and the ideas above add composition and "chain from existing cards". A chain that names itself, or a long chain, has no stated bound.
  Done when: a card chain A→B→A is rejected at admission with the cycle named. Depth above a set limit returns `bad_input` at call time.

- **Flake-gate model cards with an N-run pass floor** — FEATURE — value 4 — effort M — risk low — category: model reliability
  Why: assumption: a local model's tests.json passes once and the card is admitted, but sampling variance means it may pass 6 of 10 times. Model cards are the ones local models depend on.
  Done when: admission runs each model card's tests 5 times at the production temperature. It records the pass rate on the card and refuses anything under 4/5. The Board shows the rate.

- **Supervise the `sampo mcp` card tools** — FEATURE — value 4 — effort M — risk med — category: surface health
  Why: the plan puts cards behind `sampo mcp`. A crashed or hung MCP server silently removes cards from a Claude session, so the use-rate scoreboard would read zero with no cause.
  Done when: session start asserts the expected tool list from a registered contract. A killed server restarts, and the session logs a `cards unavailable` event the doctor reports.

- **Clean-room install test: fresh clone, empty state** — FIX — value 4 — effort M — risk low — category: portability
  Why: authored cards and many tests may depend on state that exists on this one machine. The standing rule says Sampo works anywhere, and the clean-room check on other machines is lacking.
  Done when: a nightly or CI job clones the repo into an empty dir with an empty state folder, then runs `sampo card list`, `test`, and one `call` per built-in kind. It fails if any of them read `~/.sampo` or the old state.

- **Wild: Let a card heal its own generator when the repo drifts** — FEATURE — value 3 — effort L — risk high — category: self-repair
  Why: wild. When a checker fails because a file was renamed or a verb moved, a model card proposes a patch to the card's own generator. It runs through the confined test runner, and the diff is offered on a lane for review, never applied silently.
  Done when: a seeded rename breaks `py-outline`, and the healer produces a passing patch for it as a reviewable diff on a lane.

- **Wild: Keep a black-box flight recorder for card sessions** — FEATURE — value 3 — effort M — risk low — category: forensics
  Why: wild. A ring buffer holds the last 50 calls with inputs, hashes, jail state and engine health, and dumps itself into any task that goes red, so a failure can be replayed with no reproduction work.
  Done when: forcing a failing apply attaches a replay bundle to the task, and `sampo card replay BUNDLE` reproduces the same typed result offline.

- **Wild: Add a dead-man's switch for the whole card programme** — FEATURE — value 3 — effort S — risk low — category: adoption watchdog
  Why: wild. The user's core worry is "exists ≠ used", and with no `calls.jsonl` today the failure is silent. A weekly check files a task when sessions ran N turns and recorded zero card calls, naming the likeliest broken link (MCP down, brief missing cards, ranker empty).
  Done when: a simulated week with sessions and no ledger rows files one task naming the suspected link, and clears itself once a call lands.

Next question: What is the failure budget per card kind, such as acceptable false-pass, revert and timeout rates, below which a card must be demoted, and who sets it?
Next question: When two sessions or a session and a lane share one local engine, what degrades first and does the user see it before a card call gives a wrong answer?
