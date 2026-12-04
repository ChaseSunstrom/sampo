# Brainstorm — lens: test-time compute for small models

- **Prune sampled candidates early by sequential halving** — PERFORMANCE — value 5 — effort M — risk low — category: select
  Why: S* reaches its gain with 16 samples, but cold calls take 168–235 s and context grows from 3k to 40k tokens, so 16 full rollouts on the LAN box are too slow. Instead, start 8 candidates. After each stage (parses, compiles or typechecks, the target test runs), keep only the better half. Most of the compute then goes to the survivors.
  Done when: on 30 replayed shadow tasks, best-of-8 with halving matches plain best-of-8 pass rate within 2 points using ≤45% of the LAN-box tokens.

- **Fit a pass@N curve per task class and pick N from it** — FEATURE — value 4 — effort S — risk low — category: observability
  Why: the pack notes "almost no cost-matched comparisons." The ledger can record, for each task shape, the pass rate at N = 1, 2, 4, 8 from shadow runs. Fitting that curve lets `select` stop at the knee for each class instead of using a fixed N. This assumes shadow lanes can log each sample's verdict.
  Done when: `sampo select --explain` prints the chosen N together with the curve it was read from, and N differs across at least 3 classes.

- **Sample plans cheaply, then execute only the best one** — FEATURE — value 4 — effort M — risk med — category: build
  Why: Agentless's fixed pipeline costs USD 0.70 per issue. A plan is about 300 tokens, while an execution grows to 40k. Generate 8 short plans on the 27B, rank them with Haiku plus a localisation-overlap score, and execute only the top plan (or two). This moves best-of-N to the stage where it is cheap.
  Done when: on the exam, plan-best-of-8 followed by one execution beats a single unplanned run on pass@1 at ≤1.3× the tokens.

- **Select by consensus among candidates (minimum Bayes risk on diff ASTs)** — FEATURE — value 4 — effort S — risk low — category: select
  Why: CodeMonkeys loses 12 points at selection. Its ensemble selector recovered most of them, and MBR (picking the candidate most like the others) needs no trained model, so it works before the LoRA verifier exists. Use it as a tie-breaker when tests can't separate candidates.
  Done when: on recorded multi-candidate runs, MBR plus tests selects the passing patch more often than tests alone, measured against the oracle.

- **Branch only at uncertain tokens** — PERFORMANCE — value 3 — effort L — risk med — category: build — wild
  Why: assumption: Sampo serves the 27B through an inference server that supports logprobs and prefix-shared forking. Instead of N independent rollouts, fork only where token entropy spikes (which file to edit, which API to call). Every branch then reuses the shared KV prefix, which builds on the warm-prefix ideas.
  Done when: forking at entropy spikes reaches the same coverage as independent N=8 sampling with ≤40% of the generated tokens on 20 tasks.

- **Cap or extend the 27B's thinking budget per step** — PERFORMANCE — value 4 — effort S — risk low — category: build
  Why: the s1 result showed that budget forcing (truncating thinking, or appending "Wait" to extend it) scales accuracy with compute. The current small-model mode did nothing (9/129 vs 8/129) because it only shortened prompts and never tuned reasoning length. Give localisation and diagnosis long thinking, and give act turns near-zero thinking, which should also help the 89.1% parse rate.
  Done when: the act-turn parse rate is ≥95% and diagnosis-step accuracy improves on the exam, with total tokens flat.

- **Ground every self-critique in execution output** — FIX — value 4 — effort S — risk low — category: fix
  Why: R2E-Gym found that execution-free verification alone plateaus at 42–43%. Ungrounded reflection lets a small model talk itself out of correct code. Allow a revise turn only when it quotes a failing test line, a stack frame or a typecheck error, and drop any critique that has none.
  Done when: in shadow lanes, revise turns without an execution anchor are zero, and the fix-round success rate is no lower than before.

- **Typecheck or lint each edit before the next turn** — FEATURE — value 4 — effort S — risk low — category: build
  Why: each fix round is a full builder session plus a review (p90 of 14 fix rounds). A sub-second compiler or linter check after each edit catches errors while they are cheap, through the stack-card gate commands, so it works in any language.
  Done when: shadow-lane diffs reaching review have zero compile or lint errors, with added wall time under 3%.

- **Generate property-based tests as a second verifier** — FEATURE — value 3 — effort M — risk med — category: verify
  Why: distinguishing tests only help when candidates disagree. Properties (round-trip, idempotence, invariants) help even with one candidate. The 27B can draft them during the 65 h review wait, so they stay off the critical path.
  Done when: on planted-bug scenarios, property tests catch at least 10% of bugs that the task's own tests miss.

- **Diversify samples by varying the brief, not the temperature** — FEATURE — value 3 — effort S — risk low — category: build
  Why: assumption: temperature samples from a 27B tend to fail in the same way. Vary each sample's context instead (different retrieved exemplars, lesson subsets, localisation hints) to widen coverage. This draws on Sampo's own assets: recall, cards and past diffs.
  Done when: oracle coverage at N=8 improves over temperature-only N=8 by at least 5 points on replayed tasks.

- **Run tree search over edits with test-scored nodes, off the critical path** — FEATURE — value 4 — effort L — risk med — category: night
  Why: SWE-Search reports +23% relative. No existing idea in the pack searches over edit sequences. Run a shallow beam (width 3, depth 4) where each node's value is tests passed plus the typecheck result, and run it only on deferred or queued tasks overnight.
  Done when: overnight tree search lands more first-pass-accepted drafts than overnight best-of-16 at equal LAN-box GPU hours.

- **Bank unused LAN-box hours as compute credit for the hardest tasks** — FEATURE — value 3 — effort M — risk low — category: scheduling — wild
  Why: local inference is never allowed at 100% and the LAN box has idle time. Idle hours earn credit that the router spends on tasks predicted to need many fix rounds. Since that compute is otherwise wasted, the marginal cost is zero.
  Done when: the ledger shows each spend tied to a predicted-hard task, and those tasks' fix rounds fall against an unmatched baseline.

- **Generate edits as AST operations so every sample parses** — FEATURE — value 3 — effort L — risk high — category: build — wild
  Why: tool-call JSON breaks 10.9% of the time, and freeform diffs fail to apply on top of that. Constrain each sample to a small grammar of tree edits (rename, insert function, replace body), checked by tree-sitter, so no sample is wasted on syntax. This goes further than tool-call grammars because it covers the edit itself.
  Done when: in shadow lanes, 100% of sampled edits apply and parse, and the 27B's solo exam score rises above 4/88.

- **Show the live selection race in the web UI** — FEATURE — value 2 — effort S — risk low — category: delight — wild
  Why: UI, delight and observability are thin in the pack. Show each candidate as a lane that dims when pruned, with its stage verdicts appearing as they arrive. This makes test-time compute visible and helps debug the selector.
  Done when: the web UI shows candidates, pruning stages and the winner's reasons for a real shadow task, in a before-and-after screenshot.

Next question: Does the LAN box's inference server expose logprobs, parallel sampling and prefix-shared KV forking, and what is its measured throughput at batch 8 versus batch 1?
Next question: For tasks that needed fix rounds, was the first-pass failure a planning error, a localisation error or an execution error? That decides which stage should get the extra samples.
