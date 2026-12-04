# Brainstorm — lens: learning from Sampo's own ledger

Answering the open questions through the ledger lens. The pack holds no raw numbers, so each answer is the ledger query that would settle it.
- **381 unreturned reports, how many had committed green work?** Join `builder_exit` to the lane's last commit, then run `task prove` on that commit alone. The salvage value is the count that passes. This needs the exit cause recorded first (T-8695).
- **Review wait of 42.6 h median.** Split it into queue-entry to reviewer-claim and claim to verdict, and regress both on reviewer concurrency and on lead turns in the window. Whichever factor explains more of the variance is the bottleneck.
- **Train reds that pass on a fresh rebase.** Replay each `lane_train_red` on the next trunk. Pass-on-rebase is a label the ledger can mint overnight on jarvis at zero Claude cost.

---

- **Calibrate the exam with item response theory** — PERFORMANCE — value 5 — effort M — risk low — category: evaluation
  Why: 88 scenarios, and the arms differ by 1–9 passes (8/129 vs 9/129). The exam cannot tell signal from noise. IRT fits each scenario's difficulty and discrimination and each arm's ability. That exposes dead items, so a 30-item exam can carry the same signal at a third of the cost. Assumption: scenario-level pass logs exist per arm.
  Done when: `sampo exam irt` prints per-item discrimination, and a reduced set ranks past arms in the same order as the full set.

- **Promote the 27B per task class by sequential test on shadow parity** — FEATURE — value 5 — effort M — risk med — category: routing
  Why: shadow lanes already measure parity, but local models stay off the critical path wholesale. An SPRT per task class, with outcome survival vs the real lane, promotes only the classes where the 27B is proven equal. It demotes them again on drift. This turns "4/88 overall" into "100% on the classes it can do".
  Done when: the ledger shows one class auto-promoted with its SPRT bounds, and a forced regression auto-demotes it.

- **Learn optimal stopping for fix rounds: continue, restart or split** — FEATURE — value 5 — effort M — risk med — category: fix loop
  Why: fix rounds have a p90 of 14, and T-8884 proposes a static cap at round 2. The ledger holds `--redo` lanes beside long-continued ones. A survival model on P(land | round k, finding mix) picks the cheapest continuation instead of a fixed cap.
  Done when: a replay on held-out lanes shows fewer total builder sessions per landed task than a cap at 2.

- **Learn deterministic JSON repair rules from the corpus of broken act turns** — FIX — value 4 — effort S — risk low — category: local model
  Why: the parse rate is 89.1% against the 95% gate. Every broken turn is in the ledger next to its resampled fix. Mining the recurring breakage shapes into a parser-side repairer costs zero tokens, unlike grammar decoding or resampling.
  Done when: the replayed parse rate on past 27B turns is ≥ 95% with no added model calls.

- **Measure same-family self-preference between builder and reviewer** — FIX — value 4 — effort S — risk low — category: label quality
  Why: verifiers train on review accepts. If Haiku-built lanes reviewed by Haiku survive worse than their accept rate predicts, those labels are inflated. A cross-tab of builder family × reviewer family × survival exposes that bias.
  Done when: a report prints accept-vs-survival gaps per family pair, and labels from biased pairs are down-weighted.

- **Attribute first-pass changes to Sampo's own commits by changepoint detection** — FEATURE — value 4 — effort M — risk low — category: self-regression
  Why: cost bisection exists, but nothing catches quality drift. "Baseline red at 20c331568" shows Sampo's own changes do break things. A changepoint test on first-pass rate per class, aligned with card and prompt commits, names the culprit.
  Done when: a planted brief-template regression is flagged and blamed to its commit within N lanes.

- **Pick which lanes get the expensive full review by active learning** — PERFORMANCE — value 4 — effort M — risk med — category: labelling
  Why: full reviews are the costliest labels. Send them where the verifier is least certain or least represented, and let confident cases ride on tests plus a survival window. More labels per dollar means the verifier improves faster.
  Done when: the verifier's held-out AUC per review dollar beats random sampling in a replay.

- **Pool ledger estimates hierarchically across task classes and repos** — CLEAN — value 3 — effort M — risk low — category: statistics
  Why: the ROI board and routing tables estimate effects per class from tiny counts, so rare classes swing wildly. Bayesian shrinkage toward the parent class or stack stabilises auto-retire and routing decisions.
  Done when: mechanism effect estimates carry credible intervals, and no mechanism flips retire state on a single lane.

- **Detect flaky tests from ledger reruns and strip them from labels** — FIX — value 4 — effort S — risk low — category: label quality
  Why: train reds and prove steps record pass and fail per test. A test that flips with no code change poisons every verifier label and every "red then green" proof that depends on it.
  Done when: `sampo ledger flaky` lists tests with flip rates, and their verdicts are excluded from training sets.

- **Distil landed frontier-model trajectories into the 27B actor** — FEATURE — value 4 — effort L — risk high — category: training
  Why: earlier ideas distil a critic or the 27B's own wins. First-pass-landed Claude lanes are the best actor demonstrations the ledger owns. Risk: check the provider's terms on training with model outputs before doing this. Redact first.
  Done when: the 27B's shadow-lane parity on the held-out exam rises, with the terms check recorded on the task.

- **Wild: relabel failed lanes with hindsight** — FEATURE — value 4 — effort M — risk med — category: training data
  Why: a lane that failed its brief still made a coherent change. Hindsight relabelling, as in reinforcement learning, has the 27B write the brief that diff actually satisfies. That turns every failure into a success example and multiplies the corpus.
  Done when: a LoRA trained with relabelled lanes beats one without them on the time-split exam.

- **Wild: train a ledger world model and plan briefs against it** — FEATURE — value 4 — effort L — risk high — category: planning
  Why: the ledger is a sequence of events (brief, turns, findings, verdict). A 27B taught to predict the next event can simulate a lane's fate cheaply overnight. Briefs and splits can then be searched against that simulated reviewer before any real spend.
  Done when: the simulated verdict agrees with the real one at ≥ 70% on held-out lanes.

- **Wild: an Elo ladder of Sampo versions playing past tasks** — FEATURE — value 3 — effort M — risk low — category: evaluation
  Why: each Sampo release replays a time-split slice of the ledger on the LAN box, and versions are ranked pairwise by outcome per dollar. That gives a single intelligence curve to show people, and it fills the off-critical-path idle hours.
  Done when: a site page shows the Elo for the last 10 Sampo commits from local-only runs.

Next question: Which ledger fields are missing or unreliable today (exit cause, survival window, model fingerprint, per-test results), and what percentage of lanes have all of them?
Next question: Which exam scenarios does every arm pass or fail alike, so they carry no signal?
