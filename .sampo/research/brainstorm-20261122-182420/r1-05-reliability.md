# Brainstorm — lens: reliability

- **Push the newest verified-green sha, not a fresh trunk HEAD** — FEATURE — value 5 — effort M — risk med — category: ship
  Why: no push to main for 2 days. Each ship re-judged ~20 commits for ~66 min, then waited on the suite slot, then hit its 2 h cap. Replaces: the ship's own prepare, hold and suite on HEAD. Instead, verify and land write a "green sha" ledger (sha, suite result, hook bench), and ship is a fast-forward push to the newest green sha that passes a cheap ancestry and secret check. Expected: done→pushed drops from hours or never to minutes. Proof: replay the last 3 days of trunk, compare the sha pushed against the newest green sha, and measure the lag.
  Done when: a push to main happens within 10 min of a verified-green sha with zero suite runs inside ship, and a red or unverified sha is never pushed in a fault-injected replay.

- **Replace lock files and the suite slot with one resource broker with priority inheritance** — FIX — value 5 — effort L — risk med — category: scheduling
  Why: a ship's full suite waited on a niced verify suite holding the single slot (priority inversion), and 264 merges sat unverified. Today many lock files, leases and slots each carry their own ad-hoc rules. Replaces them with one broker process granting typed resources (suite slot, land, CPU shares, disk) by priority and deadline. Holders are preemptible and checkpointed, and a waiter lends its priority to the holder. Proof: a replay of the 11-20 to 11-22 scenario shows the ship getting the slot within one suite duration.
  Done when: in a test with a low-priority holder and a high-priority waiter, the waiter is granted the slot within a bounded time and the holder resumes after.

- **Generate every prompt's output format and its parser from one schema** — FIX — value 5 — effort M — risk low — category: contracts
  Why: a reviewer parse bug lost every pilot verdict for hours because two prompts demanded contradictory formats, and the lead found it, not Sampo. Replaces hand-written CLOSING and _REVIEW_OUT prose paired with regex parsers. A schema registry renders the format instructions into the prompt and produces the parser, a repair pass and a "no verdict" reason code. Proof: contradictory formats become impossible by construction and are caught at import time.
  Done when: a test fails if any prompt's format text is not rendered from the registry, and the parser round-trips every recorded reviewer reply.

- **Replay recorded model replies through every parser in CI** — FEATURE — value 4 — effort S — risk low — category: testing
  Why: the pilot's "no JSON answer" bug stood for hours, and the pilotsig/lanepilot mismatch was a tool-output format bug no unit test exercised end to end. Keeps a corpus of real replies (reviewer, rival, builder report) and replays it through each parser on every change. Adds a live check: if the verdict-parse rate over the last hour drops below 95%, file a task and fall back to the previous prompt.
  Done when: reintroducing T-6028's double-header or the pilot JSON mismatch fails the replay suite, and a simulated parse-rate drop auto-files a task.

- **Reconcile desired state with level-triggered controllers instead of stage-by-stage pushes** — FEATURE — value 5 — effort L — risk high — category: architecture
  Why: 49 lanes wait for hand closes, 18 conflict resolves gave up, and reboots strand lanes. Each is an edge-triggered handoff that was dropped. Replaces imperative stages with declared goals ("T-X is closed and pushed") and idempotent controllers (land, verify, close, ship) that loop until observed state matches. Anything dropped gets retried on the next pass. Proof: kill any process at a random point and the lane still converges, with zero lead turns.
  Done when: a chaos test kills each controller mid-action over 100 seeds and every lane reaches closed with no manual command.

- **Run the pipeline state machines under deterministic simulation** — FEATURE — value 4 — effort L — risk low — category: testing
  Why: wild. Priority inversion, a 66 min re-judge loop and reboot strandings are interleaving bugs that 711 example tests did not find. Runs land, verify, ship and the broker in-process with a fake clock, fake models and injected kills, locks and disk-full, over thousands of seeds, FoundationDB-style. Replaces "we found out after 2 days without a push".
  Done when: the simulator reproduces the suite-slot inversion from a seed on the pre-fix code and passes 10,000 seeds on the fixed code.

