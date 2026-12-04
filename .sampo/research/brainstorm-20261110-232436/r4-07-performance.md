# Brainstorm — lens: performance

- **Route the reasoning preflight by model, not by guess** — PERFORMANCE — 5 — M — med — routing
  Why: T-4169 and the session diagnosis demand "cheap ... think through the problem." The preflight is the hottest new path; a static frontier turn is the cost killer. A local model answers "what is the user's real goal / what will they next say?" in <2s; route to frontier only when the local answer is low-confidence or the task is L. Evidence: 97% of steers had the answer already in-context.
  Done when: on 20 replayed steer moments, the preflight uses ≤1 local call and ≥80% match the frontier's call; per-task cost drops ≥30%.

- **One preflight, not five** — PERFORMANCE — 5 — M — med — routing
  Why: The "ideas so far" list already has "reasoning preflight," "pre-send gate," "user-ghost replay," "tiered pre-verification ladder," and "context compaction" — five overlapping pre-action passes. Folding them into a single cached probe (one local-model call, result reused across send/verify/predict) removes 4x the latency. Evidence: the diagnosis says the gap is "exists, used and effective," not more gates.
  Done when: a `sampo trace` shows exactly one preflight call per reply; total pre-action latency ≤2s on a local model.

- **Speculative gate fan-out with early-kill** — PERFORMANCE — 4 — M — med — merge-train
  Why: The merge train runs gates serially; T-4113 shows a criterion edit is judged on runs of its own command. Fanning out independent gates (tests, lint, type-check, probe) in parallel and killing the rest the moment one fails cuts median land time. Evidence: "slow path" is an explicit user ask; the train is the critical path.
  Done when: median task-to-land time drops ≥40% on the held-out corpus; no regression in gate coverage.

- **Cache repo state per commit, invalidate on diff** — PERFORMANCE — 4 — S — low — caching
  Why: Every lane startup re-reads and re-indexes the repo. Caching tree-sitter structures, LSP indices, and test-module maps per commit (key = HEAD) makes lane startup O(diff), not O(repo). Evidence: T-0788 (LSP blast radius) and T-0365 (fm map) both need this; the pack lists 9306 files.
  Done when: a warm lane starts in ≤3s on a 10k-file repo; cache hit rate ≥90% on repeated tasks.

- **Incremental test selection from diff, not full suite** — PERFORMANCE — 5 — M — med — tests
  Why: The pack shows `plugin/tests/e2e/roundtrip.py` and `bench_hooks.py` running on every merge. Selecting only tests that touch files in the diff (via tree-sitter + import graph) cuts the common-path test time by an order of magnitude. Evidence: user asks for "speed, efficiency, cost ... not just simple things, but genuinely good, groundbreaking."
  Done when: on 50 real tasks, incremental selection covers ≥95% of the same failures as full suite, at ≤20% of the time.

- **Warm-context lane startup** — PERFORMANCE — 4 — S — low — lanes
  Why: Each new lane re-bootstraps the model context (system prompt, repo map, standing steers). Pre-loading a shared context snapshot per commit means a new lane starts with the model already "in the room." Evidence: T-0792 (fork from planner session) hints at this; the pack's 4-lane Board shows lane churn.
  Done when: a new lane's first token is emitted ≤5s after the trigger, vs. current ~30s.

- **Local-model best-of-N with early verifier kill** — PERFORMANCE — 5 — M — med — local-model
  Why: T-4168 wants local models to do real work. Running N=3 local attempts in parallel, with a hard verifier (test pass + probe) that kills the remaining attempts the moment one passes, gets frontier-quality at local speed. Evidence: "use local models ... measure their performance and keep improving sampo massively so it allows them to reach your capability."
  Done when: on 30 S/M tasks, ≥70% pass the verifier on the best local attempt; median time ≤2x a single frontier attempt.

- **Distill frontier traces into cached local prompts, not weights** — PERFORMANCE — 5 — L — high — local-model
  Why: Fine-tuning is expensive and slow. Instead, capture the frontier model's successful reasoning traces for a task class, compress them into a ~2k-token "scaffold prompt," and cache it per task-class-per-repo. The local model reads the scaffold and reaches frontier quality on narrow tasks. Evidence: T-4168, T-4169, and the diagnosis ("distilling the frontier model's traces into the small model's context").
  Done when: on 20 replayed tasks, a local model + scaffold passes the verifier ≥60% of the time, vs. ≤20% without.

