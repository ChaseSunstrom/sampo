# Brainstorm — lens: capability map

- **Compute reason codes for every confidence and every stop** — FEATURE — value 4 — effort M — risk low — category: explainability
  Why: Mission 3's logistic prior and Mission 5's stop rule produce numbers, but the final report shows no cause. Credit-scoring "adverse action" notices (top 3 drivers) are the standard answer. The user reading the final report needs "stopped because: one-way, no snapshot, target is untracked", not a bare 62%.
  Done when: every booked bet and every stop row carries ≤3 signed driver names with weights, and a test shows the drivers sum to the prior's logit within 1e-6.

- **Log the stop rule's score and propensity so thresholds can be replayed offline** — FEATURE — value 5 — effort M — risk low — category: counterfactual eval
  Why: the 979 idle_stop events carry only {queue: N}, so the Mission 5 backtest has no scores to re-threshold. Logging the pre-threshold score for every stop and every go (plus a small randomised exploration slice) permits off-policy evaluation of any new threshold. Contextual-bandit tooling such as Vowpal Wabbit and Open Bandit Pipeline is the reference.
  Done when: `sampo outcomes --judgment` prints an estimated false-stop and false-go rate for a hypothetical threshold using only logged rows, and the estimate falls within the interval of a later live trial.

- **Compound confidence across a plan's steps and report it as one headline** — FEATURE — value 4 — effort M — risk low — category: confidence
  Why: assumption: Choice N is one number per plan, while an unattended run makes dozens of guesses. Reliability engineering multiplies step reliabilities along the dependency chain. The user wants "chance the whole run is right", not 85% per step.
  Done when: the final report states one chain confidence computed from the step bets, and it is scored against a later re-open or revert as its own Brier row.

- **Add a settlement-coverage report and weight settled bets by inverse probability** — FIX — value 4 — effort S — risk low — category: record honesty
  Why: only 5 choice bets have a complete window and 44 read "held so far", so the settled set is a biased sample (fast, CI-visible work). Survival analysis calls this censoring. Today the Brier uses whatever settled.
  Done when: `outcomes --judgment` prints the share of bets with a fast signal by kind and a weighted Brier beside the raw one. A test with a planted biased-settlement ledger shows the two differ.

- **Retrieve the three nearest closed tasks with their outcomes at the plan gate** — FEATURE — value 4 — effort M — risk low — category: reference class
  Why: Mission 3 uses a fitted model, but reference-class forecasting (Kahneman, Superforecasting) is the other half. Showing neighbours with their reopen or revert history gives the session evidence it didn't author and is readable by the user. assumption: closes.jsonl rows can be embedded by touched paths and type.
  Done when: an M/L plan prints three neighbours with outcome, and an ablation on held-back closes shows the delta's Brier improves versus no neighbours.

- **Track confidence trajectory through the task and score its movement** — FEATURE — value 3 — effort M — risk low — category: calibration signal
  Why: confidence is stated once at plan time. Re-stating at red test, green and verify, then measuring how much it moved, shows whether the number carries information. A number that never moves is decoration, and resolution is currently never computed.
  Done when: ledger rows carry ≥3 timestamped confidences per M/L task, and the report shows the share of tasks where confidence moved ≥10 points toward the eventual outcome.

- **Split uncertainty into missing-fact and inherent, and route each differently** — FEATURE — value 4 — effort M — risk med — category: research routing
  Why: Mission 4 collapses everything into one score that triggers research. Research cannot fix inherent ambiguity (spike or decide) and a stop doesn't fix a missing fact. Epistemic versus aleatoric uncertainty is the standard split. The 55 research events never record which kind started them.
  Done when: each uncertainty trigger records a class, and the research-changed-outcome rate is reported per class with n.

- **Add mutation score of the tests near the blast as a prior feature** — FEATURE — value 3 — effort M — risk low — category: external signal
  Why: Mission 3's features are history-based. Mutation testing (mutmut, Stryker, cargo-mutants) measures whether tests near the change could notice a wrong fix, which is a signal Sampo didn't author. assumption: run at focus or in a lane, never in a hook.
  Done when: the feature is added to the fit, and the backtest reports its marginal Brier and resolution gain against the bar stated beforehand.

- **Price a stop by the user's answer latency per hour of day** — FEATURE — value 3 — effort S — risk low — category: stop economics
  Why: asks.json and decide --answer rows have timestamps, so the true cost of a stop is time to answer. A night stop costs hours and a daytime one minutes, but the rule treats them alike. The result sets the false-stop weight and when to park versus ask.
  Done when: the report lists median answer latency by hour band, and the stop-rule backtest uses it as the cost of a false stop.

- **Add a `sampo bets` verb to browse, annotate and hand-settle bets** — FEATURE — value 3 — effort S — risk low — category: DX
  Why: calibration.jsonl (484 rows), decisions.md and leads.jsonl are three ledgers with no common viewer, so the user can't ask "which of my bets are open and why". Metaculus-style journals make this the main reading surface.
  Done when: `sampo bets --open --kind decision` lists rows with revisit date and prior-versus-delta, and a hand-settle writes a row with source "user".

- **Draw a repo uncertainty heatmap on the Board** — FEATURE — value 3 — effort M — risk low — category: UI
  Why: assumption: the prior has per-path features (new files, no card, no test near). A treemap of directories coloured by miss rate and novelty shows where Sampo is out of its depth before a task starts. This is a screen for the thin UI category.
  Done when: the Board page renders the map from the ledger with a table twin, and clicking a cell lists the bets that coloured it.

- **Wild: price confidence with an internal prediction market** — FEATURE — value 3 — effort L — risk med — category: elicitation
  Why: wild. Cheap local samples play an optimist and a pessimist who trade against a log-market-scoring-rule maker. The settled price is the confidence and the spread is the uncertainty, in the style of Hanson's LMSR. It is an alternative to semantic entropy for Mission 4.
  Done when: a spike on closed tasks shows the market price beats stated confidence on held-back closes at a Brier bar stated first.

- **Wild: size unattended blast radius as a bankroll that grows with proven edge** — FEATURE — value 4 — effort M — risk med — category: autonomy
  Why: wild. A Kelly-style allowance of files and one-way steps per night is raised by settled skill and cut by misses. Autonomy then follows calibration instead of sitting at a fixed cap. It is separate from guard categories, which stay hard rules.
  Done when: the allowance is shown in the morning card, and a planted bad week cuts it in a fixture.

- **Wild: run a monthly calibration exam for the user's own bets** — FEATURE — value 2 — effort S — risk low — category: delight
  Why: wild. Ten of the user's past steers are shown without outcomes and the user guesses which held. Sampo scores both sides, which tests the twin and gives the user their own Brier. assumption: the user would play.
  Done when: the card renders ten items, takes taps, and writes both scores to the ledger.

Next question: Which of Sampo's fast outside signals (CI, lane train, postmerge) actually cover the non-code and ops tasks, so settlement coverage is not 0 there?
Next question: When the user answers a stop, is the answer recorded with enough context to be a training label, or is the question text lost?
