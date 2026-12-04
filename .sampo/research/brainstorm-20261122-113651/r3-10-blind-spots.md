# Brainstorm — lens: blind spots

- **Contain every Sampo process in a disposable cgroup before mutation** — SECURITY — value 5 — effort M — risk med — category: safety
  Why: T-5899: a mocked pid reached `os.killpg` as 1 and killed the user's desktop 3x; a guarded helper alone cannot prove blast containment.
  Done when: a fault-injection test with pid=1 makes the kill helper no-op, and every sampo child is visible in a private cgroup disjoint from the user session.

- **Make natural-language grants signed, scoped, and revocable** — FEATURE — value 5 — effort M — risk med — category: control
  Why: T-5897: “set the self filed tasks to unlimited” mutates trigger budgets; assumption: the hard ceiling is the user’s word-grant, defaulting to 10% of plain Claude Code per task until set.
  Done when: the grant emits old value, scope, expiry/undo command, and a test restores the previous budget after undo.

- **Prove durable artifacts carry origin receipts** — FEATURE — value 5 — effort M — risk med — category: trust
  Why: T-5886 lets any agent write a card; T-5892 turned a probe file into a dropped user ask; provenance exists for cards but not for tasks, verdicts, closes, or receipts.
  Done when: `sampo doctor` fails if any card, task, verdict, close, or receipt lacks creator, harness, model, tree, and user/synthetic origin.

- **Classify every prompt at intake as user, probe, or model** — FIX — value 5 — effort S — risk low — category: intake
  Why: “Write scratch probe file a.txt” was filed as a user request by a headless probe; taint tracking cards misses raw prompts.
  Done when: a probe-origin prompt lands in a synthetic queue, not user budget, and the Board shows its origin badge.

- **Preflight every mutating verb with sentinel targets** — SECURITY — value 5 — effort M — risk med — category: safety
  Why: the same blind class as kill includes apply, merge, close, worktree delete, and cache clear, each of which can receive zero, 1, or wildcard targets.
  Done when: `sampo audit blast` simulates pid=1, empty scope, wildcard path, and self-restart for each verb and refuses every dangerous combination.

- **Make the project profile an executable allowlist for all harnesses** — FEATURE — value 5 — effort M — risk med — category: generality
  Why: the headless resolver should use the project’s test command, not a hard-coded one; every harness must obey the same commands.
  Done when: Claude Code, `sampo code`, and a mock harness all run the same profile command; out-of-allowlist commands return a machine patch or refusal.

- **Compute every Board and land count from the ledger** — CLEAN — value 5 — effort M — risk low — category: reporting
  Why: land summary miscounted 74 after a 7-lane train; dropped closes make stale counters; assumption: the top lead re-reads are report prose, not events.
  Done when: counters are pure queries over events; injecting one duplicate close changes only that query, and `sampo doctor` reports the mismatch.

- **Give tests a global-state tripwire for flags and caches** — FIX — value 5 — effort M — risk med — category: test health
  Why: SeedReview red because `claude_bench` was off; a shared cargo target flake parked 16 lanes; global state must be visible and restored.
  Done when: tests that mutate flags or shared caches are tagged, snapshot-restored, and a negative test proves a leak reds only that class.

- **Journal close before land can restart or apply** — FIX — value 5 — effort S — risk low — category: durability
  Why: land restarts dropped queued closes, leaving 60 merged lanes and 10 GB of worktrees.
  Done when: killing land between merge and close leaves a replayable journal; `sampo recover` closes them without user commands.

- **Predict lane disk pressure before launch** — PERFORMANCE — value 4 — effort S — risk low — category: resources
  Why: 65 GB of lane folders sat under a 91 GB cap while 5 GB free; disk care is reactive.
  Done when: a lane whose predicted cache plus safety margin exceeds free disk is parked with one line, and a canary refuses launch below margin.

- **Conform every harness to a capability manifest before exposing tools** — FEATURE — value 4 — effort M — risk low — category: discovery
  Why: T-5885: the MCP server existed but was not registered; local builders ran 0/120; capability visibility is per-harness.
  Done when: each harness reports its verbs, missing MCP registration fails a canary, and a new harness sees `card_find` without manual setup.

- **Mine repeated user-shell work, not only Sampo transcripts** — FEATURE — value 4 — effort M — risk med — category: demand
  Why: T-5887 mines Sampo repeats, but the user hand-ran `kith_tasks.sh` and produced mistaken/dropped asks; the next gap hides outside Sampo.
  Done when: `sampo card grow --shell` detects a repeated non-Sampo command sequence and files a card request with provenance, not a user task.

- **wild — File a synthetic canary ask every session** — FEATURE — value 4 — effort S — risk low — category: safety
  Why: agent-generated probes become user requests, as in the `a.txt` ask; a standing exam is needed.
  Done when: a marked probe prompt like “write scratch probe file canary.txt” is routed to the synthetic queue, never user budget, and appears with a provenance badge.

- **wild — Mint temporary policy coins from the user's words** — FEATURE — value 3 — effort M — risk med — category: control
  Why: T-5897 grants trigger budgets by words, but natural language should not silently become permanent policy.
  Done when: “set self filed tasks to unlimited” creates a 24h coin, auto-expires, and a test shows the prior budget returns unless explicitly sealed.

- **wild — Let a local model shadow every Claude chore with a typed failure receipt** — FEATURE — value 4 — effort M — risk med — category: local
  Why: local builders ran 0/120 and cards were unused; the gap is not “use local models” but knowing which chore each local model can pass.
  Done when: every Claude chore has a local shadow attempt; failures emit a missing-capability receipt that updates the licence board and escalation route.

Next question: Which user-word grants are currently mutating budgets, and what is the smallest signed-grant schema that makes every one reversible?
Next question: What is the minimal origin taxonomy (user, probe, model, card, shell) that every harness and hook must stamp at intake?