- **Control concurrency with a congestion-control loop** — PERFORMANCE — value 4 — effort M — risk med — category: scheduling
  Why: the machine sat at 15.5/16 load all day with ~100 agents, test CPU was 69.5 CPU-s per lane, and fixes keep adding niceness hacks. Replaces fixed agent counts with AIMD: raise live lanes while the train time-to-land and hook latency hold, and halve on a latency breach or load above 15. Assumption: train wall time is a usable throughput signal.
  Done when: under an injected CPU hog, live lanes drop within one control interval, and land latency recovers without human action.

- **Give every stage a progress lease instead of a wall-clock cap** — FIX — value 4 — effort M — risk low — category: liveness
  Why: the hold had a 3600 s cap and the suite a 7200 s cap, so a stuck ship burned the full cap and still failed. Replaces fixed caps with a heartbeat of "units done" (commits judged, tests passed). A stage that makes no progress for N min is killed, and the cause is recorded, while a slow but progressing one is left alone.
  Done when: a stage that stops emitting progress is killed within N min, and a stage progressing slowly for 3 h is not.

- **Route model calls through a backend health breaker with automatic fallback** — FEATURE — value 4 — effort M — risk med — category: resilience
  Why: assumption: usage limits, rate limits and timeouts currently park lanes or stall reviews, and a LAN box with local models exists. Replaces per-call retry logic with a per-backend circuit breaker (error rate, latency, quota) that reroutes allowed work classes (bulk, review of low-risk lanes) to the local models and parks only the risky ones with a reason.
  Done when: with the Claude backend faked as failing, a low-risk lane still finishes through the local model, and a high-risk one parks with a legible reason.

- **Freeze feature lanes when a reliability SLO burns its error budget** — FEATURE — value 3 — effort S — risk low — category: governance
  Why: wild. Push lag, hand-close count and verify backlog get budgets. When one is blown (for example, no push for more than 6 h), the scheduler admits only lanes tagged as fixes for that SLO until the budget recovers. This stops the system from stacking 294 lanes a day onto a pipeline that cannot ship them.
  Done when: a simulated 7 h push gap blocks admission of non-reliability lanes and releases them after the next push.

- **Quorum-check the push decision with a second minimal implementation** — SECURITY — value 3 — effort M — risk med — category: safety
  Why: wild. The push gate is the one irreversible step, and it sits on top of a 197k-line system that has produced silent verdict loss. A tiny independent verifier (a few hundred lines, no shared imports) re-checks "sha is verified green, ancestry is clean, no credential paths touched". Any disagreement with the main gate halts the push and files a task.
  Done when: a seeded bug in the main gate that approves a red sha is caught by the verifier in a test, and the push is blocked.

- **Restore all lanes after a reboot from a supervisor, not a hand recovery** — FIX — value 4 — effort M — risk low — category: recovery
  Why: the reboot-recovery ask shows lanes and the land died and needed a person. Replaces `sampo recover` as a command with a supervisor (systemd user unit) that owns builder, land and verify processes, relaunches them from launch receipts, and reconciles the worktrees. The hourly tick drops to a backstop. Assumption: this is distinct from the listed blackstart idea because it moves ownership of process lifetime out of the lead session.
  Done when: after `kill -9` of every Sampo process and a simulated reboot, all lanes and the land resume within 5 min with no lead turn.

- **Keep a hot-standby read-only twin of the Board and ledgers for the user's phone** — FEATURE — value 2 — effort M — risk low — category: observability
  Why: wild. When the machine thrashes at 15.5/16 load, the Board and `sampo why` slow down exactly when needed. A tiny read-only mirror (snapshot every 30 s) answers "is it pushing, what's stuck" even when the main system is wedged, and pages on stale data.
  Done when: with the main Sampo processes frozen, the mirror still reports the last state and flags it stale within 2 min.

Next question: Which stage's failure has cost the most hours over the last 30 days, counted per cause (inversion, parse, conflict, reboot), so the controllers go to the top of the list?
Next question: What is the real recovery time per breakage class today, and which classes still need a person?
