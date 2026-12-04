# Brainstorm — lens: bold bets

- **Rewrite the repo so a 27B can work in it** — FEATURE — value 5 — effort L — risk med — category: environment
  Why: The 27B fails 84 of 88 exam scenarios, and the gap is partly the codebase itself. lanes.py is about 3,468 lines, and context grows from 3k to 40k tokens. Every past bet changed the model or the prompt ("small-model mode" gained nothing). None changed the code the model has to read. Splitting large files, adding type hints and one-paragraph module headers shrinks localization and context for every model, including Claude. Assumption: legibility, not reasoning, limits many of the failures.
  Done when: After the refactor of the 10 largest files, the 27B's exam pass rate and Haiku's first-pass rate both rise on a time-split held-out set, with no rise in tokens per landed task.

- **Mine likely invariants from trunk test runs and flag diffs that break them** — FEATURE — value 4 — effort M — risk low — category: verification
  Why: The listed verifiers check tests, specs and reviews. None checks the behaviour trunk already shows. Daikon-style invariants (non-null, ranges, ordering) are mined once at land time. Checking a candidate against them costs no model tokens. This targets the p90 of 9 changes rounds.
  Done when: Replayed over the ledger, invariant breaks flag at least 20% of lanes that later drew a "changes asked" finding, with a false-flag rate under 10%.

- **Replay recorded real usage against every candidate** — FEATURE — value 4 — effort M — risk med — category: verification
  Why: Sampo uses itself (fm doctor, fm next, the drive). Recording real CLI invocations with their outputs gives an oracle the builder can't game, which exam scenarios can't provide.
  Done when: `sampo verify --replay` diffs a candidate's outputs against 200 recorded invocations in under 60 s, off the critical path.

- **Compile tasks to a plan IR and choose stages with a cost model** — FEATURE — value 4 — effort L — risk med — category: orchestration
  Why: Routing, verifier order and best-of-N are each tuned on their own. A query-planner-style optimizer would pick the cheapest plan per task from ledger costs: whether to localize, how many samples, which verifiers, which tier. It goes beyond "one knob" and "lead as a state machine".
  Done when: Offline, the optimizer's chosen plans cut predicted cost per landed task by at least 15% on the past 30 days of ledger replay at equal landed rate.

- **Repair the failing hunk only, found by delta debugging** — PERFORMANCE — value 4 — effort S — risk low — category: fix rounds
  Why: Today each fix round is a full builder session (p90 of 14 rounds). ddmin over a red candidate's hunks isolates the minimal breaking subset, and only that hunk is regenerated, by the 27B when a hard oracle exists.
  Done when: The median fix-round tokens fall by at least 40% on replayed red lanes, with the same pass rate.

- **Cold-start the verifier for new repos from public review data** — FEATURE — value 3 — effort M — risk med — category: generality
  Why: A ledger verifier only helps repos that already have a ledger. Pretraining the LoRA on open code-review datasets (filtered for licence and post-cutoff contamination), then fine-tuning on the repo's own ledger, makes the verifier useful on day one.
  Done when: On a repo with fewer than 50 lanes, the pretrained verifier's AUROC for "changes asked" beats the ledger-only verifier by at least 0.05.

- **Bake off local models per stage, with a mixture-of-experts model for act turns** — PERFORMANCE — value 4 — effort S — risk low — category: local models
  Why: Cold calls take 168–235 s and every turn slows as context grows. One dense 27B does every job. A mixture-of-experts model with about 3B active parameters could handle parsing and act turns while the dense model verifies. Assumption: jarvis has the memory to hold both.
  Done when: A per-stage table of parse rate, latency and accuracy picks a model for each stage, and act-turn p50 latency drops by at least 3×.

- **Add symbolic execution as a verifier for small pure functions** — FEATURE — value 3 — effort M — risk low — category: verification
  Why: Property tests are already listed. Bounded symbolic search (CrossHair-style for Python, Kani-style for Rust) finds counterexamples with zero model cost on the cargo and python cards.
  Done when: On replayed accepted-then-reverted lanes, it finds a counterexample in at least 1 of 10, and adds under 30 s to the off-path verify step.

- **Treat the user's own later edits to Sampo's code as labels** — FEATURE — value 4 — effort S — risk low — category: labels
  Why: Drops and corrections are already weighted. Silent human rewrites of landed lines within 14 days are a quieter signal: an escaped flaw the reviewer passed. git blame over the survival window finds them for free.
  Done when: The ledger shows a "human-touched within 14 d" label per landed lane, and the verifier's error on those lanes is reported separately.

- **Distil from the frontier only where the 27B is unsure (active learning)** — FEATURE — value 5 — effort M — risk med — category: learning — wild
  Why: LoRA corpora are built from whatever lanes happen to run. Spending a small, capped Claude budget only on the turns where the 27B's log-probs or its step verifier collapse buys the most informative labels per dollar. This needs the user's yes before any Claude spend.
  Done when: With the same label budget, the uncertainty-picked LoRA beats a randomly picked LoRA on the time-split exam.

- **Gate every commit, human or agent, on a legibility score** — CLEAN — value 3 — effort S — risk med — category: environment — wild
  Why: This keeps the gains of idea 1. The score combines file length, untyped public APIs, missing module headers and the 27B's measured localization recall for the touched files. It is a warning only at first.
  Done when: `fm doctor` prints the repo's legibility trend, and a commit that drops it by more than 2% shows a named reason.

- **Let jarvis rewrite modules clean-room overnight and keep only smaller equivalents** — CLEAN — value 3 — effort L — risk high — category: simplification — wild
  Why: The repo has 10,127 files and a sweep playbook. Overnight, the 27B re-implements one module from its tests alone. It proposes the rewrite only if every test, replay and invariant passes and the rewrite is strictly smaller. Simpler code also makes later work easier for every model.
  Done when: One night yields at least one proposed rewrite that passes all verifiers with 20% fewer lines and is accepted on review.

Next question: Of the exam scenarios the 27B fails, how many fail at localization (it never opens the right file) rather than at the edit? That ratio decides between refactoring the repo for legibility and training the model.
Next question: How often does the user hand-edit Sampo-landed code within two weeks, and in which files? That is a label source no one has counted.
