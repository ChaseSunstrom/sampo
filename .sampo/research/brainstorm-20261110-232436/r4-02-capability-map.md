# Brainstorm — lens: capability map

Reading the pack: Sampo is a discipline layer for coding agents that plans, builds in parallel lanes, verifies, and ships unattended. The user’s core demand is **massive, groundbreaking improvements** in reasoning, speed, cost, and proactive problem-finding — explicitly *not* “simple things.” The session’s findings are damning: 70% of user steers were repeats, the largest root was “fixed” claimed without verification, and the gap is between *exists*, *used*, and *effective*. The thin categories (privacy, devices, delight) are the clearest white space.

Prior brainstormers heavily covered: verification-before-done, local-model routing, cost tracking, promise ledgers, steer-class generalization, idle-as-bug, remote-box probes, and pre-action foreflight. I will focus on **breadth gaps** — capabilities a best-in-class “discipline layer” would have that Sampo’s 9-panel Board and current task loop do not yet expose — plus the thin areas.

- **Ship a machine-readable capability manifest and health API** — FEATURE — value 5 — effort M — risk low — category: capability map
  Why: The pack shows a 13-capability grid, 9-panel Board, and many deferred tasks (T-0788 LSP, T-0797 native verification, T-0826 round ledger). A best-in-class orchestration layer exposes its own capabilities, their live health scores, and their interdependencies as a queryable API, not just a visual dashboard. This lets other tools (IDEs, CI, the user’s own scripts) reason about Sampo’s state. The pack’s “capability health score” idea is listed but not grounded in a concrete surface.
  Done when: `sampo capability --json` returns a valid JSON array of every capability (name, version, status: running/idle/blocked/failed, last-measured score, dependencies), and a test asserts the schema matches a published contract.

- **Expose Sampo’s internal state as a live, queryable event stream (not just a snapshot)** — FEATURE — value 4 — effort M — risk med — category: capability map
  Why: The Board shows a snapshot (snap-5.json fixture). A best-in-class system emits a continuous event stream (state changes, gate passes, model routing decisions, cost accruals) that any surface can subscribe to. This is the foundation for the “every device” thin area and for real-time cost/cognitive-load meters. The pack mentions “per-task telemetry” but it’s not wired to a live stream.
  Done when: `sampo events --tail` streams JSON lines of every state change (task started, gate passed, model routed, cost ticked) in real time, and a test asserts a sequence of 5+ events matches a known task lifecycle.

- **Build a “Sampo-as-plugin” interface that exposes its gates and routing as Claude Code / Codex / Gemini hooks** — FEATURE — value 5 — effort L — risk med — category: capability map
  Why: The pack says Sampo works with multiple agents, but the integration is via its own `sampo` binary and task files. A best-in-class discipline layer is *embedded* in the agent’s hook system: the agent calls Sampo’s gates (verification, cost check, steer-class match) directly from its own lifecycle. This makes Sampo the “discipline” without requiring the user to run `sampo next` separately. T-0335 and T-0336 show this is blocked, but the capability gap is clear.
  Done when: A Claude Code plugin config exists that wires Sampo’s `verify` and `route` hooks into Claude Code’s pre-commit and pre-ask lifecycle, and a test runs a task through Claude Code with Sampo’s hooks active and asserts the gate was called.

- **Add a “model router” with live cost/quality profiles and automatic fallback** — FEATURE — value 5 — effort M — risk med — category: capability map
  Why: The pack mentions “local models do real queue work” and “route by verdict,” but there is no visible routing table with per-model, per-task-type cost/quality profiles. A best-in-class system has a live router that knows: “this task type on this model costs X tokens, has Y% success rate, takes Z seconds,” and automatically falls back to a cheaper model if the primary fails or exceeds budget. T-4168 and the “local-model judge” ideas point here, but the *routing table* itself is missing.
  Done when: `sampo model router --list` shows a table of every model, task type, average cost, success rate, and latency, and a test routes a synthetic task to the cheapest model that meets a quality threshold and asserts the correct model was chosen.

- **Create a “blast-radius” test selection engine that runs only the tests affected by a diff** — PERFORMANCE — value 4 — effort M — risk med — category: capability map
  Why: The pack shows full-suite runs and “incremental test selection from diff” as an idea, but no implementation. T-0788 (LSP for blast radius) is deferred. A best-in-class merge train runs only the tests that could fail from a given diff, cutting verification time by an order of magnitude. This directly serves the user’s “speed and efficiency” demand.
  Done when: `sampo test select --diff HEAD~1` returns a list of test files/modules that are affected by the diff, and a test asserts that a diff touching only `plugin/bin/fm` does not include `mods/foreman-ui/tests/`.

- **Implement a “session state machine” as a single source of truth for pause/stop/hold/continue** — FEATURE — value 4 — effort M — risk low — category: capability map
  Why: The pack lists T-4165 (`sampo pause --until` lifts itself) and multiple ideas about “one state machine,” but the current state is fragmented across flags and scripts. A best-in-class system has one state machine that owns all session states, with explicit transitions, self-clearing conditions, and a queryable API. This is the foundation for the “never block on the user” steer.
  Done when: `sampo state` returns the current session state (running/paused/stopped/holding) and the condition that will clear it, and a test sets `sampo pause --until 1am` and asserts the state clears automatically at 1am without user action.

