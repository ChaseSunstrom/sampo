# Brainstorm — lens: capability map

- **Publish a capability manifest as machine-readable JSON** (FEATURE) — value 4 — effort M — risk low — category: docs/interop
  Why: The pack lists 13 capabilities and many features, but nothing is exposed as a structured, queryable artifact. A complete best-in-class discipline layer would let external tools (CI, dashboards, IDEs, other agents) query what Sampo can do, what its limits are, and what it just did. The "capability map" lens demands breadth: every user would expect a `sampo manifest --json` that outputs capabilities, versions, model backends, gate states, and cost profiles. No earlier brainstorm touched this.
  Done when: `sampo manifest --json` outputs valid JSON with at least `capabilities[]`, `models[]`, `gates[]`, `version`, and `limits` fields, validated by a test.

- **Per-task telemetry: structured event log for every session action** (FEATURE) — value 5 — effort L — risk med — category: performance/observability
  Why: The pack mentions cost-per-task and timing, but no structured, queryable event stream exists. A complete version emits typed events (task_start, lane_spawn, model_call, gate_pass, gate_fail, steer_received, promise_dropped, etc.) to a local log. This enables the "cost per finished task" number to be *computed*, not guessed, and lets the user audit any autonomous decision. The "measured" requirement in the session notes is impossible without this.
  Done when: Every task completion produces a `task_events.jsonl` with at least `ts`, `type`, `model`, `tokens_in`, `tokens_out`, `gate_results`, and `steer_count` fields; a test verifies the schema.

- **Gate registry: named, versioned, composable verification gates** (FEATURE) — value 4 — effort M — risk low — category: security/verification
  Why: Gates are mentioned (fm doctor, merge train, evidence runs) but not formalized as a registry with versions, inputs, outputs, and composition rules. A complete capability map includes a `gates` command that lists all available gates, their versions, and their pass/fail criteria. New gates (e.g., "local-model judge", "remote-probe") become first-class citizens. This enables the "evidence" requirement to be extensible without code changes.
  Done when: `sampo gates list` outputs all gates with `name`, `version`, `inputs`, `outputs`, and `pass_criteria`; a test adds a mock gate and verifies it appears.

- **Model router: live routing table with cost/quality profiles per task type** (FEATURE) — value 5 — effort L — risk med — category: local-model/cost
  Why: The pack mentions local models and frontier models, but no routing logic is exposed as a capability. A complete version has a `sampo models` command showing which models are available, their cost per token, quality scores (from prior runs), and the routing rule for each task size/type. This makes the "local models do real work" idea *measurable* and *tunable*. The "cost per finished task" number is only achievable with this.
  Done when: `sampo models` outputs a table with `model`, `cost_per_1k_tokens`, `quality_score` (0-1), `routing_rule`, and `last_used`; a test verifies routing respects the rule.

- **Session state machine: single source of truth for pause/stop/hold/continue** (FEATURE) — value 4 — effort M — risk low — category: reliability/CLI
  Why: Multiple ideas mention pause/stop/hold, but no single state machine is defined. A complete version exposes `sampo state` showing the current state, its entry conditions, and its exit conditions. This prevents the "pause lifts itself" bug (T-4165) by making the state machine explicit and testable. The "one state machine" idea is covered, but the *capability* of inspecting and controlling it is not.
  Done when: `sampo state` outputs `current`, `entered_at`, `entry_condition`, `exit_condition`, and `auto_clear` (bool); a test verifies state transitions match the defined rules.

- **Steer classifier: live, per-message classification with confidence scores** (FEATURE) — value 5 — effort L — risk med — category: agent/reliability
  Why: The pack mentions steer mining and classification, but no live classifier is exposed. A complete version classifies every incoming message (steer, correction, status-poll, new-ask) with a confidence score and a "class" label (e.g., "fixed-without-evidence", "re-ask", "idle-nudge"). This enables the "re-ask as verdict" and "generalize to class" ideas to be *measurable* rather than heuristic. The "steer mining" idea is covered, but the live, per-message capability is not.
  Done when: Every user message in a session produces a `steer_class` field in the session log with `class`, `confidence`, and `reason`; a test verifies the classifier catches a known re-ask pattern.

- **Remote-probe registry: named, versioned probes for sibling machines** (FEATURE) — value 4 — effort M — risk med — category: devices/remote
  Why: The pack mentions the JARVIS box and "check sibling machines", but no registry of probes exists. A complete version has `sampo probes list` showing each remote machine, its last sync time, its health, and the probes that ran (e.g., "same-bug-check", "settings-reconcile"). This makes the "remote-probe" idea *tunable* and *auditable*. The "devices" lens demands this.
  Done when: `sampo probes list` outputs `machine`, `last_sync`, `health`, and `last_probe_results[]`; a test verifies a mock probe updates the registry.

