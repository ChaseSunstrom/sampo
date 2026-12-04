# Brainstorm — lens: capability map

Lens: capability map. The ideas so far treat Sampo as a *chore runner*; a best-in-class agent layer (like a real dev-ops control plane) does far more across the lifecycle. I’m naming what a complete version owns that this pack doesn’t show, prioritising gaps with direct evidence in the evidence list (hook latency, flake parks, conflict parks, headless refusals, restart drops).

- **Ship a model-tier router with a per-gate acceptance table** — FEATURE — value 5 — effort M — risk low — category: capability
  Why: pack asks for “cheapest model that passes each gate per task kind” and lists Qwen 27B/35B as free; no router exists, tier choice is a guess. Best-in-class (Cortex/OpenRouter/RouteLLM) maps task-kind → min model that meets a measured pass bar.
  Done when: `sampo route PLAN|REVIEW|FIX` returns a model + confidence from a table populated by ≥3 measured runs per kind.

- **Add a hermetic-execution substrate for lanes** — FIX — value 5 — effort L — risk med — category: reliability
  Why: evidence shows two failure *classes* rooted in shared state: cargo target dir flake (two checkouts share one target dir) and conflict parks on 12k-line modules. A complete runner (GitHub Actions, bazel, nix) gives each lane an isolated build cache + reproducible toolchain.
  Done when: two concurrent lanes running the same test pass with per-lane `$CARGO_TARGET_DIR`; no lane is parked by a red present in all subset trees.

- **Provide a deterministic, replayable test runner contract** — FEATURE — value 4 — effort M — risk low — category: reliability
  Why: pack notes the allowed test command is per-project (cargo/npm/pytest) and shape-cull mis-blames. A complete layer (buck, bazel test) gives one `sampo verify` that is idempotent, parallel-safe, and returns a *typed* pass/fail/flake, not a log tail.
  Done when: `sampo verify` returns a structured verdict and re-running on green returns green with zero re-blame.

- **Add a cross-lane file-leasing / ownership protocol** — FEATURE — value 4 — effort L — risk med — category: concurrency
  Why: 11+ lanes park on conflicts in the same few hot files (cli.py, train.py). Best-in-class (git worktree + lock, per-file advisory locks) gives lanes a way to declare disjoint file scopes and refuse/queue overlapping ones up front.
  Done when: two lanes touching the same file never both enter a gate; overlap is surfaced at launch, not at merge.

- **Ship an event-sourced, durable ledger (append-only log) as the spine** — FEATURE — value 5 — effort L — risk med — category: architecture
  Why: restarts drop queued closes (60 merged lanes, 10 GB worktrees) and the land restarts itself mid-train. A complete control plane (Kafka/NATS, event sourcing) persists every state transition so any crash resumes from the log, not memory.
  Done when: kill -9 the land mid-train, restart, and zero closes/worktrees are lost or duplicated.

- **Add a first-class flake quarantine + retry-with-evidence policy** — FIX — value 4 — effort M — risk low — category: reliability
  Why: one flaky class parked 16 lanes; a complete runner (pytest-rerun, junit flake detection) distinguishes “flaky” from “broken” and quarantines the test, not the lane.
  Done when: a known-flaky class re-runs N times, is tagged flaky, and does not park its lane.

- **Provide a `sampo doctor` health surface with SLOs per subsystem** — FEATURE — value 4 — effort M — risk low — category: observability
  Why: evidence lists many subsystems failing silently (MCP unregistered, 0/120 local lanes, 368 slow hooks, disk 2.6 GB). Best-in-class (Prometheus + node_exporter + healthchecks.io) exposes a single command reporting each subsystem vs its SLO.
  Done when: `sampo doctor` flags each of: hook latency, disk free, card ledger presence, model reachability, disk cap, with a red/green per item.

- **Add a per-call cost meter with a hard budget and load-shedder** — FEATURE — value 5 — effort M — risk low — category: performance
  Why: pack says “10x cheaper” but no number, and Claude is at 59%→199% projected. A complete billing layer (OpenAI cost tracking, AWS cost anomaly detection) meters tokens per stage and sheds work when over budget.
  Done when: each stage emits a token cost; exceeding the budget routes to a cheaper model or pauses, logged.

- **Ship an idempotent two-phase apply with a content-hash precondition** — SECURITY — value 4 — effort M — risk med — category: reliability
  Why: a WIP merge committed conflict markers into cli.py → 77 test classes red; land restarts re-apply. Best-in-class (2PC, CAS) applies only if the base hash matches and can be rolled back.
  Done when: a mid-apply crash leaves no partial state; a second apply of the same patch is a no-op.

- **Provide a reproducible, pinned toolchain per repo (lockfile + image)** — CLEAN — value 3 — effort M — risk low — category: generality
  Why: constraint is “any repo, any harness,” but cargo cache and version drift cause flakes. A complete layer (Nix, devcontainer, mise) pins exact tool versions so a lane on any machine builds identically.
  Done when: `sampo env build` produces the same binary hash on two machines for the same commit.

- **Add a “no-lead” conformance + replay harness as a first-class test target** — FEATURE — value 4 — effort M — risk low — category: reliability
  Why: multiple ideas propose killing the lead; none make it *verifiable*. A complete product (contract testing, Pact) ships a test that runs a full task with the lead’s tool calls forbidden and fails loudly on the first gap.
  Done when: `sampo test no-lead` runs a full brief end-to-end and exits non-zero naming the exact missing capability.

- **Provide a machine-profile / hardware capability registry** — FEATURE — value 3 — effort S — risk low — category: generality
  Why: pack mentions a 16-core box + a GPU box with free models; nothing records what each machine can do, so the router guesses. Best-in-class (Kubernetes node selectors) registers CPU, RAM, GPU, local models per host.
  Done when: `sampo machines` lists each host with caps; the router only schedules a lane where its model fits.

- **wild — A self-pricing card market where cards bid for chores** — wild — value 3 — effort L — risk med — category: capability
  Why: ideas treat cards as a static deck; a complete system (autonomous markets, MLOps autoscalers) lets each card declare its cost/quality and the scheduler auctions each chore to the cheapest card that meets the bar, retiring losers by half-life.
  Done when: a chore is won by a card whose measured savings beat the hand baseline; a losing card is demoted automatically.

- **wild — A black-box “flight recorder” that replays any run byte-for-byte** — wild — value 4 — effort M — risk med — category: observability
  Why: the pack has no way to answer “why did this run take 3 hours and 5x tokens?” A complete system (Grafana tempo, OpenTelemetry, LLM observability like Langfuse/W&B) records every model call, decision and tool call, then replays or diffs two runs.
  Done when: `sampo replay RUN` reproduces the identical tool-call sequence and cost; two runs of the same brief diff to a cost delta.

- **wild — A “dogfood dogfood” loop: Sampo runs its own improvement backlog overnight** — wild — value 3 — effort L — risk high — category: capability
  Why: the constraint is “not just Sampo, every repo,” but the strongest proof of generality is the product improving *itself* unattended. A complete autonomous layer (self-optimising CI, Aider/SWE-agent loops) schedules its own backlog on idle CPU, gated by the no-lead conformance test.
  Done when: one overnight pass closes ≥3 of its own filed tasks with a recorded cost, and fails the run if it touches files outside its scope.
