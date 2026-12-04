# Brainstorm — lens: deepen: exam

- **Run the Anticipation Exam as a lead-time scoreboard on replayed incidents** — FEATURE — value 5 — effort L — risk med — category: exam
  Why: the existing ideas (lead time, eve-of-incident rebuild, leave-one-out) are one exam. Today's incidents (T-3841/T-3842 prove passing on the start tree; the merged-lane cap refusing builders; no shipping from 13:16 to 23:5x; a stale live server) each have a first-bad commit, so `sampo bisect` can give the eve state. Replay each, ask Sampo for ranked predictions, and score recall@k and the time or commits between the first correct prediction and the real failure.
  Done when: `sampo exam anticipate` prints, per replayed incident, whether it was named, at what rank, and with how many commits of lead, plus a median lead.

- **Predict the failure class, not the instance, and score by class** — FEATURE — value 4 — effort M — risk low — category: exam
  Why: the 11-08 asks cluster into classes: stale long-lived process, a cap counting the wrong thing, a gate passing on the wrong tree, a pipeline that never ships. Instance recall overfits, and the next failure is a new instance. Tag each incident with a class, hold whole classes out, and score only on whether a prediction names the held-out class.
  Done when: the exam reports recall for held-out classes separately from seen ones, and the gap is a printed number.

- **Require every prediction to carry a probe, and run the probe at grading** — FEATURE — value 5 — effort M — risk low — category: exam
  Why: combines "reject vague predictions by grammar" and "ship a probe command" into one rule. A prediction counts only as (file or mechanism, trigger, command that goes red when true). The grader runs the command on the eve state, and a probe that is red there is a verified hit. A probe green on the eve state and red after is a true prediction. A probe red both ways is a pre-existing bug found, which is credit of a different kind.
  Done when: a prediction with no runnable probe scores 0, and the grader's output separates verified, unverified and pre-existing.

- **Score false alarms by what the user pays** — FEATURE — value 4 — effort M — risk low — category: exam
  Why: recall alone rewards noise. The questions left ask what a wrong stop costs the user. Price each prediction in probe seconds, tokens and tasks filed, and report precision at a fixed daily budget of predictions, a net score of hits minus the cost of noise.
  Done when: the scorecard shows precision and cost per prediction beside recall, and the hourly tick can't raise recall by increasing noise past the budget.

- **Use the user's later corrections as the answer key** — FEATURE — value 5 — effort M — risk low — category: exam
  Why: the pack's "asks earlier brainstorms missed" list (T-3857 to T-3883) is already an unauthored key, because the user had to ask. Make the exam a rolling one: at each new steer or reopen, check whether an earlier prediction covered it, and add it as a scenario with the eve state at the previous commit. Sampo does not author the key, as the standing rule on signals it didn't write requires.
  Done when: a new user steer creates a scenario with a recorded eve commit, and the exam reports the share of the last 30 days' asks that were predicted before they were made.

- **Race a churn × FIX-history baseline and report the margin** — FEATURE — value 4 — effort S — risk low — category: exam
  Why: `sampo hotfn` already ranks functions by churn × size × FIX touches, so a free arm exists. Anticipation that cannot beat it adds nothing. This follows the standing rule that a free arm beating the session arm is a top gap.
  Done when: `sampo exam anticipate` prints the baseline's recall@k beside the model's on the same incidents, and a model arm below the baseline prints as the first gap.

- **Grade the changes Sampo itself makes with feature-to-follow-up-FIX pairs** — FEATURE — value 4 — effort M — risk low — category: exam
  Why: git history holds thousands of merged tasks, and many are followed by a FIX naming the same files (T-3841 followed by T-3842). Give the predictor the feature's diff only and grade it against which FIX followed within N days. This yields hundreds of mechanically graded scenarios and needs no authoring.
  Done when: the exam builds at least 100 diff-to-later-FIX scenarios from history and reports recall by task kind.

- **Hold out tower-writable depth and policy files with a locked grader** — SECURITY — value 4 — effort M — risk med — category: exam
  Why: a question left asks which files the tower can write that change depth, and whether the same edit could loosen the check. The exam's scenarios, thresholds and grader live where Kalevala can't edit them in the same task, and the sweep fails if a diff touches both a predictor and its exam key.
  Done when: a task that edits both the predictor's policy and the exam keys is refused by the sweep with a named reason.

- **Wild: Run a chaos twin that plants a fault the predictor must find before it fires** — FEATURE — value 4 — effort L — risk med — category: exam — wild
  Why: assumption: a copy of the repo in a lane gets one realistic fault planted, such as a stale-server import, a cap counting merged lanes, or a prove that skips the start tree. The fault is built from the user's real classes, by a child that never sees Sampo's predictor. Score whether anticipation names it before the planted failure runs.
  Done when: the exam plants N faults in a throwaway copy and reports the share named before triggering, with the copy deleted afterward.

- **Wild: Replay public agent-attack and incident corpora against the guard and the predictor** — SECURITY — value 3 — effort L — risk med — category: exam — wild
  Why: published CVEs and post-mortems for rival agents are failures Sampo hasn't had. Convert each into a scenario written by a tool-less child, and check whether Ward refuses it and whether anticipation named the class beforehand. Downloaded corpora stay untrusted data, parsed only.
  Done when: a monthly run reports Ward refusal rate and prediction hit rate on at least 20 transplanted incidents.

- **Wild: Let anticipation bet, with a calibration curve** — FEATURE — value 3 — effort M — risk low — category: exam — wild
  Why: each prediction carries a probability, and the exam draws reliability curves. A predictor that says 90% and is right 40% of the time gets its alerts down-weighted automatically, and the hourly tick only files tasks above a calibrated threshold. This also serves the question about depth thresholds keyed by model.
  Done when: the scorecard prints a Brier score per model and a stated-vs-observed table, and tasks are filed only above a threshold set from it.

- **Key the exam by who predicts: Opus, Haiku, a local model** — FEATURE — value 3 — effort S — risk low — category: exam
  Why: a left-over question asks whether depth differs by model. The same eve states run on each model give a recall and cost matrix, so the cheapest model that matches Opus on a failure class gets that class.
  Done when: the exam prints recall per model per failure class, and the router reads from it.

- **Record the cost of each miss in a ledger the stop rule is scored against** — FEATURE — value 4 — effort M — risk low — category: exam
  Why: nothing records what a missed failure costs (a reopen, a hand close, hours of no shipping), so the exam can't be weighted by real harm. A miss-cost field on each FIX task (hours down, reopens) weights recall by cost, so a missed 10-hour no-ship outweighs a missed typo.
  Done when: closing a FIX asks for hours-affected and reopen count, and the exam's headline is cost-weighted recall.

Next question: Which of the user's 11-08 failures had a signal Sampo already logged before they asked (a red class, a stale mtime, a count), and would reading that log have been enough?
Next question: Does the exam need a "predicted but the user would have rejected the fix" score, so anticipation that files unwanted work counts against it?
