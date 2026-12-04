# Brainstorm — lens: verifiers and selection

**Answer to an earlier question (verifier lens):** the 381 unreturned reports are only salvageable if a verifier can accept committed work without a report. The idea "Check the builder's claims against the diff" below gives that check.

- **Hold out a third of each task's acceptance tests from the builder** — FEATURE — value 5 — effort S — risk low — category: verifiers
  Why: today `sampo task prove` tests are visible to the builder, so a pass can come from overfitting to them. The CodeMonkeys gap (69.8% coverage, 57.4% kept) shows that selection signals leak. Hidden tests are a free, execution-based signal that is independent of the generator. Assumption: the planner can write the extra tests at brief time with Haiku.
  Done when: the ledger records a hidden-test pass rate per lane, and lanes that fail hidden tests show more fix rounds than lanes that pass.

- **Flag diffs that weaken their own oracle** — SECURITY — value 5 — effort S — risk low — category: verifiers
  Why: there is evidence of builders editing verify commands ("evidence refuses a verify edit"). A static check needs no model: it flags removed asserts, new skip/xfail, loosened tolerances, mocks over the code under test, and edited verify commands. Every learned verifier inherits this hole if the check is missing.
  Done when: 20 planted oracle-weakening diffs are all flagged and 200 past accepted diffs give under 3% false flags.

- **Check the builder's claims against the diff** — FIX — value 4 — effort S — risk low — category: reliability
  Why: there are 381 reports that never returned, and reports can claim "done" without proof. Haiku or the 27B pairs each done-when criterion with a diff hunk and the test that covers it. Unmatched claims become change requests before review.
  Done when: changes asked for "criterion not met" drop by a measured share on 30 replayed lanes.

- **Skip the full review only under a conformal error bound** — FEATURE — value 5 — effort M — risk high — category: throughput
  Why: the p90 from review to last accept is 65 h. Calibrate the hybrid verifier on ledger outcomes with conformal prediction. Lanes scoring above the threshold for 2% false accepts get a one-lens review instead of five lenses. This turns the verifier into saved hours, not just a ranking.
  Done when: in an offline replay, ≥30% of lanes qualify and the escaped-bug rate (reverts within 14 days) among them stays ≤2%.

- **Let verifiers abstain and route the unsure cases up** — FEATURE — value 4 — effort S — risk low — category: routing
  Why: escalation on disagreement already exists. Selective prediction goes further: one verifier says "unsure" and Sonnet is called only for that band. Assumption: calibrated scores exist from the ledger verifier.
  Done when: a coverage-versus-risk curve from the ledger is printed by `sampo select --calibrate`.

- **Select by tournament with pairwise comparisons, not single scores** — FEATURE — value 4 — effort S — risk low — category: selection
  Why: pairwise judges are more reliable than pointwise scoring for small models. A knockout over N candidates costs N−1 short 27B calls, and they run off the critical path during the review wait.
  Done when: on 50 replayed tasks with shadow candidates, pairwise picks beat pointwise picks of the same model.

- **Cluster candidates by behaviour and pick the biggest cluster** — FEATURE — value 4 — effort M — risk med — category: selection
  Why: this is execution-based majority voting (MBR-exec style). It runs candidates on shared generated inputs, groups identical outputs and needs no model call to choose. It complements distinguishing tests, which only separate two candidates.
  Done when: replayed Best@8 selection by cluster size closes ≥5 points of the coverage-to-selection gap.

- **Learn the verifier cascade order from cost and precision** — PERFORMANCE — value 4 — effort M — risk low — category: cost
  Why: the "Ensemble verifiers into one hybrid gate" idea runs everything. Instead, order lint → types → targeted tests → LoRA → Haiku by measured rejects per second, and exit on the first confident reject.
  Done when: the mean seconds of verification per lane drop ≥40% with the same rejects on the ledger replay.

- **Score each act turn with a step verifier and prune early** — FEATURE — value 4 — effort M — risk med — category: local model
  Why: the act-turn parse rate is 89.1%, and errors compound because context grows from 3k to 40k tokens. A tiny process reward model (PRM) on the 27B, trained on ledger turns, kills a branch at turn 3 instead of at review.
  Done when: shadow lanes with pruning use fewer tokens per pass than shadow lanes without it.

- **Verify the spec before the build: test two readings of it** — FEATURE — value 5 — effort M — risk med — category: planning
  Why: the p90 of changes rounds is 9, and many are about misread intent (assumption). The 27B drafts two divergent interpretations. If the tests accept both, the criterion is underspecified and the planner sharpens it.
  Done when: tasks that are sharpened this way show fewer "intent" change requests than a matched control group.

- **Diff behaviour outside the blast radius** — FIX — value 4 — effort M — risk med — category: regression
  Why: there were 95 train reds. Run the tests near the touched files on old and new code and compare their outputs and snapshots, not just pass/fail, to catch silent behaviour changes before the train.
  Done when: ≥20% of the 95 historical train reds would have been flagged pre-train.

- **Show a verifier reliability page in the web UI** — FEATURE — value 3 — effort S — risk low — category: observability
  Why: ui and observability are thin. Show a reliability diagram, false accepts and rejects per verifier, and "why this candidate won". This page is where the user can see trust being earned.
  Done when: the page renders from ledger data with empty, loading and error states covered.

- **wild — Require proof-carrying patches** — FEATURE — value 5 — effort L — risk high — category: verifiers
  Why: the builder must ship a witness: a minimal failing input before the patch, a passing one after, and the claimed invariant. The verifier only checks the witness. That check is cheap and doable on the 27B, and it shifts the burden of proof onto generation.
  Done when: the share of accepted lanes with a valid witness is tracked, and their revert rate is lower than lanes without one.

- **wild — Predict reverts by replaying a candidate onto future trunk** — FEATURE — value 4 — effort L — risk med — category: survival
  Why: outcome survival is already a label. The plan has two steps. First, train on whether landed diffs survived the next 30 days of commits. Then score new candidates for "likely to be reverted", not just "passes now".
  Done when: the revert predictor beats chance by AUC ≥0.7 on held-out ledger months.

- **wild — Run a verifier market: verifiers stake credit, outcome survival pays out** — FEATURE — value 3 — effort M — risk med — category: delight
  Why: this makes verifier weighting visible and playful in the UI. A verifier that overclaims goes broke and is retired on its own, with nothing to hand-tune.
  Done when: the ranking of verifiers by credit after 30 days matches their measured precision.

Next question: Of past changes requests, what share came from intent or spec misreadings versus code defects? That decides whether verification belongs before the build or after it.
Next question: How many accepted lanes edited their own tests or verify commands, and were any of those later reverted?
