# Brainstorm — lens: capability map

- **Add provider-agnostic repository integrations** — FEATURE — value 5 — effort M — risk low — category: integrations
  Why: best-in-class agent tools (GitHub Actions, GitLab Duo, Copilot) create PRs, read CI, use merge queues, and enforce code owners; Sampo stays local and lead-driven.
  Done when: a lane opens a mock GitHub/GitLab PR with evidence links and a verdict without a lead turn.

- **Publish OpenTelemetry spans for every run** — FEATURE — value 5 — effort M — risk low — category: telemetry
  Why: best-in-class observability (Datadog, Grafana, LangSmith) spans cost, tokens, latency, and SLOs; Sampo has ledgers but no standard queryable trace.
  Done when: `sampo doctor` emits OTLP spans for brief, build, gate, review, and land with token/cost/latency.

- **Compile one policy manifest into hooks, budgets, models, and sandboxes** — FEATURE — value 5 — effort L — risk med — category: config
  Why: best-in-class CI (Bazel, Argo, Tekton) derives behavior from one schema; Sampo spreads budgets, model routes, guard rules, and card offers across code.
  Done when: one field changes hook behavior, model route, and budget, and `sampo policy explain` shows derived rules.

- **Add cross-repo campaign planning with merge-order receipts** — FEATURE — value 4 — effort L — risk med — category: multi-repo
  Why: user wants every repo/project; best-in-class (Nx, Turborepo, Renovate) plans disjoint cross-project slices and ordering; Sampo has single-repo lanes only.
  Done when: one brief lands lanes in two mock repos using a dependency-aware merge order and one receipt.

- **Add signed approvals, SLA timers, and delegation** — FEATURE — value 4 — effort M — risk low — category: collaboration
  Why: best-in-class (Jira, Linear, PagerDuty) models human approvals with deadlines, escalation, delegation, and audit; Sampo has an exception inbox but no signed workflow.
  Done when: a blocker notifies with a deadline, a delegate approves with a signed receipt, and out-of-office works.

- **Generate docs and runbooks from cards, steers, profiles, and receipts** — FEATURE — value 4 — effort M — risk low — category: docs
  Why: thin docs; best-in-class (Docusaurus, MkDocs, GitHub Docs) auto-generates reference, examples, and runbooks; Sampo has MASTER.md and cards but no generated docs.
  Done when: every card, steer, and profile renders a page with examples and failure modes, and drift fails.

- **Add a `sampo dev` debug harness** — FEATURE — value 4 — effort M — risk low — category: devx
  Why: thin developer experience; best-in-class (VS Code, Bazel, devcontainers) gives watch mode, debug traces, REPL, and replay; Sampo has card dev only.
  Done when: `sampo dev` tails events, shows hook latency, runs a card sample, and replays the last run without restart.

- **Ship release-quality gates for coverage, dependencies, licenses, and performance** — FEATURE — value 4 — effort M — risk med — category: release
  Why: best-in-class (Codecov, Renovate, SonarQube, Lighthouse) blocks releases on quality dimensions; Sampo gates on tests and reds but not these.
  Done when: a train is blocked by a coverage delta, vulnerable dependency, license miss, or performance regression with a one-line reason.

- **Add secret and PII lifecycle controls** — SECURITY — value 4 — effort M — risk med — category: privacy
  Why: best-in-class (Vault, 1Password, OpenPolicyAgent) injects scoped secrets, scans PII, and enforces retention/deletion; Sampo scans but does not manage lifecycle.
  Done when: a card requests a scoped secret only during a call, the ledger redacts it, and expiry removes it.

- **Add a dead-letter queue and event replay API** — FEATURE — value 4 — effort M — risk low — category: reliability
  Why: best-in-class (Kafka, Temporal) isolates poison events and replays them with versioned handlers; Sampo has receipts but no DLQ or failure isolation.
  Done when: a malformed event goes to DLQ, `sampo events replay` retries it, and the run continues.

- **Build a live mission console with panes, search, and forkable replays** — FEATURE — value 4 — effort L — risk med — category: ui
  Why: wild: best-in-class mission control (Grafana, Kibana, Temporal) gives live panes, filters, search, and time-travel; Sampo has Board/lamp but no console.
  Done when: a TUI shows lanes, gate, cost, exceptions, and events; the user can search IDs and fork a replay at a decision.

- **Add voice, phone, and watch command surfaces** — FEATURE — value 3 — effort M — risk med — category: devices
  Why: wild: user wants no manual command; best-in-class (Apple Watch, Linear mobile, voice assistants) gives glance, one-tap approve, and intent handling; prior phone inbox is not enough.
  Done when: a watch notification offers signed approve/deny, and a voice intent returns a receipt without typing.

- **Ship a self-generated demo repo and golden task suite** — FEATURE — value 3 — effort M — risk low — category: conformance
  Why: wild: best-in-class (k3d, Bazel sandbox, GitHub Actions samples) ships fixtures that exercise every capability; Sampo lacks a standing golden repo for arbitrary harness/model tests.
  Done when: `sampo tour` on a fresh clone reports pass/fail for cards, gates, policy, docs, and integrations.

Next question: which external integrations (Git providers, CI, issue trackers, secret managers) must Sampo speak on day one, and what is the minimum adapter contract?
Next question: what is the smallest telemetry/observability schema that lets cost, wall-clock, model identity, and token burn be answered from one query, and who owns the dashboards?