- **wild — Expose Sampo’s “reasoning trace” as a replayable, versioned artifact** — FEATURE — value 4 — effort L — risk med — category: delight
  Why: The pack’s “reasoning trace” ideas are mostly about the Board panel. A wilder, more delightful capability is making the *entire reasoning process* (what Sampo considered, what it rejected, why) a first-class artifact that can be replayed, diffed, and shared. This turns Sampo from a black-box worker into a *transparent collaborator*. The user’s “genuinely groundbreaking” demand suggests they want to see *how* it thinks, not just what it did.
  Done when: `sampo replay T-123 --reasoning` outputs a step-by-step log of Sampo’s reasoning (hypotheses considered, gates triggered, model routing decisions, cost accruals) for a finished task, and a test asserts the log contains at least 3 distinct reasoning steps.

- **wild — Build a “cognitive load” meter that measures how much work Sampo has offloaded from the user** — FEATURE — value 3 — effort S — risk low — category: delight
  Why: The thin “delight” category is almost empty. A best-in-class system doesn’t just do work; it *shows* the user how much it saved them. A “cognitive load” meter (estimated hours saved, steers prevented, decisions made autonomously) gives the user a tangible sense of Sampo’s value. The pack’s “cognitive offload score” idea is listed but not implemented.
  Done when: `sampo offload --week` returns a JSON object with `hours_saved`, `steers_prevented`, `autonomous_decisions`, and a test asserts the numbers are non-zero for a week with known activity.

- **wild — Add a “Sampo-forensics” mode that replays a finished session and identifies every point where a steer *would* have been needed** — FEATURE — value 4 — effort M — risk med — category: capability map
  Why: The pack’s session findings show 210 steers/repeats in two long sessions. A forensics mode that replays a session and highlights *exactly* where Sampo could have acted earlier (without the user’s message) turns post-hoc analysis into a proactive improvement loop. This is the “find issues before I do” demand made concrete.
  Done when: `sampo forensics --session <id>` outputs a list of timestamps where a user steer was issued, with the corresponding Sampo state and the action that *should* have been taken, and a test on a known session with 5 steers identifies all 5.

- **Add a “privacy mode” that keeps all local model traces, reasoning artifacts, and cost data on the owner’s hardware** — SECURITY — value 4 — effort M — risk low — category: privacy
  Why: The thin “privacy” category is completely empty. The pack shows local models, distillation pipelines, and per-task telemetry, but no explicit privacy boundary. A best-in-class discipline layer for coding agents must guarantee that the user’s code, reasoning traces, and cost data never leave their hardware. This is a trust requirement, not a nice-to-have.
  Done when: `sampo privacy --audit` checks that all local model traces, reasoning artifacts, and cost data are stored in local files (no network calls) and returns a pass/fail, and a test asserts the audit passes with a local model and fails if a network call is detected.

- **Build a “remote-probe registry” that names, versions, and syncs probes for sibling machines (JARVIS box, etc.)** — FEATURE — value 4 — effort M — risk med — category: devices
  Why: The pack’s “remote box” ideas are about checking for the same bug, but there is no *registry* of probes. A best-in-class system has a named, versioned set of probes for each remote machine, with sync status and last-checked time. This turns “the box” from a vague noun into a first-class entity. T-4161 and the “remote-probe” ideas point here.
  Done when: `sampo remote --list` shows a table of every registered remote machine, its probe version, last-checked time, and sync status, and a test asserts the JARVIS box is listed with a probe version and a recent last-checked time.

- **wild — Create a “Sampo-trust dial” that the user can turn, not a config file** — FEATURE — value 3 — effort S — risk low — category: delight
  Why: The pack lists “trust dial” multiple times, but it’s always about *Sampo* explaining its actions. A wilder version is giving the *user* a physical or visual dial (in the UI or CLI) that they can turn to adjust Sampo’s autonomy in real time. This makes the “trust” relationship tangible and bidirectional. The thin “delight” category needs something this playful.
  Done when: `sampo trust --set 70` sets Sampo’s autonomy level to 70%, and the Board shows a visible dial at that position, and a test asserts that at 70% Sampo acts autonomously for low-risk tasks but asks for confirmation on high-risk ones.

- **Add a “capability gap detector” that automatically identifies missing capabilities per generation, with evidence links** — FEATURE — value 4 — effort M — risk med — category: capability map
  Why: The pack shows a 13-capability grid and many deferred tasks, but no *automated* gap detector. A best-in-class system runs a check at the end of each generation that compares the current capabilities against the grid and lists every missing cell with a link to the task that would fill it. This turns the “coverage” steer from a manual audit into an automated gate.
  Done when: `samo gap --generation 3` outputs a list of every capability in the 13-capability grid that is not yet implemented, with a link to the task or “no task” if missing, and a test asserts that a known missing capability (e.g., T-0788 LSP) is listed.

- **wild — Expose Sampo’s “steer-class” index as a public, queryable API** — FEATURE — value 3 — effort S — risk low — category: capability map
  Why: The pack’s “steer-class” ideas are internal to Sampo’s reasoning. A wilder version is making the *steer-class index* (the generalized patterns of user corrections) a public API that other tools can query. This turns the user’s past feedback into a reusable dataset. The “user is the ground-truth dataset” wild idea points here.
  Done when: `sampo steers --class --json` returns a JSON array of every steer class (name, instances, last-seen, effectiveness), and a test asserts the array contains at least 3 classes with non-zero instance counts.

Next question: What is the *minimum* set of capabilities a “best-in-class discipline layer” needs to expose to be considered complete, and which of the 13 in the grid are actually load-bearing?
Next question: How would the user’s “genuinely groundbreaking” demand be measured — is it the number of new capabilities, the reduction in steers, or the increase in autonomous work?
