# Brainstorm — lens: bold bets

- **Kill the Lead: Sampo as a Deterministic State Machine** — FEATURE — value 5 — effort L — risk high — category: autonomy
  Why: The pack shows the lead spends most turns on chores (review rounds, audit texts, plan-gate retries, re-queuing). A state machine driven by typed events, with local models handling 90% of transitions, eliminates the Opus overhead entirely.
  Done when: A full task lands from brief to merged commit with zero Claude Opus turns, only local model + card calls.

- **Compile Every Chore into a Card Chain** — FEATURE — value 5 — effort M — risk med — category: cards
  Why: 92 cards exist but only 18 were ever called because the MCP server was never registered and no cards cover planning/review/accept. Compiling the lead’s recurring 5-7 chore sequences into pre-tested card chains makes the "lead" a 3-line script.
  Done when: `sampo card chain plan-review-accept` runs end-to-end on a new lane without any model turn.

- **Tree-Hash Evidence Cache as the Single Source of Truth** — FEATURE — value 5 — effort M — risk low — category: performance
  Why: The gate takes 153 min mean because it re-runs tests for lanes that are already green at the current tree hash. Caching evidence by structural hash means "already green at this tree" is a free lookup, not a re-run.
  Done when: A lane whose diff touches zero files changed since last green skips the full gate and lands in <2 min.

- **Speculative Whole-Lane: Run Tomorrow’s Work Today** — PERFORMANCE — value 4 — effort L — risk med — category: speed
  Why: Lane pilot starts only at land end; 5 lanes wait 30-60 min. If the next train’s lanes are known at plan time, their build and test can run speculatively on the JARVIS box while the current train is still gating.
  Done when: The next train’s test results are available before the current train’s gate finishes, cutting end-to-end latency by ~50%.

- **Cost as a Spendable Budget with Card Dividend** — FEATURE — value 4 — effort M — risk med — category: cost
  Why: Claude usage is at 59% weekly, projected 199%. If every saved token (from cards, local models, caching) becomes a spendable credit, the pipeline can *choose* when to burn Claude for judgment vs. local for routine.
  Done when: `sampo budget show` displays live spend, credits earned from card calls, and a per-lane forecast that stays under the user’s set ceiling.

- **Self-Healing Trunk Red with Automatic Culprit Bisect** — FIX — value 4 — effort M — risk med — category: reliability
  Why: Trunk reds (shape tests, flaky classes) park 16 lanes for 42-min gates. If Sampo auto-bisects the red to the culprit lane or environment class and files a quarantine task, lanes that are *not at fault* are released immediately.
  Done when: A class-wide red releases all non-culprit lanes within 5 minutes of detection, without a full gate re-run.

- **wild — The Lead Is a 500-Token Proof, Not a Session** — wild — value 4 — effort L — risk high — category: autonomy
  Why: The lead’s 180k context is re-read on every turn. If the “lead” is a compact proof artifact (state token + event log) that any small model can verify and extend, the Opus becomes an optional auditor, not a driver.
  Done when: A Haiku-class local model can pick up a paused pipeline, verify the state token, and complete the next 3 chores without reading the full transcript.

- **wild — Chaos Day: Inject Faults and Auto-Recover** — wild — value 4 — effort M — risk med — category: reliability
  Why: Reboots kill 19 lanes, disk drops to 2.6 GB, cargo caches eat space. A scheduled chaos day that kills processes, fills disk, and corrupts state, then measures recovery time, becomes a standing SLO test.
  Done when: `sampo chaos` runs a fault-injection scenario and reports "recovered in 4 min, 0 data lost" as a pass/fail gate.

- **wild — Sampo Eats Its Own Tail: Dogfooding as the Only Test** — wild — value 3 — effort L — risk low — category: meta
  Why: Sampo is the only thing Sampo knows deeply. If every improvement to Sampo is filed as a task and run through Sampo’s own pipeline, the dogfood loop is the conformance suite. No separate CI, no separate bench.
  Done when: The last 10 Sampo improvements were each filed, built, reviewed, and merged by Sampo itself, with receipts proving zero human tool calls.

- **Local-Model Reflex Router as the Spawn Chokepoint** — FEATURE — value 4 — effort M — risk med — category: routing
  Why: 0 of ~120 lanes ran on a local model because the local harness did no work. A tiny local model at every spawn decision can route 80% of chores to JARVIS (free) and escalate only judgment calls to Claude.
  Done when: 70%+ of builder and reviewer turns run on the local model, with Claude only called for plan-gate and security review.

- **Crash-Resumable Blackstart: Durable Ledger as the Spine** — FIX — value 5 — effort M — risk low — category: reliability
  Why: Reboots drop queued closes (60 merged lanes left open), kill builders, and lose unsaved work. If every state transition is journaled to an append-only log, `sampo recover` is a replay, not a re-read.
  Done when: After a hard reboot, `sampo recover` restores all in-flight lanes, pending closes, and queued work within 30 seconds, with no manual relaunch.

- **wild — One Keystroke Does the Whole Day** — wild — value 3 — effort L — risk high — category: UX
  Why: The user wants "if I ask you to do something, you should be able to do it without me running a command." If a single key (or voice phrase) triggers the full pipeline for the day’s priority task, the user’s job is just to say "go."
  Done when: The user says "sampo go" and the next priority task is fully landed within 2 hours without further input.

- **Delete the Card Layer That Never Fired; Keep Three Verbs** — CLEAN — value 4 — effort S — risk low — category: simplicity
  Why: 92 cards, 18 calls ever, none in 8 hours. The card infrastructure is a tax on context and maintenance. Reducing to 3 verbs (find, call, do) with auto-pruning of unused cards cuts complexity without losing capability.
  Done when: `sampo card ls` shows <20 cards, all with a call in the last 14 days, and the MCP server exposes only 3 tools.

- **Provable Zero-Touch: Conformance Suite for the Lead** — FEATURE — value 4 — effort M — risk med — category: testing
  Why: The user wants "as much as automated as possible." A conformance suite that runs a full task with the lead’s tool calls *forbidden* and fails loudly where it can’t proceed is the definition of done for autonomy.
  Done when: `sampo test no-lead` passes on 5 representative tasks, proving the pipeline works without any lead session.

- **wild — The User’s Phone Is the Exception Inbox** — wild — value 3 — effort M — risk low — category: UX
  Why: The user’s habit is to catch problems and steer mid-run. If the only human surface is a phone notification ("Lane X needs your judgment: [1-line summary]"), the user is always in the loop without watching a board.
  Done when: Every user-only blocker generates a push notification with a 1-tap approve/reject, and the lead session is not required to be open.
