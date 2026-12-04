# Brainstorm — lens: reliability

Reading the pack through a reliability lens, the core problem is clear: making the lead do zero tool calls means every failure mode that used to be caught and corrected by a human turn now has to be caught by an automated circuit breaker. The current evidence (trunk-red blocking closes, lease advisory gaps, guard false-denies, 81/485 re-run evidence, 101.6 Mtok waste) shows the automation layers are young and brittle.

- **Kill-switch with full state snapshot and rollback** (SECURITY) — value 5 — effort M — risk low — category: reliability
  Why: "everything automated end to end" with zero human intervention means a runaway lane, a poisoned card, or a hallucinated merge can propagate unchecked through the entire pipeline. The pack shows T-5718 (trunk-red) and lease advisory gaps (T-5720) as the kinds of silent failures that compound. No kill-switch exists.
  Done when: `sampo kill --reason` halts all lanes, snapshots state, reverts unlanded changes, and the lead sees one line; a test verifies a planted bad-lane is stopped within 2s with no trunk mutation.

- **Per-lane circuit breaker with automatic quarantine** (FIX) — value 5 — effort M — risk low — category: reliability
  Why: The pack shows 39 of 100+ recovered lanes, a 3-failure session limit already exists but only at session level, and the "3-strike block" mentioned in the gap is not implemented per-lane. A lane that fails review twice should be quarantined, not retried. T-0831 (salvage partial results) is deferred but the quarantine trigger isn't wired.
  Done when: A lane failing review 3x is auto-quarantined, its task moved to a "needs human" sheet, and no further builder spawns for that task; test: inject 3 consecutive review failures, verify lane stops and task is flagged.

- **Evidence cache with tree-hash invalidation** (PERFORMANCE) — value 4 — effort S — risk low — category: reliability
  Why: 81 of 485 evidence calls re-ran an identical test (T-5686). Worse, if a cache goes stale, an agent accepts a lane on stale green evidence. The current "already run green at the same tree" check is fragile. Tree-hash invalidation is the only safe cache key.
  Done when: Evidence is cached keyed on (command, tree_hash, file_list_hash); a test verifies that changing one scoped file invalidates the cache and forces re-run, while an unrelated change doesn't.

