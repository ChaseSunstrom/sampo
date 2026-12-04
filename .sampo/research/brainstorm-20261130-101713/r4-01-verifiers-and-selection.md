# Brainstorm — lens: verifiers and selection

- **Run every candidate's own tests against every other candidate (dual-agreement matrix)** — FEATURE — value 5 — effort M — risk low — category: selection
  Why: CodeMonkeys loses 12 points at selection, not generation. Builders already write tests (test-first, `sampo task prove`). An N×N matrix ranks each candidate by the peers' tests it passes and by how many peers its tests kill. This adds no generation cost, because the tests already exist. The idea is CodeT-style dual agreement, which earlier ideas named only as clustering.
  Done when: on replayed shadow-vs-real pairs, matrix-pick accuracy against ledger survival beats single-score pick, using `sampo select --explain`.

- **Judge the delta between two candidates, not each candidate** — FEATURE — value 5 — effort S — risk low — category: local judge
  Why: the 27B slows as context grows from 3k to 40k, and its parse rate is 89%. The diff between two candidates is usually a few hunks, which fits under 4k. Pairwise comparison over the delta, plus the execution trace where the two diverge, keeps the local judge inside its fast regime.
  Done when: median judge prompt is under 4k tokens and pairwise accuracy on ledger pairs is at least whole-diff accuracy.

- **Require diff coverage: every added line executed by some test** — FEATURE — value 4 — effort S — risk low — category: execution verifier
  Why: red-then-green proves one test flips but says nothing about untested hunks. Fix rounds have a p90 of 14. Assumption: uncovered new lines correlate with review findings. The check is cheap and deterministic, and it adds no model tokens.
  Done when: the select stage reports uncovered added lines per candidate, and a ledger replay shows that uncovered-hunk lanes draw more changes requests.

- **Ablate hunks: drop each one and rerun the touched tests** — FEATURE — value 4 — effort M — risk low — category: scope verifier
  Why: a hunk whose removal changes no test result is either dead weight or unverified behaviour, and both are classic review findings. This only runs touched tests, which respects the no-full-suite rule.
  Done when: hunks with no effect are flagged in the selection receipt, and the Occam tie-break uses the count of necessary hunks.

- **Penalise unbriefed public-API changes with a static semantic diff** — FEATURE — value 3 — effort S — risk low — category: scope verifier
  Why: the behavioural blast-radius diff exists, but signature, export and schema changes can be caught statically for zero tokens. Any change not named in the brief counts against the candidate.
  Done when: in the exam, a candidate that renames an unbriefed export loses selection to an otherwise equal one.

- **Make selection flake-aware** — FIX — value 4 — effort S — risk low — category: reliability
  Why: about 40 test classes are red on trunk, and there are 95 train reds. A flaky test silently decides between candidates. When candidates disagree on a test, rerun it k times and drop tests whose verdict varies from the selection signal.
  Done when: every selection receipt lists the excluded flaky tests, and a seeded flake no longer changes the pick.

- **Run a per-task decoy before trusting a pick** — FEATURE — value 4 — effort M — risk med — category: verifier calibration
  Why: planted bugs test the reviewers in general, but they don't tell you whether this task's verifier stack can tell right from wrong. Have the 27B mutate the top candidate into a plausible wrong patch. If the stack can't reject the decoy, the pick is marked unverified and routed up.
  Done when: the decoy rejection rate is logged per task, and tasks whose stack failed the decoy show a higher changes rate in the ledger.

- **Stop running verifiers when no outcome could change the pick (value of information)** — PERFORMANCE — value 3 — effort M — risk low — category: cost
  Why: this goes beyond a learned cascade order. Before each verifier runs, compute whether any outcome it could return would flip the decision. If not, skip it. That pays for verification under the cost-per-landed-task cap.
  Done when: the verifier calls per selection fall by 30% or more, with no drop in pick accuracy on replay.

- **Gate selection on whether verifiers agree with each other** — FEATURE — value 3 — effort S — risk low — category: confidence
  Why: the execution verifier, the ORM and the delta-judge can each be confident while disagreeing. A per-task agreement score is a free uncertainty signal that feeds the abstain band, and it needs no new model.
  Done when: low-agreement picks are measurably less likely to survive in a temporal holdout.

- **Penalise candidates whose tests weaken trunk's assertions** — SECURITY — value 3 — effort S — risk low — category: anti-gaming
  Why: this is a narrower and cheaper check than general test-gaming detection. It compares the asserted predicates and counts before and after for tests touched by the diff, using AST, not a model.
  Done when: a candidate that loosens an `assertEqual` to `assertTrue` is ranked last.

- **Wild: let the losing candidate review the winner** — FEATURE — value 4 — effort M — risk med — category: critique
  Why: a candidate that solved the task another way knows exactly where the winner's approach is fragile. Its critique is grounded in a real alternative rather than a generic lens. This runs on the 27B during the review wait.
  Done when: findings from the loser's critique that later match real review findings exceed the precision of a generic Haiku pre-check.

- **Wild: keep the runner-up as a hot spare after landing** — FEATURE — value 3 — effort M — risk med — category: recovery
  Why: fix rounds are full sessions. If the landed pick is reverted or draws an escaped-bug report inside the survival window, auto-propose the rebased runner-up first, before any new builder session.
  Done when: in replay, at least one reverted lane's replacement comes from a stored spare with no builder turn.

- **Wild: run selection as a court record** — FEATURE — value 3 — effort M — risk low — category: explainability / UI
  Why: every pick writes its evidence: the matrix, delta traces, the decoy result and the excluded flakes. Later outcomes then annotate which piece of evidence was wrong, so verifiers are retrained on their specific mistakes and the web UI can show "why this candidate won, and was it right."
  Done when: `sampo why T-NNNN` shows the selection evidence and its post-survival verdict.

Next question: In the ledger, how often did the shadow lane and the real lane both pass their own tests yet differ in behaviour? That caps what any selector can gain over "take the real lane".
Next question: How many trunk tests are flaky today? That decides whether execution-based selection is trustworthy before any learned verifier.
