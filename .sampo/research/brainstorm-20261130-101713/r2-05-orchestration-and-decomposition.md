# Brainstorm — lens: orchestration and decomposition

**Answers to open questions (through this lens):** *Lane death to the lead noticing* is an orchestration gap whatever the number. Ideas 4 and 9 bound it with sub-step heartbeats and landable slices. *Lead overhead per sweep vs per lane* can't be separated until the recipe replay in idea 6 logs turns per recipe step.

- **Make the builder emit claims, and verify each claim in parallel** — FEATURE — value 5 — effort M — risk low — category: review
  Why: changes rounds have a p90 of 9, and each round is a full review. The builder exits with a claim list (criterion → file:line → test name). Haiku and the 27B check each claim independently and in parallel. The frontier reviewer sees only unverified or disputed claims, which shrinks its context and turns.
  Done when: the review's input tokens per lane fall by at least 30% on a 50-lane replay, and the changes-asked rate holds or drops.

- **Triage review findings by kind and dispatch each kind to a different specialist** — FEATURE — value 5 — effort M — risk med — category: fix routing
  Why: fix rounds have a p90 of 14. Findings are mixed: lint and format, a missing test, a spec misread, a design flaw. Mechanical findings go to grammar-constrained 27B micro-calls. Spec misreads go back to the planner with the brief diff. Only design findings get a builder session. This goes past "micro-fixes" by routing findings to different stages, not only splitting them.
  Done when: the ledger tags each finding's kind, and full builder sessions per fix round drop on replay.

- **Resolve ambiguity before the build: a spec-question pass answered from the repo and steers** — FEATURE — value 4 — effort S — risk low — category: brief
  Why: assumption: many change requests are spec mismatches, not bugs. A cheap agent lists the brief's open questions. The orchestrator answers each from steers, decisions and the code, and escalates to the user queue only the questions nobody can answer.
  Done when: briefs carry an "answered questions" block, and spec-misread findings fall on 30 held-out tasks.

- **Escalate the sub-step, not the lane** — FEATURE — value 4 — effort M — risk low — category: routing
  Why: today a red escalates the whole session to Sonnet. Instead, the failing sub-step (localize, write test, patch, repair) goes to the bigger model with a fixed 8k packet, and the rest stays on Haiku or the 27B. The cost of an escalation scales with the step, not with a 40k-token lane.
  Done when: frontier tokens per escalated lane drop by at least 50% with no fall in first-pass rate.

- **Learn a stage routing table from the ledger** — FEATURE — value 4 — effort S — risk low — category: routing
  Why: "Haiku first, Sonnet after red" is one rule for every step. Per stage and task shape, record which model's output survived. Route the localizer, the test writer and the patcher separately. The 27B may already win at localization while losing at patching, since its 4/88 score is for whole tasks.
  Done when: `sampo route --explain` prints a stage × model win table with sample counts.

- **Replay decomposition recipes by task shape** — FEATURE — value 4 — effort M — risk med — category: planning
  Why: the ledger holds thousands of tasks. Mine the split patterns that landed first time for each shape (a new verb, a schema migration, a UI state) and seed the planner with the matching recipe instead of planning fresh. This is not auto-split, which only decides whether to split.
  Done when: recipe-seeded tasks show fewer planner turns and an equal or better first-pass rate on replay.

- **Decompose by failing test: one test, one leaf, one small context** — FEATURE — value 4 — effort M — risk med — category: decomposition
  Why: the task already has tests (prove red, then green). Each red test becomes a leaf the 27B solves with only that test's call-graph slice. Leaves merge when all are green. Small contexts avoid the 40k-token slowdown.
  Done when: a local-only arm solving test-leaves passes more exam scenarios than the 4/88 whole-task arm.

- **Use a typed lane blackboard instead of a transcript handoff** — CLEAN — value 3 — effort M — risk low — category: orchestration
  Why: sub-agents pass prose today, and context grows from 3k to 40k tokens. A per-lane structured store holds facts, located symbols, hypotheses tried and verdicts. Each agent reads only the keys it declares.
  Done when: no sub-agent prompt exceeds its declared key budget, enforced by a check.

- **Order sub-commits so each slice can land alone** — FEATURE — value 4 — effort M — risk low — category: landing
  Why: 381 builder reports never returned. If the planner orders slices so each passes the gate on its own, a dead lane still lands its finished prefix through the train.
  Done when: slices that were green when a lane died land without a resume session.

- **Speculatively pre-build the next sub-step on the LAN box** — PERFORMANCE — value 3 — effort M — risk med — category: scheduling (wild)
  Why: while the builder works on step k, the 27B drafts step k+1 (a test or a stub) off the critical path. The builder accepts or discards it with one cheap check. It is CPU-style speculation over tasks.
  Done when: the share of speculative drafts accepted is at least 30% and lane wall time doesn't rise.

- **Decompose until the 27B can solve it** — FEATURE — value 4 — effort L — risk high — category: decomposition (wild)
  Why: the planner splits recursively, and the verifier's predicted solve probability for each leaf is the stop rule. Leaves under the threshold split again or go to a frontier model. Intelligence comes from structure, not size.
  Done when: the distribution of leaf depth is logged, and the local-arm exam score rises as depth increases.

- **Splice hunks across candidates (patch crossover)** — FEATURE — value 3 — effort M — risk med — category: selection (wild)
  Why: CodeMonkeys shows that coverage beats selection. Candidates that each fail different tests may hold complementary hunks. Combine hunks across the shadow lane and the real lane, then test the combinations.
  Done when: on replay, crossover produces a green patch where no single candidate was green, in at least N cases.

- **Auction sub-steps between agents bidding cost × predicted success** — FEATURE — value 3 — effort L — risk high — category: orchestration (wild)
  Why: each model or agent bids the expected cost to land its step, using the ledger's calibrated odds. The orchestrator buys the cheapest expected landed result. This enforces the one-tenth-cost goal by construction.
  Done when: the auction's cost per landed task beats the fixed routing table on a 100-task replay.

- **Self-play alternative splits of past tasks overnight** — FEATURE — value 3 — effort L — risk med — category: planning (wild)
  Why: the 27B re-plans landed tasks three ways and builds them in shadow. The split that wins teaches the recipe library and the planner. Its only cost is idle LAN-box time.
  Done when: the recipe library gains tasks validated by self-play each week.

Next question: What share of change-request findings are spec misreads versus code defects? That decides whether the investment belongs in the brief or the build.
Next question: Does the ledger record which sub-step (localize, test, patch) failed in a red lane, or only that the lane went red?
