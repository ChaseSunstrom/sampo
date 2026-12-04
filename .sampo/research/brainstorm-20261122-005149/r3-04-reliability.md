# Brainstorm — lens: reliability

Reading the pack: the gap is a lead drowning in ~180k-context tool calls for chores, and the goal is a headless event-driven pipeline. Through **reliability**, the danger is that removing the lead removes the human backstop; so every idea must make the unattended path *provably* safe, cheap, and recoverable. Evidence: T-5719 (the "no tool calls" ask), the trunk-red test failure blocking closes (T-5718), "never block on the user, record with fm decide --kind costly," lease-take advisory collisions (T-5720), and the standing rule that only outward/protected/irreversible actions need the user.

Best-first ideas:

- **Build a "no-lead" conformance exam** — FIX — value 5 — effort M — risk med — category: reliability
  Why: the mission's whole point is the lead needing no tool calls, yet nothing proves the loop survives with the lead's calls forbidden. Evidence: T-5719. This turns the goal into a testable gate.
  Done when: a full task runs end-to-end with the lead's tool calls disabled; the suite passes, and it fails loudly on any chore that still pings the lead.

- **Collapse the lead's context into one compact handoff receipt** — FEATURE — value 5 — effort M — risk low — category: reliability
  Why: every chore re-reads ~180k context; a compact state token (task, tree-hash, open evidence, next) survives compaction and kills the re-read cost. Evidence: the gap text and the 81-of-485 re-ran-identical-test figure.
  Done when: a recovered lane resumes from the receipt alone with zero re-read of the lead's project block; a byte-cap test asserts the token stays under a fixed size.

- **Make every applying chore a two-phase commit with a content-hash precondition** — FIX — value 5 — effort M — risk low — category: security
  Why: once headless, an auto-apply with no lead to catch a bad diff is the biggest risk. The pack already wants `card undo` and lease-aware apply (C56, C63); extending it to the whole loop makes crashes and conflicts reversible.
  Done when: a mid-apply crash or a concurrent-lane write leaves the tree at the prior content hash; replaying the commit is idempotent (same bytes twice).

- **Add a dead-man's switch and per-lane circuit breaker** — FEATURE — value 5 — effort M — risk low — category: reliability
  Why: an unattended daemon that wedges on a usage limit or a stuck lane is worse than a lead. The pack wants blackstart, quarantine and graceful degradation, not a stall. Evidence: standing rule to wait out real limits, and T-5720 lease collisions.
  Done when: a killed lead session or a 3-strike block halts the pipeline cleanly with a full state snapshot and a one-line `sampo why`; a lane that fails three times is quarantined, not retried forever.

- **Self-heal trunk red: auto-bisect and name the culprit lane** — FIX — value 4 — effort M — risk low — category: reliability
  Why: trunk red (T-5718, T-5719) currently blocks closes and needs a human to spot which merge broke it. A headless pipeline must not stall on a red trunk.
  Done when: a red-trunk test auto-files a fix task, bisects to the offending lane, and re-runs when that lane closes; no manual `fm next` needed.

- **Make "already green at this tree" a free evidence source with tree-hash invalidation** — PERFORMANCE — value 4 — effort S — risk low — category: reliability
  Why: 81 of 485 evidence calls re-ran an identical test. Caching verdicts keyed by tree-hash + diff removes wasted work and, critically, prevents a stale "green" from being trusted after drift.
  Done when: a re-run at the same tree is recorded as evidence without re-executing; a tree-hash change invalidates the cached verdict (asserted by test).

- **Record the lead's current chore loop, then replay it as the pipeline spec and baseline** — FEATURE — value 4 — effort M — risk low — category: reliability
  Why: before deleting the lead, capture what it actually does as a replayable trace; this is both the spec and the hand-baseline to prove savings are measured, not claimed. Evidence: the recurring chores list in the gap.
  Done when: a recorded run replays against the headless pipeline with a per-chore turn/cost delta; the receipt shows measured saved turns.

- **Give every costly autonomous decision a 24h veto window, then default-ratify** — FEATURE — value 4 — effort S — risk low — category: security
  Why: the user allows "feel free to push to main" and "never block on the user," but only outward/protected/irreversible actions are truly user-only. A short veto window on irreversible calls (merge, ship, protected-core) reconciles autonomy with safety.
  Done when: an irreversible action waits a short configurable window, logs the decision with `fm decide --kind costly`, and proceeds if no veto lands; the final report lists every such call.

- **Taint-track card requests and redact before filing** — SECURITY — value 4 — effort S — risk low — category: security
  Why: C57 shows `pick()` writes task text unredacted to `requests.jsonl`; in a headless loop, untrusted builder/reviewer output flowing into requests is a real leak/hijack path.
  Done when: a card request containing a secret-pattern or attacker-chosen string is redacted before it touches the ledger; a canary test proves no raw secret lands in `requests.jsonl`.

- **Run a chaos day in a sandboxed clone with automatic recovery** — FEATURE — value 3 — effort L — risk med — category: reliability
  Why: the unattended path has never been hit by forced compaction, a killed session, or a usage-limit pause mid-run (the long-horizon tier plants these, but on trunk). A sandboxed clone exercises them without risk.
  Done when: a sandbox run survives injected faults (kill, forced compaction, limit pause) and resumes correctly with state intact; the report lists each recovered fault.

- **wild — Local-model dead-man's heartbeat: if Claude dies, JARVIS keeps the train alive** — FEATURE — value 4 — effort M — risk med — category: reliability
  Why: the free JARVIS local models already run brainstorms and bulk reads; making them the fallback that detects a stuck/Claude-dead lane and keeps the merge train moving removes a single point of failure the lead used to cover.
  Done when: with the Claude lead killed mid-run, the local heartbeat detects the stall, resumes the next independent chore on a local model, and files an exception when only the user can act.

- **wild — Provable idempotence: replay every applying chore twice and require identical bytes** — FIX — value 4 — effort M — risk low — category: reliability
  Why: the pack already asks to prove idempotence twice for cards; extending it to the whole pipeline guarantees the headless loop can be safely retried (crash, resume, N+1 speculation) without double-apply corruption.
  Done when: a nightly test replays each applying chore twice on a scratch copy and asserts byte-identical trees; any divergence files a task.

- **wild — A "no-lead" drill on a rotating lane, like a fire drill** — FEATURE — value 3 — effort S — risk low — category: reliability
  Why: a standing, recurring version of the conformance exam keeps the guarantee honest over time instead of a one-shot pass; it is the cheapest continuous proof the lead really is unnecessary.
  Done when: each generation randomly forbids the lead's tool calls on one live lane; the lane still lands, and a failure raises a red cell on the Board.

Next question: which irreversible actions does the user truly want the 24h veto on, and what is the acceptable max stall time before a veto-less default-ratify is considered "too long"?
Next question: what is the hard ceiling (tokens or wall-clock) on the compact handoff receipt such that a lane must be split or re-briefed instead of exceeding it?