- **Capability health score: per-capability, per-day, with trend lines** (FEATURE) — value 4 — effort M — risk low — category: reliability/observability
  Why: The pack mentions "reliability scorecard" and "which steer stopped", but no per-capability health score is defined. A complete version computes a 0-1 score for each of the 13 capabilities, updated daily, with trend lines. This makes "genuinely good, groundbreaking" *measurable* rather than aspirational. The "relax scorecard" idea is covered, but the per-capability, per-day granularity is not.
  Done when: `sampo health` outputs `capability`, `score` (0-1), `trend` (up/down/flat), and `last_steer_stopped`; a test verifies the score updates when a steer is recorded.

- **Local-model distillation pipeline: frontier traces → local prompts, with A/B measurement** (FEATURE) — value 5 — effort L — risk high — category: local-model/cost
  Why: Multiple ideas mention distillation, but no pipeline is defined. A complete version has `sampo distill` that takes frontier-model traces of successful tasks and produces a local-model prompt scaffold, then A/B tests it against the frontier model on a held-out set. This makes "local models reach frontier results" *measurable* and *iterative*. The "distill" idea is covered, but the pipeline with A/B measurement is not.
  Done when: `sampo distill --task T-123` produces a `scaffold.json` and a `ab_test.json` with `local_score`, `frontier_score`, and `delta`; a test verifies the A/B test runs on a mock task.

- **Capability gap detector: automated, per-generation, with evidence links** (FEATURE) — value 4 — effort M — risk low — category: docs/reliability
  Why: The pack mentions "coverage.md" and "empty cells", but no automated gap detector is defined. A complete version runs a `sampo gaps` command that compares the capability manifest against the actual test suite, session logs, and steer history to find gaps. This makes "keep improving" *systematic* rather than manual. The "coverage" idea is covered, but the automated, evidence-linked gap detector is not.
  Done when: `sampo gaps` outputs `capability`, `gap_type` (missing-test, missing-steer-handler, missing-probe), and `evidence` (file/line); a test verifies it catches a known gap.

- **wild — Self-attestation: Sampo signs its own claims with a cryptographic hash** (FEATURE) — value 3 — effort S — risk low — category: security/trust
  Why: Wild. The user's core complaint is "fixed is reported without checking the real thing." A cryptographic self-attestation (hash of the repo state + the claim) makes "done" *falsifiable*. The user can verify the claim independently. This is not in the pack, but it addresses the root of the trust issue in a way no other idea does.
  Done when: Every "done" claim in a session log includes a `claim_hash` (SHA-256 of the repo state at completion + the claim text); a test verifies the hash is verifiable.

- **wild — Time-travel replay: `sampo replay T-123` rebuilds the exact session from events** (FEATURE) — value 4 — effort L — risk med — category: observability/debugging
  Why: Wild. The pack has event logs (idea 2), but no replay capability. A complete version lets the user replay any task's session, seeing every decision, model call, and gate result. This makes "forensics-first" (from the ideas list) *executable* rather than just a principle. It also enables the "user-ghost" simulation: replay the session with a different model and see what would have happened.
  Done when: `sampo replay T-123` outputs a step-by-step transcript with `ts`, `action`, `model`, `tokens`, and `result`; a test verifies the replay matches the original event log.

- **wild — Sampo as a plugin: expose Sampo's capabilities as a Claude Code / Codex plugin** (FEATURE) — value 4 — effort M — risk med — category: interop/ecosystem
  Why: Wild. The pack says Sampo is "the discipline layer for coding agents," but it's not exposed *as* a plugin. A complete version ships a `sampo` plugin for Claude Code, Codex, and Gemini CLI that exposes `sampo next`, `sampo state`, and `sampo gates` as native commands. This makes Sampo *usable* in every session without installing a separate CLI. The "plugin" idea is mentioned in the pack (plugin/ directory), but the capability of exposing Sampo's core loop as a plugin is not.
  Done when: Installing the `sampo` plugin in Claude Code makes `sampo next` available as a native command; a test verifies the plugin loads and the command works.

- **wild — Cost budget as a live, editable constraint: `sampo budget set 10`** (FEATURE) — value 4 — effort M — risk low — category: cost/reliability
  Why: Wild. The pack mentions "cost per task" and "budget," but no live, editable budget constraint. A complete version lets the user set a cost budget per session, per task, or per day, and Sampo *enforces* it by routing to cheaper models or pausing work. This makes "cost" a *constraint*, not just a metric. The "cost" idea is covered, but the live, editable constraint is not.
  Done when: `sampo budget set 10` sets the session cost budget to $10; `sampo next` refuses to start a task if the estimated cost exceeds the budget; a test verifies the refusal.

- **wild — Steer memory as a versioned, diffable artifact: `sampo steers diff`** (FEATURE) — value 3 — effort S — risk low — category: reliability/observability
  Why: Wild. The pack mentions "steer memory" and "standing steers," but no versioned, diffable artifact. A complete version stores every steer in a versioned file, and `sampo steers diff` shows the diff between two sessions or two days. This makes "steer mining" *auditable* and *iterative*. The "steer" idea is covered, but the versioned, diffable artifact is not.
  Done when: `sampo steers diff --from T-100 --to T-200` outputs a diff of the steer memory between two tasks; a test verifies the diff matches the known changes.
