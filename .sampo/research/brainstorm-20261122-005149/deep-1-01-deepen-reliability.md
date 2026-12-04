# Brainstorm — lens: deepen: reliability

- **Title** — Establish a “Zero-Touch Conformance” suite that formally proves the lead makes no tool calls on known paths — FEATURE (FIX) — value 5 — effort L — risk low — category: verification
  Why: The pack explicitly demands “make the lead need no tool calls.” Evidence: T-5719 (“And how can we make it so you also dont need to call tools...”) and T-5706 (Lane pilot subagent automation). The gap is that we currently *hope* the pipeline is headless; we need a formal test suite that replays the full lifecycle (plan->build->review->land) and asserts 0 tool calls by the lead. This is the only way to prove the “unspoken need” of absolute autonomy.
  Done when: A new test class `test_conformance_zero_touch` runs the full lane lifecycle on a dummy repo and asserts `lead_tool_calls == 0`.

- **Title** — Implement a “Dead-Man’s Heartbeat” using local JARVIS models to keep the merge train moving if Claude dies — WILD (FEATURE) — value 4 — effort M — risk low — category: reliability
  Why: User steer says “no Claude-model benchmark... until user calls Sampo genuinely insane” but also “local jarvis models only.” Wild idea: If the lead (Claude) crashes, a lightweight local agent (JARVIS) monitors the `sampo run` state. If state is “stuck” for > N seconds, JARVIS steps in to retry the last cheap step or escalate to a human *only* if it can’t resolve. This keeps the “incredibly fast” promise even during outages.
  Done when: `sampo watch` shows a “JARVIS Heartbeat” status that transitions to “Recovered” after a simulated lead crash, with no human intervention.

- **Title** — Auto-bisect trunk reds and assign blame to the specific lane, then auto-file a fix task — FEATURE (FIX) — value 5 — effort M — risk low — category: reliability
  Why: Evidence: T-5718 (Trunk red blocks closes) and T-5683 (Per-lens reviewer pack). The user hates waiting on trunk reds. Instead of blocking all closes, Sampo should automatically bisect the recent merges to find the culprit, isolate it, and file a fix task *while allowing other lanes to land*. This turns a global blocker into a local task.
  Done when: A trunk red triggers an automatic `sampo lane bisect` command that identifies the failing lane and creates a new task for it within 60 seconds.

- **Title** — Inject chaos (kill sessions, corrupt leases, poison git) into a sandboxed clone to auto-recover — WILD (FEATURE) — value 4 — effort L — risk high — category: reliability
  Why: User steer: “Moonshots must be wild.” Evidence: T-5704 (Process cost scales with risk). We need to know if Sampo’s self-healing claims are real. Run a nightly “Chaos Day” in a disposable clone: kill the lead mid-build, corrupt the state folder, force a merge conflict. If Sampo recovers and lands correctly, it’s proven. This is the ultimate reliability test.
  Done when: A nightly `sampo chaos` job runs on a clone, injects 3 faults, and reports a “Recovery Score” based on whether the final state matches the expected outcome.

- **Title** — Create a “Compact Handoff Receipt” that collapses the lead’s context into a 1KB blob for subagents — FEATURE (FIX) — value 4 — effort S — risk low — category: reliability
  Why: Evidence: T-5687 (Short task/lane views) and T-5684 (Resume brief). The lead spends turns re-reading ~180k context. If the lead can generate a “receipt” (hash + summary + next steps) that subagents verify, the lead can sleep. This enables the “no tool calls” goal by letting the lead delegate verification to receipts.
  Done when: A new `sampo receipt` command generates a 1KB blob from a lane’s state, and a subagent can verify lane integrity using only that blob and the git tree.

- **Title** — Add a “No-Lead Drill” that rotates lanes to run without the lead session for 24 hours — WILD (FEATURE) — value 3 — effort M — risk med — category: reliability
  Why: Wild idea: Prove that Sampo’s *automation* (not the lead’s intelligence) is sufficient for routine work. Pick a non-critical lane (e.g., docs, config) and disable the lead’s ability to intervene. If the lane completes successfully (builds, tests, lands) without any lead tool calls, the reliability claim is strengthened. This isolates “automation” from “intelligence.”
  Done when: A specific lane runs for 24 hours with `lead_enabled=false` and completes its task with 0 lead tool calls, documented in the final report.

- **Title** — Prove idempotence by replaying every applying card twice and requiring identical bytes — WILD (FEATURE) — value 4 — effort M — risk low — category: reliability
  Why: Evidence: T-5706 (Lane pilot). If Sampo is to be trusted with unattended work, applying a card must be deterministic. Replay the `apply` step for every card in the queue and assert the file hashes are identical. If not, the card is marked “non-idempotent” and quarantined. This prevents subtle drift.
  Done when: A new test `test_idempotence_apply` runs all cards twice in a row and asserts `hash(run1) == hash(run2)` for every file touched.

