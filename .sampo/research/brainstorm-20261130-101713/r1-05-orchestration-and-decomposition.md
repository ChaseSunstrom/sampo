# Brainstorm — lens: orchestration and decomposition

Earlier questions my lens can answer:
- **Salvage from the 381 unreturned reports:** with checkpointed sub-steps (idea 5), salvage stops being a forensic question. Each finished sub-step is already committed and tested.
- **Lead model vs Haiku agreement:** idea 9 measures this directly.

---

- **Precompute localization and repro while a task waits in the queue** — FEATURE — value 5 — effort M — risk low — category: decomposition
  Why: the 27B model is too slow for the critical path, but queued tasks wait hours, and review p90 is 65 h. Agentless shows a fixed localize → repair → validate pipeline is cheap at USD 0.70 per issue. The 27B runs localization (ranked files and symbols), a failing repro test and an edit sketch at queue time, then attaches them to the brief. The builder starts with a 3k focused context instead of exploring.
  Done when: on shadow-paired tasks, builders given the precomputed brief use ≥25% fewer turns and have equal or better first-pass accept. The lever dies if the turn drop is under 10%.

- **Replace the local agent loop with grammar-constrained micro-calls** — FIX — value 4 — effort M — risk med — category: local reliability
  Why: act-turn parse rate is 89.1% against a 95% gate. "Small-model mode" changed prompts, not decoding. GBNF or JSON-schema constrained decoding forces valid output. Each call is one bounded job ("rank these 20 files", "emit one unified-diff hunk for this function"), not a tool-using loop.
  Done when: parse rate is ≥99% on the same exam turns with no loss in task score.

- **Turn review findings into parallel micro-fixes, not a full fix session** — FEATURE — value 5 — effort M — risk med — category: fix stage
  Why: fix rounds have p90 14, and each is a full builder session plus a review. The orchestrator splits findings into independent items, each with its own failing check. Cheap sub-agents fix them on a ≤4k context slice. Only the items touched get re-reviewed.
  Done when: median tokens per fix round fall ≥40% on the ledger, and the re-review accept rate holds.

- **Generate distinguishing tests to select among N cheap drafts** — FEATURE — value 5 — effort L — risk med — category: selection
  Why: CodeMonkeys loses 12 points at selection, and S* selects with distinguishing tests. Off the critical path, the 27B drafts N diffs for queued S-size tasks. Haiku writes tests where the drafts disagree, and execution picks the winner. The builder receives a winning draft to verify instead of a blank lane.
  Done when: drafted tasks land with fewer builder turns than undrafted ones, cost-matched, across 50 shadow tasks.

- **Train a ledger outcome model to rank candidates and route tasks** — FEATURE — value 4 — effort L — risk med — category: verifier
  Why: SWE-Gym's ORM gives +11 points, and LoRA beat full fine-tuning. The ledger already labels trajectories (first-pass accept / changes / red train / reverted). Train a LoRA on the 27B, on jarvis, at night. It scores drafts and predicts fix-round risk before the build.
  Done when: on held-out ledger lanes, the ORM predicts "changes asked" with AUC ≥0.75.

- **Shard lane context so no sub-agent sees more than 8k tokens** — PERFORMANCE — value 4 — effort M — risk med — category: context
  Why: context grows from 3k to 40k tokens over a lane, so every turn slows, worst on local models. The orchestrator holds the plan and hands each step a fresh, bounded slice (relevant hunks, test, decision log). Lane history is never replayed.
  Done when: p90 turn latency on long lanes falls ≥30% with the same accept rate.

- **Auto-split tasks whose ledger shape predicts many fix rounds** — FEATURE — value 4 — effort M — risk low — category: planning
  Why: changes rounds have p90 9. Fit fix-round count against task features (files touched, layers crossed, verbs in the title). Over a threshold, the planner splits the task into a contract task (interfaces and tests) plus implementation tasks.
  Done when: split tasks show a lower mean fix-round count than matched unsplit history.

- **Have the planner emit an interface-and-test contract before builders start** — FEATURE — value 4 — effort M — risk low — category: decomposition
  Why: test-first already exists. The extension is for L tasks: stubs plus acceptance tests become a typed contract. Parallel builders fill disjoint stubs, merge conflicts drop, and review checks against the contract.
  Done when: L tasks built this way merge with zero cross-lane conflicts in a 10-task trial.

- **Measure Haiku agreement on sampled lead decisions and demote where it agrees** — PERFORMANCE — value 3 — effort S — risk low — category: routing
  Why: an open question from earlier brainstorms. Replay 200 lead decisions offline through Haiku (allowed without a yes) and record agreement for each decision type. Types with ≥95% agreement move to Haiku.
  Done when: an agreement table exists for each decision type, and the lead's cost per landed task drops for the demoted types.

- **Diagnose before escalating: pick a new decomposition before a bigger model** — FEATURE — value 3 — effort S — risk low — category: escalation
  Why: T-8884 escalates the model after fix round 2. Often the cause is scope, not intelligence. The orchestrator classifies the failure (wrong file, missing context, spec ambiguity, hard reasoning), and only "hard reasoning" escalates.
  Done when: escalations fall ≥30% while time-to-land holds.

- **Run an overnight local tournament over the whole deferred queue** — FEATURE — value 4 — effort M — risk med — category: wild
  Why: wild. Jarvis is idle at night. The 27B drafts every deferred and blocked-free task, a distinguishing-test bracket picks winners, and the morning lead sees "pre-built, awaiting verify".
  Done when: ≥20% of morning picks start from an overnight draft that passes its tests.

- **Replay landed tasks as a self-curriculum for the ORM and the decomposer** — FEATURE — value 4 — effort L — risk med — category: wild
  Why: wild. Mask the landed diff, run the 27B pipeline, and compare against the landed result. This gives an endless, repo-specific, uncontaminated exam that sidesteps the SWE-bench illusion. It feeds idea 5 and the split model.
  Done when: there is a nightly replay score per decomposition strategy, trended on the site.

- **Run a debate orchestrator: two cheap builders, one Haiku judge, on contested specs** — FEATURE — value 3 — effort M — risk med — category: wild
  Why: wild; assumption: ambiguous specs drive changes rounds. When the spec-ambiguity score is high, two cheap agents draft opposing interpretations as tests. The judge, or the user's steers, picks one before any code is written.
  Done when: the changes-round rate on flagged tasks falls below the unflagged baseline.

- **Checkpoint every sub-step as a commit so lane death loses at most one step** — FIX — value 4 — effort S — risk low — category: reliability
  Why: 381 builder reports never returned. Under decomposition, each finished step is committed with its passing check, so a resume starts at the failed step.
  Done when: the work lost per dead lane is ≤1 step on average across the next 50 deaths.

Next question: Of landed tasks, what fraction of builder turns were spent on localization and exploration versus editing? That sets the ceiling for queue-time precompute.
Next question: How long does a typical task sit in the queue before a builder starts, and is that window long enough for N local drafts on jarvis?
