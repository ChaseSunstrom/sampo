# Brainstorm — lens: reliability

- **Prove zero-touch with a replay conformance suite** — FIX — value 5 — effort L — risk med — category: reliability
  Why: The whole mission is "the lead needs no tool calls," but there is no test that forbids them. T-5719 is the user asking exactly this, and "What already exists" shows only pieces (sampo run, lane pilot). Nothing asserts the end state.
  Done when: a suite runs N recorded task types end-to-end with the lead's tool surface disabled, and fails if any chore (plan, review, fix, accept, close, trunk-red) would have required a lead call.

- **Give every applying action a two-phase commit + content-hash precondition** — SECURITY — value 5 — effort M — risk med — category: correctness
  Why: "Make apply atomic and crash-safe" is on the prior list but not built. Headless apply with `sampo card undo` (user's own ask) only helps if apply never half-writes; a hash precondition is what makes undo and replay both safe.
  Done when: a kill-between-write-and-commit test leaves the tree byte-identical to pre-apply, and a second apply is a no-op (idempotence proven by calling twice).

- **Add a dead-man's switch and per-lane circuit breaker** — FIX — value 5 — effort M — risk med — category: reliability
  Why: The mission wants "never idle" plus crash-safety, but a resident lead/daemon has no defined behaviour when it dies mid-lane. T-5064 shows real CI red (shared-temp hang, guard script-read) that unattended runs will hit and currently stall.
  Done when: killing the orchestrator mid-lane halts cleanly (no partial land), a lane exceeding its turn/budget cap is quarantined, and `sampo doctor` names both states.

- **Crash-resumable `sampo card grow --drain` and blackstart for the whole loop** — FIX — value 4 — effort M — risk med — category: reliability
  Why: Round-1 lists "Make the loop crash-safe (blackstart, dead-man's switch, quarantine) before going headless" but it's not landed. A drain that dies on item 40 of 92 must resume, not re-run; the same for a lane that OOMs.
  Done when: a forced-kill mid-drain and a killed builder session both resume from the last committed checkpoint with zero duplicate applies.

- **Idempotence-proof every applying card before admission** — FIX — value 4 — effort M — risk high — category: correctness
  Why: Speculative/replayed lanes (T-5380 shape stage batches into one merged-tree run) re-run work; if a card isn't idempotent, replay double-applies. User's "wild: prove idempotence by calling twice" is the seed.
  Done when: admission runs the card twice on the same tree and requires identical bytes; a non-idempotent card is refused with the divergent diff shown.

- **Taint-track card requests and redact before filing** — SECURITY — value 4 — effort M — risk med — category: security
  Why: T-5720 and the user's own ask (callcards.py:1746 writes task text unredacted to requests.jsonl) show real untrusted text entering the state store. With headless apply, a poisoned request becomes a silent land.
  Done when: a request carrying a secret-pattern or untrusted-text sink is refused at pick(), and `sampo doctor` reports every state-folder write for taint and secrets.

- **Make "already green at this tree" free evidence, cached by tree-hash** — PERFORMANCE — value 4 — effort S — risk low — category: cost
  Why: T-5686 (81 of 485 evidence calls re-ran an identical test) is the direct evidence. In a loop that re-verifies on every replay, re-running identical green tests is pure waste and latency.
  Done when: a test already green at the same tree hash is recorded as evidence without re-run, and the cache invalidates on any tree change.

- **Predict trunk red before accept; route to a checker, not a fix round** — FIX — value 4 — effort M — risk med — category: reliability
  Why: T-5718 (test_kalevala_landed red blocking two closes) is the recurring failure class. Catching it pre-accept avoids a land-then-revert churn that the merge train amplifies.
  Done when: a lane whose pre-accept prediction flags red is routed to a card checker that names the failing class, instead of landing and failing the train.

- **Give each subagent a hard context and turn budget, metered on the Board** — PERFORMANCE — value 4 — effort M — risk low — category: cost
  Why: T-5687 (~1 Mtok short views) and T-5590's capped reports show the 180k re-read problem. Unbounded subagent context is the single biggest cost/latency risk in an unattended loop.
  Done when: every spawn logs model, context size and turns; a spawn exceeding its cap is refused and the Board shows per-run budget vs SLO.

- **Flake-gate model cards with an N-run pass floor and hermetic env** — FIX — value 3 — effort M — risk med — category: correctness
  Why: Model cards are non-deterministic; a card that passes 1-in-3 would flake an unattended accept. User's ask (record model identity + quantization in tests) and "flake-gate with N-run pass floor" are the seeds.
  Done when: admission requires N consecutive passes under pinned clock/locale/env/fonts, and a card that drops below the floor is demoted automatically.

- **wild — Chaos day: inject faults into a sandboxed clone and auto-recover** — wild — value 4 — effort L — risk high — category: reliability
  Why: The mission is unattended; the only way to trust it is to break it on purpose. T-5064's planted-fault tier (forced compaction, killed session, usage-limit pause) is the pattern to make nightly, not manual.
  Done when: a nightly chaos run injects a killed session, a forced compaction and a usage-limit pause, and the loop recovers to green with no user action, logging each recovery.

- **wild — Black-box flight recorder for every unattended run** — wild — value 4 — effort M — risk low — category: observability
  Why: With zero lead calls there is no human transcript to debug a misland from. A full decision/event recorder is what makes "the lead saw only exceptions" auditable and makes the replay conformance suite (idea 1) real.
  Done when: any finished run can be replayed byte-for-byte from its recording, and a divergence between replay and original is flagged as a non-determinism bug.

- **wild — Local-model dead-man's heartbeat: if Claude dies, JARVIS keeps the train alive** — wild — value 3 — effort M — risk high — category: reliability
  Why: "Local models on the JARVIS box (free)" already exist; the unattended loop currently stalls when the lead or a Claude worker dies. A cheap local heartbeat that detects a stalled lane and drives it forward on the free model closes the "never idle" pillar for real.
  Done when: a killed Claude worker is detected within one beat and the lane continues (or cleanly halts) on a local model, with the handoff logged.

- **Resolve `sampo ask` from standing steers before it reaches the user** — FIX — value 3 — effort S — risk low — category: reliability
  Why: Standing rule "never block on the user for a question about rules, gates or process." A mid-run `sampo ask` that the steers already answer is a spurious stall in an unattended loop.
  Done when: a request matching an existing steer is auto-resolved with `fm decide` and recorded in the final report, with only genuinely user-only grants remaining.

- **wild — Prove each performance/reliability gain transfers to a foreign repo** — wild — value 3 — effort M — risk med — category: reliability
  Why: Several ideas (evidence cache, trunk-red predict) are tuned on Sampo's own repo. A fix that only holds here is not a reliability property. The "dress-rehearse cards on clones of your other projects" idea is the seed.
  Done when: the evidence-cache and trunk-red-prediction paths run green on at least one foreign repo, and a regression on the clone files a task.

Next question: what is the minimum "exception" set the lead is allowed to see before we can claim near-zero tool calls, and how do we measure that in the conformance suite?
Next question: which of the current red states (T-5718, T-5064) are caused by a missing idempotence guard versus a missing checkpoint, so we know which fix order unblocks the most closes?