- **Title** — Implement a “Budget-Exhaustion Graceful Degradation” that switches to cheaper models/steps — FEATURE (FIX) — value 4 — effort S — risk low — category: reliability
  Why: Evidence: T-5704 (Process cost scales with risk) and user steer “incredibly fast and cheap.” If the budget runs low, Sampo should not stall. It should automatically downgrade models (e.g., Opus -> Sonnet -> Haiku), skip optional reviews, or reduce test breadth. This keeps the pipeline moving, albeit slower.
  Done when: A test simulates budget exhaustion and asserts Sampo continues to process tasks using cheaper models without raising an error, logging the degradation path.

- **Title** — Auto-file cross-task blockers (red trunk, missing select.md) as their own tasks — FEATURE (FIX) — value 4 — effort S — risk low — category: reliability
  Why: Evidence: T-5718 (Trunk red) and T-5683 (Per-lens reviewer pack). Currently, blockers stop the whole queue. Sampo should detect these conditions and auto-file a “Blocker Fix” task that runs in a separate lane. This decouples blocker resolution from the main pipeline.
  Done when: Triggering a trunk red auto-creates a task `T-blocker-trunk-red` that runs in a dedicated lane, and the main queue continues.

- **Title** — Implement a “Post-Apply Smoke Check” with auto-revert on regression — FEATURE (FIX) — value 4 — effort S — risk low — category: reliability
  Why: Evidence: T-5706 (Lane pilot). After a lane lands, run a quick, targeted smoke test (not the full suite) on the changed files. If it fails, auto-revert the merge and flag the lane. This catches regressions early without blocking other lanes.
  Done when: A test lands a lane, then a “smoke check” step runs and asserts the merge is reverted if the smoke test fails.

- **Title** — Create a “Black-Box Flight Recorder” for unattended runs — FEATURE (FEATURE) — value 3 — effort M — risk low — category: reliability
  Why: User steer: “Black-box flight recorder for unattended runs.” Log every state change, tool call, and decision to an append-only log. If a failure occurs, the log can be replayed to diagnose the exact point of failure. This is critical for debugging “zero-touch” failures.
  Done when: A new `sampo flight-recorder` module logs all state transitions to a JSONL file, and a replay tool can reconstruct the state at any point in time.

- **Title** — Add a “Guard Denial Appeal Path” and false-deny tracking — FEATURE (FIX) — value 3 — effort S — risk low — category: reliability
  Why: Evidence: T-5706 (Lane pilot) and user steer “Guard denial with appeal path.” If the lead denies a subagent’s action, it should be logged. If the denial is later found to be false (e.g., the subagent was correct), the guard logic should be adjusted. This learns from mistakes.
  Done when: A new `sampo guard-audit` command lists all denials, and a test asserts that false denials are recorded and used to adjust guard thresholds.

- **Title** — Prove each performance/reliability gain transfers to a foreign repo — WILD (FEATURE) — value 4 — effort L — risk med — category: reliability
  Why: Wild idea: Most Sampo gains are tested on its own repo. To prove generalizability, run the full suite on 3 external, non-Sampo repos. If the “zero-touch” and “speed” gains hold, the product is truly robust. This addresses the user’s implicit need for a tool that works everywhere, not just on itself.
  Done when: A test `test_foreign_repo` runs on 3 external repos and asserts that Sapo’s automation metrics (tool calls, time to land) improve compared to baseline.

- **Title** — Implement a “Local-Model Dead-Man’s Heartbeat” to monitor the lead’s health — WILD (FEATURE) — value 3 — effort S — risk low — category: reliability
  Why: Wild idea: A lightweight local model (JARVIS) monitors the lead’s (Claude) output. If the lead becomes silent or erratic, JARVIS sends a ping. This provides an early warning system before a full crash. It’s a “canary in the coal mine.”
  Done when: A test simulates a silent lead and asserts that JARVIS detects the silence and logs an alert within 10 seconds.

- **Title** — Collapse the lead’s context into one compact handoff receipt for subagents — FEATURE (FIX) — value 4 — effort S — risk low — category: reliability
  Why: (Duplicate idea, refined) The lead’s context is too large for subagents. Generate a “handoff receipt” (hash + summary + next steps) that subagents can verify. This reduces the context load and enables the lead to sleep. This is critical for “no tool calls” as the lead can delegate verification.
  Done when: A new `sampo handoff` command generates a receipt, and a subagent uses it to verify lane integrity without re-reading the full context.