- **Cost-aware scheduler ranks the queue by expected cost** — PERFORMANCE — 4 — M — med — scheduling
  Why: The queue is currently FIFO by dependency. A scheduler that estimates each task's cost (local vs. frontier, N attempts, gate count) and ranks by (value/cost) maximizes throughput per token. Evidence: user asks for "efficiency, cost"; the pack shows 2418 tasks in `.sampo/tasks/`.
  Done when: on a 50-task backlog, the cost-aware order finishes ≥20% more tasks in the same token budget.

- **Speculative context compaction on session length** — PERFORMANCE — 3 — M — med — context
  Why: T-4169's root is session length degrading work. Compacting the context (summarizing closed tasks, dropping stale evidence) *before* the model hits the wall, not after, keeps reasoning quality flat. Evidence: "a session's length doesn't degrade the work" is an explicit user ask.
  Done when: on a 50-turn session, the model's steer-catch rate on turn 50 is within 10% of turn 5.

- **wild — Self-attack cost regression test** — PERFORMANCE — 4 — M — med — meta
  Why: Sampo's own codebase is the first benchmark (already listed). Add a nightly "chaos session" where a local model replays yesterday's session and *attacks* the cost profile: it finds the 3 most expensive paths and files a performance task. This turns cost reduction into an autonomous, self-directed loop. Evidence: "keep improving on them" and the Genesis rule that the tower advances itself.
  Done when: nightly chaos files ≥1 cost-reduction task per week; per-task cost trend is downward over 4 weeks.

- **wild — Live cost-per-reply meter with self-throttle** — PERFORMANCE — 4 — S — low — UI
  Why: The user asked for "cost ... not just simple things." A live number at the top of every reply ("this reply: 1.2k tokens, $0.03") makes cost *visible*. Sampo self-throttles: if the session's running cost exceeds a user-set budget, it degrades to local-model-only and says so in one line. Evidence: "show a live cost per finished task number at the top of every reply" is already listed; this extends it to per-reply and adds the throttle.
  Done when: every reply shows the cost; when the budget is hit, the next reply uses only local models and says "budget hit, degraded."

- **wild — Sampo predicts the cost of a task before starting it** — PERFORMANCE — 3 — M — med — forecasting
  Why: Before a lane starts, a local model estimates the task's expected cost (tokens, time, attempts) from its diff size, task kind, and history. If the estimate exceeds the task's value, Sampo re-plans (decompose, use local, skip) *before* spending. Evidence: "predict-and-preempt cost before spend" is listed; this is the execution.
  Done when: on 30 tasks, the cost estimate is within 2x actual ≥70% of the time; ≥5 tasks are re-planned before starting.

- **Batch guard checks with a single model call** — PERFORMANCE — 3 — S — low — guards
  Why: T-4162 shows the guard's parse-failures are a separate counter, but the guard still runs per-command. Batching 5–10 commands into one guard-model call (with a structured output per command) cuts guard overhead by 5–10x. Evidence: "106 of 6" parse gaps; the guard is on the critical path of every autonomous act.
  Done when: guard latency per batch of 10 commands is ≤1x a single guard call; no increase in false positives.

- **Adaptive wave size from live machine pressure** — PERFORMANCE — 3 — S — low — scheduling
  Why: T-4111 and the pack's CPU panel show load varies. A fixed wave size (4 lanes) wastes capacity when the box is idle and thrashes when it's hot. Reading the machine-wide load (the user already asked for this) and scaling wave size between 1–8 lanes maximizes throughput. Evidence: "machine-wide load acts" is an explicit user ask; the Board shows CPU by work kind.
  Done when: on a 4-hour run, adaptive wave size finishes ≥15% more tasks than fixed 4-lane at the same token budget.

Next question: What is the current p95 latency of a single frontier-model call on the user's box, and what is the p95 latency of the best available local model — the ratio determines whether best-of-N with early-kill is actually faster than one frontier call.
Next question: Is the merge train's gate execution the critical path, or is it the model inference; if it's the model, does speculative fan-out need to fan out *model calls* rather than *gates*?
