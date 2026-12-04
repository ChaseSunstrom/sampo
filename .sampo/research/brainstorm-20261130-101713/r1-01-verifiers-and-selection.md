# Brainstorm — lens: verifiers and selection

**Answer to an earlier question (verifier lens):** *Of the 381 unreturned reports, how many lanes had committed work that passed its tests?* Run the task's own `prove` and the ledger verifier (idea 1) over those lanes' last commits, offline on the LAN box. Lanes that pass become salvage candidates for review, not reruns. This costs no Claude tokens.

- **Train a ledger outcome verifier on the 27B with LoRA** — FEATURE — value 5 — effort L — risk med — category: verifier
  Why: SWE-Gym's verifier trained on the agent's own trajectories lifted 20.6% to 32.0%, and LoRA beat full fine-tuning. Sampo's ledger is already labelled: accepted first time, changes asked, train red, or reverted. The verifier plugs in between build and review and scores each diff. Review already waits hours (p90 65 h), so a slow local call costs no wall time.
  Done when: on held-out ledger lanes, the score predicts "changes asked" with AUC ≥ 0.75.

- **Replay the verifier offline against every past fix round before shipping it** — FEATURE — value 5 — effort S — risk low — category: kill-test
  Why: this is the cheapest experiment that could kill idea 1. Score each round-0 diff and count the later fix rounds the verifier would have flagged. It costs zero Claude tokens.
  Done when: a report states the share of fix-round lanes flagged at round 0 and the false-flag rate on first-time accepts.

- **Select between the real lane and its shadow lane with distinguishing tests** — FEATURE — value 4 — effort M — risk med — category: selection
  Why: shadow lanes already produce a free second candidate. S* selects with tests generated where two candidates' behaviour differs. CodeMonkeys lost 12 points to selection, not generation. This plugs in at "select", before review.
  Done when: on exam scenarios where both candidates exist, the picked one passes at least as often as an oracle-free "always the real lane" baseline, and wins at least once.

- **Combine execution and execution-free verdicts into one calibrated score** — FEATURE — value 4 — effort M — risk low — category: hybrid
  Why: in R2E-Gym, either verifier alone plateaus at 42–43%, and the hybrid reaches 51%. The execution side is `prove` red/green plus targeted tests. The execution-free side is the five-lens review rubric and idea 1's score. Logistic weights would be fitted on ledger outcomes.
  Done when: the hybrid score's Brier score on held-out lanes beats each component alone.

- **Gate tests by mutation, not only red-then-green** — FEATURE — value 4 — effort S — risk low — category: test strength
  Why: assumption: weak tests pass `prove` and then fail at review or on the train, which shows up as 95 train reds and fix p90 14. The gate mutates only the changed lines, needs no model and stays off the hook path. A surviving mutant goes back to the builder in the same session.
  Done when: tasks with mutation score < 60% are blocked with the surviving mutants listed, and their later fix-round rate is measured against the rest.

- **Map each done-when criterion to a test that names it before the builder exits** — FIX — value 4 — effort S — risk low — category: spec check
  Why: the T-8860 batch was dropped because its verify commands named `test_lanes`, which had none of the classes. A static check catches this before review is ever reached.
  Done when: a criterion whose verify command matches no collected test fails the build stage with the missing name.

- **Pre-check the top 20 change-request classes with Haiku before review** — FEATURE — value 4 — effort M — risk low — category: pre-review
  Why: changes rounds have a p90 of 9. Mining the ledger's change requests into a checklist, then having Haiku or the local model run it on the diff, should repay its tokens if it removes one review round.
  Done when: the first-review accept rate rises against the previous 7 days at equal or lower tokens per landed task.

- **Measure the reviewer as a verifier against outcome survival** — CLEAN — value 4 — effort S — risk low — category: calibration
  Why: assumption: some change rounds are reviewer false positives. Compare each review verdict with later reverts, escaped bugs and train reds, all signals Sampo didn't author, per the steer. Lenses with low precision get tuned down.
  Done when: each lens has a precision/recall row in `fm doctor` output.

- **Constrain local tool calls with a grammar and validate them by schema** — FIX — value 4 — effort S — risk low — category: format verifier
  Why: the parse rate is 89.1% against a 95% gate. Guided decoding (GBNF or JSON schema) plus a cheap schema check before execution should make format failures nearly impossible. This is a verifier at the token level.
  Done when: the shadow-lane parse rate is ≥ 99% over 200 act turns.

- **Escalate the model only when cheap verifiers disagree** — PERFORMANCE — value 4 — effort M — risk med — category: routing
  Why: routing today escalates after a red, and the fix-round cap is T-8884. Under this idea, a Sonnet call happens only when mutation, hybrid score and pre-review checklist split. That spends money where uncertainty is, not after a failure.
  Done when: Sonnet calls per landed task fall while the first-pass rate holds.

- **Run a nightly breaker on the 27B against accepted diffs** — FEATURE — value 4 — effort M — risk low — category: wild adversary
  Why: wild. Idle LAN-box hours could go to writing tests that try to break recently landed code. Each break becomes a redacted eval case (feeds T-0035) and a negative training label for idea 1.
  Done when: the breaker files at least one confirmed regression test per week, or reports dry.

- **Weight verifiers by their track record** — FEATURE — value 3 — effort M — risk med — category: wild ensemble
  Why: wild. Each verifier (reviewer lenses, the ORM, mutation, the local judge) "stakes" a probability on every lane, and its weight updates by Brier score as outcomes land. The CodeMonkeys ensemble selector recovered 66.2% from 57.4%.
  Done when: the ensemble beats the best single verifier on 30 days of ledger outcomes.

- **Retrain the verifier on its own misses** — FEATURE — value 3 — effort L — risk high — category: wild self-play
  Why: wild. Lanes the verifier scored high but that were later reverted (and the reverse) go into a LoRA refresh each week. This is active learning, so the 27B gets better at judging this repo specifically, which a frontier model call cannot do.
  Done when: the week-over-week AUC on fresh lanes rises for 3 consecutive refreshes.

Next question: Does the ledger store the exact diff and test log at each round, so round-0 artifacts can be replayed through a new verifier without rebuilding?
Next question: What share of fix rounds were caused by reviewer findings that later proved wrong or irrelevant, against real defects?