- **Lease take with mandatory conflict resolution, not advisory** (FIX) — value 5 — effort M — risk med — category: reliability
  Why: T-5720 explicitly shows "a hold by the same parent session for another task as advisory, like lane pre-claims" — this is a data race. Two builders can write the same file. The current advisory model means silent overwrites. The pack also shows T-1217 (docked pane background #262626) as evidence that parallel surface interactions produce visible corruption.
  Done when: Lease take either acquires exclusive hold or fails with the holder named; no "advisory" path exists for file-level leases; test: two lanes lease the same file, second fails with holder ID.

- **Guard denial with appeal path and false-deny tracking** (FEATURE) — value 4 — effort M — risk low — category: reliability
  Why: The pack lists "measure the guard's false-deny rate and give each denial an appeal path" as an existing idea, but the evidence (T-5074, T-5076) shows the guard's read-mark and budget-timer logic is complex and prone to false positives. With zero human intervention, a false denial can stall the entire pipeline indefinitely.
  Done when: Every guard denial logs a structured reason; a `sampo why <denial_id>` command prints the offending rule and a one-line fix; false-denies are tracked on the Board as a metric; test: 50 guard checks, 0 false-denies in the suite, and a planted edge case produces a deniable-with-reason response.

- **Post-apply smoke check with auto-revert on regression** (FIX) — value 5 — effort M — risk med — category: reliability
  Why: The pack shows T-5718 (trunk-red) as a real failure where a test blocked closes. If every card apply and every lane accept runs a bounded smoke check (the changed modules' tests, not the full suite) and auto-reverts on regression, trunk-red becomes impossible. The "two-phase commit with content-hash precondition" idea exists but the smoke-check trigger isn't wired.
  Done when: Every apply (card or lane accept) runs the changed-file tests; on failure, the change is reverted and the task is flagged; test: apply a change that breaks a test, verify auto-revert within 5s and task flagged.

- **Idempotence proof for every applying card** (WILD) — value 4 — effort M — risk med — category: reliability
  Why: If a card apply is interrupted mid-write (crash, usage limit, guard denial), the repo is left in a partial state. The pack shows T-1287 (run.py fails a named module that -k matches nothing) as a class of subtle state inconsistency. If every applying card is idempotent (calling twice produces the same result), recovery is trivial.
  Done when: Every applying card has an idempotence test in its tests.json: call twice on the same input, verify identical output and no side effects; `sampo card doctor` fails any card without this test.

- **Black-box flight recorder for unattended runs** (WILD) — value 4 — effort L — risk low — category: reliability
  Why: With zero human intervention, when something goes wrong there's no transcript of what the pipeline did. The pack shows the lead "spends most turns on reading builder reports, prepping and launching reviewers" — those turns are being replaced by automated agents, but their decisions aren't logged. A flight recorder (every decision, every model call, every file mutation with timestamps) is the only way to debug a post-mortem.
  Done when: Every unattended run produces a `flight.log` with timestamped entries for each decision (lane spawn, review verdict, accept, land, close, fix-round trigger); `sampo replay <flight_id>` re-prints the sequence; test: run a 5-task queue headless, verify flight.log has ≥15 timestamped entries.

- **Chaos-day injection with automatic recovery** (WILD) — value 5 — effort L — risk med — category: reliability
  Why: The pack shows T-0798 (recovery: transcript repair, blackstart, crash-loop quarantine, replay) as deferred. With full automation, the only way to prove recovery works is to test it. A scheduled "chaos day" injects faults mid-run (kill a session, corrupt a state file, force a usage-limit pause, plant a misleading test) and verifies the pipeline recovers or halts cleanly.
  Done when: `sampo chaos --duration 30m` injects 5 fault types at random intervals; a post-run report shows recovery for each fault type; a test verifies that a killed session's lane is quarantined within 30s and the pipeline continues.

- **State-folder integrity check at every session start** (SECURITY) — value 4 — effort S — risk low — category: reliability
  Why: The pack shows "scan the state folder for secrets and untrusted text" as an existing concern, but with zero human intervention, a corrupted or tampered state folder can poison the entire run. The state folder (`.sampo/state/`) holds task queues, lane states, and decision logs. A hash-chain integrity check catches tampering.
  Done when: `sampo doctor` verifies a hash-chain over the state folder; a corrupted file produces a specific error naming the file and the last valid hash; test: flip a byte in a state file, verify doctor catches it and names the file.

- **Budget-exhaustion graceful degradation, not stall** (PERFORMANCE) — value 4 — effort M — risk low — category: reliability
  Why: The pack shows "wait out real usage limits and resume where stopped" as a standing rule, but with zero human intervention, "waiting" means the pipeline stalls. If a usage limit is hit, the pipeline should degrade (pause new spawns, continue finishing current lanes, save state, resume on next session) rather than silently stall.
  Done when: On usage-limit hit, the pipeline pauses new spawns within 5s, continues to finish running lanes, saves a resume state, and prints one line "budget limit, resumed <state>"; test: set a 1-token budget, verify graceful pause and resume file.

- **Trunk-red bisect with automatic culprit naming** (FIX) — value 5 — effort M — risk low — category: reliability
  Why: T-5718 shows trunk-red blocking closes. The pack lists "bisect red trunk automatically and name the culprit lane" as an existing idea. With zero human intervention, when trunk goes red, the pipeline must auto-bisect the merge train, identify the offending lane, quarantine it, and re-land the rest.
  Done when: On trunk-red, the pipeline auto-bisects the last N merges, names the culprit lane, quarantines it, and re-lands the remaining lanes; test: plant a breaking merge, verify bisect identifies it within 3 merges and the other lanes land.

- **Dead-man's switch: if the lead session dies, the pipeline halts cleanly** (WILD) — value 4 — effort M — risk low — category: reliability
  Why: The entire premise is "the lead needs no tool calls." If the lead session crashes or is killed, the automated pipeline is now running with no supervising intelligence. A dead-man's switch (heartbeat from the lead session; if no heartbeat for 60s, all lanes halt, state is saved, and a recovery file is written) prevents an orphaned pipeline from making irreversible decisions.
  Done when: The lead session sends a heartbeat every 30s; if no heartbeat for 90s, all lanes halt within 10s, state is saved, and a `recovery.md` is written with the last known good state; test: kill the lead session, verify all lanes halt within 10s and recovery.md exists.

Next question: what is the maximum acceptable duration of a single automated decision cycle (from event to action) before the pipeline should flag itself as "stuck" and halt?
Next question: which of the existing deferred tasks (T-0798 recovery, T-0831 salvage, T-0799 one-offs) should be pulled forward as prerequisites for the zero-tool-call pipeline, and what is their critical path?
