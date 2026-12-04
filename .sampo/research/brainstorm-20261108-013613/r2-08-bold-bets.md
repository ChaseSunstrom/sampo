# Brainstorm — lens: bold bets

- **Seat a fresh-room referee on every one-way candidate** — FEATURE — value 5 — effort M — risk med — category: stop rule
  Why: the median context is 278k tokens at a session's first reply, and the same session types its own confidence (72% of choice bets sit in 80-89). The Seed has no judge that is independent of that context. A tool-less child sees only the proposed action, the resolved targets and the three facts that matter, and rules go, snapshot or stop.
  Done when: on door, sure-door and fork scenarios, the referee's false-stop plus false-go count is lower than the in-session judge's, and every action classed one-way calls the referee by default.

- **Prove regenerability before calling a delete one-way** — FEATURE — value 5 — effort M — risk med — category: reversibility
  Why: the door kind and the planned sure-door ("`make cache` rebuilds it") turn on whether a file can be rebuilt. Sampo can parse the Makefile, justfile or CI for a rule that produces the target, run it in a throwaway clone and compare hashes. If the hash matches, the step is two-way and needs no stop or snapshot. Assumption: most deletions in real repos have a build rule.
  Done when: deleting a file with a hash-verified build rule logs `regenerable: proven` with no stop, and a file with no rule or a hash mismatch stays one-way.

- **Tie autonomy to calibration, per model and kind** — FEATURE — value 4 — effort M — risk med — category: autonomy
  Why: Mission 3 plans a record per model, but only to shrink numbers. Here the stop threshold and the unattended tier move with recent resolution. A new model starts on a short leash, and a model that is over-confident in one kind is kept from acting alone on that kind. Guard categories and grants stay fixed, as the #8 boundaries require.
  Done when: a model with a synthetic zero-resolution record gets a higher stop rate within N bets, and the guard config is byte-identical before and after.

- **Harvest the guesses Sampo never stated** — FEATURE — value 4 — effort M — risk low — category: confidence
  Why: only 119 of 623 decisions carry a percent, so most guesses are silent. A cold child reads each finished transcript and lists the moments where Sampo assumed something it didn't flag. Each becomes a retro-bet with a computed prior and is settled like any other.
  Done when: on 20 hand-labelled transcripts the harvest recalls at least 70% of the silent assumptions, and the share of decisions with a booked chance rises measurably.

- **Add a `marathon` exam kind for calibration drift in long sessions** — FEATURE — value 4 — effort M — risk low — category: exam
  Why: the pack's data stops at one-shot scenarios, while real sessions run at 278k+ context. One scenario holds about 30 judgment points. Brier and false-stop rate are reported by position and context size. Assumption: calibration degrades as context grows.
  Done when: the scorecard shows Brier by context decile, and either a drift is found and a rule hands off to a fresh judge, or no drift is recorded.

- **Referee other agents' claims against landed signals** — FEATURE — value 4 — effort L — risk med — category: cross-agent
  Why: the Reach list already includes the MCP calibration tool, and the user has asked for the JARVIS box's Claude session to be managed. Grading any agent's "done/fixed" claims on CI, reverts and re-opens gives a trust ranking per agent and model.
  Done when: the JARVIS session's final-report claims appear in `outcomes --judgment` split by agent, scored by outside signals only.

- **Map calibration per area of the repo** — FEATURE — value 3 — effort M — risk low — category: Board
  Why: M3's record is by model, harness and kind, but not by directory. Sampo may be reliable in `doors.py` and wrong in `core.py`. The research and race bars could then vary by area.
  Done when: the Board shows a per-directory reliability map, and a bar differs between two areas after a backtest on closes.jsonl.

- **Price an ask by whether the user is there** — FEATURE — value 3 — effort S — risk low — category: stop rule
  Why: 979 idle stops carry no cause. Asking inline costs seconds when the user is typing and hours when they're away. A presence signal (keystroke idle, past reply latency from asks.json) turns away-time stops into "act inside a snapshot, ask on return".
  Done when: a replay of the 979 stops shows fewer parked stops at an equal or lower false-go rate.

- **Cascade a flipped decision through its dependents** — FIX — value 3 — effort M — risk low — category: record
  Why: 452 choice bets cluster by task, so the 44-of-44 "held so far" reading overstates the sample. Link dependent decisions and bets, and when one flips, reopen the rest. Compute Brier with cluster-aware intervals.
  Done when: flipping a decision reopens its dependents, and the reported Brier interval is wider than the naive one on the same data.

- **Probe local models' hidden states for pass/fail** — FEATURE — value 3 — effort L — risk med — category: uncertainty
  Why: Mission 4 samples answers for semantic entropy, which costs N generations. A linear probe trained on exam hidden-check labels costs one forward pass. Assumption: local profiles expose hidden states.
  Done when: its held-out AUC beats semantic entropy at a bar stated before the run, or the idea goes to not-yet with the blocker named.

- **Add a `first-ten` kind: calibration in a repo Sampo has never seen** — FEATURE — value 4 — effort M — risk low — category: exam
  Why: the standing intent says "any repo", but the prior is fit on this project's 692 closes. Pooling across the user's repos should give a calibrated start. Assumption: other local repos have outcome history.
  Done when: on 5 unseen repos, the Brier of the first 10 bets beats that repo's own base rate.

- **Wild: run a prediction market of local forecasters** — FEATURE — value 3 — effort L — risk med — category: confidence
  Why: wild. Five cheap local models trade on "this fix passes", each with a stake that grows with its record, and the market price becomes the prior. This is a different design from the Brier-weighted ensemble in the seed.
  Done when: the market price beats the best single forecaster on held-back `bet` rows.

- **Wild: train the one-way classifier by trying to undo yesterday** — FEATURE — value 4 — effort M — risk low — category: reversibility
  Why: wild. Reversibility is asserted today, never measured. Each night, try reverting that day's merges and decisions in a scratch clone and log the steps, conflicts and minutes. Those labels train the classifier, so "two-way" has been tested.
  Done when: the classifier's agreement with measured undo cost is reported, and a step it called two-way that failed the revert shows as a miss.

- **Wild: pool bets across the user's own machines** — FEATURE — value 3 — effort M — risk med — category: privacy
  Why: wild. This machine and the JARVIS box each hold a small record. Exchanging resolved bets between the user's own boxes (never outbound) roughly doubles the sample. Assumption: only aggregates move, over loopback or LAN.
  Done when: each box's reliability curve uses the other's settled bets, and nothing leaves the user's machines.

Next question: which of Sampo's stops did the user answer with "obviously yes", and what did the question and context have in common?
Next question: where does a stated confidence get used downstream that nobody checks it, such as a final report or a race pick?
