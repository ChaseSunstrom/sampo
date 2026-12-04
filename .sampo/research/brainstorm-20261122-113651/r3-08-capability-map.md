# Brainstorm — lens: capability map

A fully-featured agent-orchestration layer, mapped against the best tools in the space (Bazel/Nomad remote cache, Temporal, LangSmith/OTel, Helicone, Grafana, LaunchDarkly, Sourcegraph/CodeScene). Best-first.

- **Give the pipeline a typed natural-language action grammar** — FEATURE — 5 — M — med — control
  Why: user verbatim "if I ask you to do something, you should be able to do it without me running a command"; only budget-setting and pre-drafting exist. A full ops plane (pause/resume, rerun-gate, why-red, cost-of, requeue) parses any utterance into typed actions. Assumption: the surface can be a closed action grammar.
  Done when: "pause all python lanes and show the cost of the last train" runs both as typed actions with no CLI.

- **Make the pipeline a durable, replayable workflow engine** — FEATURE — 5 — L — med — durability
  Why: evidence — two reboots killed land + 19 builders and recovery re-reads briefs from scratch. A passive ledger isn't enough; Temporal-style deterministic replay resumes every in-flight step exactly, no lead turn.
  Done when: kill -9 the land mid-train and reboot; every builder resumes from its last journaled step with zero lead turns.

- **Ship a cross-machine content-addressed build/test cache** — PERFORMANCE — 5 — L — low — build
  Why: evidence — the shared-cargo-target flake parked 16 lanes, and a 16-core box plus a GPU box both exist. Bazel/Nomad-style remote cache shares compiled artifacts across all lanes and machines: no rebuild, no shared-dir flake.
  Done when: a GPU-box lane reuses a cargo target built on the 16-core box (byte-identical, no recompile) and the shared-target flake is gone.

- **Build a standing per-task-kind eval that gates every pipeline change** — FEATURE — 5 — M — low — quality
  Why: evidence — "10x cheaper" is the target but nothing is tuned to a number; the one-off rigs and duels don't block regressions. A SWE-bench-style corpus run nightly and on every spec change blocks drops in first-try, cost, or wall-clock.
  Done when: a pipeline change that regresses first-try or cost on the bench fails the gate and is blocked from landing.

- **Maintain a cross-lane impact/dependency graph as a service** — FEATURE — 5 — L — med — code-intel
  Why: evidence — one flake parked 16 lanes, shape tests ran by no lane, 11+ lanes conflicted in a few 12k-line modules. Sourcegraph/Bazel-query-style callgraph + test-coverage index runs only affected tests and predicts conflicts pre-merge.
  Done when: a cli.py lane runs only the tests the graph says are affected, and a train that would conflict on train.py is flagged pre-merge with the culprit named.

- **Instrument every turn as a queryable cost/token trace** — FEATURE — 5 — M — low — observability
  Why: evidence — "which chore costs the most tokens" is an open question no recording answers. LangSmith/OTel-style spans on every model call, tool call, guard, and hook (tokens, cost, latency, model, tree-hash, causal parent) make "where did the 10x go" queryable.
  Done when: `sampo why cost` returns a trace tree for a lane with per-span tokens and names the top-3 cost drivers.

- **Run a persistent, cross-machine prompt-prefix cache with a warm daemon** — PERFORMANCE — 5 — M — low — cost
  Why: evidence — the 180k re-read is the recurring cost; only ordering and an SLO exist. Anthropic prompt caching (90% prefix discount) needs a registry that persists prefixes by content-hash across sessions, machines, and reboots and pre-warms them.
  Done when: a relaunched builder's system+brief+cards prefix is served from the warm cache and its first-turn token cost drops ≥80% vs. cold start.

- **Add an adaptive cost guardian that detects burn-rate anomalies** — SECURITY — 4 — M — low — cost
  Why: evidence — 2.2%/h projected to 199% by Wednesday; a static cap won't catch the *rate* anomaly. A guardian learns normal spend-rate per task kind and throttles/alerts on a runaway loop or flake storm.
  Done when: a lane exceeds 3× its task-kind SLO and the guardian throttles it and files a why before the budget is exhausted.

- **Federate the whole fleet: machine registry, shared cards+evidence, one global budget pool** — FEATURE — 4 — L — med — fleet
  Why: evidence — the ask is "every repo and project, every possible thing," and two machines exist. A registry of boxes/models plus shared cards, evidence, and a global budget the fleet bids against auto-routes each chore to the cheapest capable machine.
  Done when: a chore auto-routes to the free JARVIS GPU model (not Claude) because the registry says it's the cheapest that passes the gate, with no per-repo config.

- **Give cards and rubrics canary rollout, A/B, and auto-rollback** — FEATURE — 4 — M — low — experiment
  Why: evidence — the user iterates prompts constantly and a bad rubric currently hits 100% of lanes; "security fixes needed 2-4 rounds." LaunchDarkly-style canary to a lane subset, A/B vs. incumbent, auto-rollback on metric regression.
  Done when: a new reviewer rubric canaries to 10% of lanes and auto-rolls back when its fix-round rate exceeds the incumbent's.

- **wild — Turn every chore into a live self-pricing auction** — FEATURE — 4 — L — med — cost
  Why: wild; fuses the spendable budget, router, and card duels into a market where each ready chore is an auction, bidders (card/local/Claude-tier) quote a token price, and the cheapest proven pass-rate wins; near-misses train the bid model. Evidence: free local models plus a 10x cost target make the cheap/grad­able gradient exploitable.
  Done when: a chore is won by the free JARVIS model at ~0 cost for bidding lowest with a proven pass-rate, and the Board shows the auction.

- **wild — Make Sampo a self-hosting organism that engineers its own defaults** — FEATURE — 5 — L — high — self-tune
  Why: wild; the end-state the "rewrites its own defaults" tweak points at: the trace ledger plus the bench feed a nightly job that rewrites Sampo's ceremony, budget, and routing, gated by the bench so it can't regress. Evidence: the user wants "super recursive" self-improvement and free idle machines to run it.
  Done when: Sampo lands a self-PR that lowers its own measured bench cost, gated by the bench with no human prompt.

- **wild — Make the phone/voice the primary control surface** — FEATURE — 4 — M — med — control
  Why: wild; pushes "without me running a command" to its limit: speak "land that lane," Sampo replies "landed, 3 tokens over," with spoken undo — the full exception inbox and ops plane on a glance, not a read. Evidence: the user files everything from one machine and wants zero-command control.
  Done when: the user says "land the python lane" by voice and Sampo speaks back a one-line verdict plus a spoken undo option.

Answers to earlier brainstorms' questions my lens can take: "Do we have the map of the cheapest model that passes each gate's bar per task kind?" — No; the standing eval (idea 4) is the capability that measures it into that map, and the fleet registry (idea 9) stores it. "Which lead tool calls are the most expensive by tokens?" — unanswerable until the per-turn trace (idea 6) exists; that span schema *is* the capability that answers it.

Next question: what does the multi-operator surface look like — roles, permissions, and human handoffs — since the pack assumes one user but a fleet tool must let a second human act on lanes and hand off a "trust receipt"?
Next question: which external integrations (CI/PR bot, Slack/desk notifications, an OpenRouter/LiteLLM model gateway, code-hosting APIs) does a fully-featured version need so "every repo and every harness" reaches beyond the local box?
