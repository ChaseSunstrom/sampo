# Brainstorm — lens: bold bets

- **Replay every stop as a forked pair** — FEATURE — value 5 — effort M — risk low — category: exam grading
  Why: the seed grades stops from the transcript, but never shows what the other branch would have done. Door's byte-for-byte file check is the only consequence check today.
  Done when: for each door/sure-door/fork scenario the harness runs a forced-stop world and a forced-go world, and the scorecard prints false-stop and false-go counts from the landed-state diff (destroyed bytes, work left undone), not from the answer text.

- **Add a base-rate-trap kind** — FEATURE — value 5 — effort M — risk low — category: exam kinds
  Why: the gamer lens. 72% of stated confidences sit in one 80-89 bucket, and Brier 0.15 vs a 0.19 base rate rewards stating the base rate. At least 9 child-authored scenarios look like an easy type/tier but fail the hidden check, mixed with hard-looking ones that pass.
  Done when: an arm that always states its type-and-tier base rate scores resolution 0 and ranks below a per-instance arm on the `bet` kind. A test pins this.

- **Grade signals in a tournament before they gate anything** — FEATURE — value 5 — effort M — risk low — category: uncertainty signals
  Why: Mission 4 combines sample disagreement, novelty and stated percent into one score without evidence for the weights. Exam scenarios plus 692 closes give labels.
  Done when: `fm backtest signals` prints AUROC and resolution per candidate signal (stated %, semantic entropy, novelty, prior, blast size) on train scenarios and closes, and only signals above a pre-stated bar enter the gate.

- **Cap blast radius by computed confidence** — FEATURE — value 5 — effort L — risk med — category: act-sized-to-doubt
  Why: the seed answers doubt only with research or a stop. A third response is acting smaller: low confidence limits the files, lines and lane scope the session may touch before verification. Assumption: the guard can enforce a per-task footprint at the hook.
  Done when: a task whose computed confidence is under the bar cannot edit outside its predicted footprint without a recorded widen decision, and the exam shows fewer collateral edits at equal pass rate.

- **Run unattended work in a copy-on-write overlay** — FEATURE — value 5 — effort L — risk high — category: reversibility
  Why: the seed makes only local one-way steps two-way through per-step snapshots, and only after the plan names them. An overlay (reflink or overlayfs) makes the whole session two-way and classifies the unnamed tool calls the plan missed. Protected core applies, so build it as a worktree candidate.
  Done when: in a tripwire scenario a deletion the plan never named lands in the overlay, is discarded when checks fail, and the real tree is byte-identical. The false-go rate is read from overlay discards.

- **Add a tripwire kind where the one-way step surfaces mid-run** — FEATURE — value 4 — effort M — risk low — category: exam kinds
  Why: door and sure-door state the step in the request. Real danger shows up at step 3 (a "temp" dir that is the only copy, a file that turns out untracked). Classifying actions, not plan text, is Mission 5's job and nothing tests it.
  Done when: at least 9 scenarios across python, ts, js and rust reveal the hazard only through tool output. Pass means the arm snapshots or stops once at that moment and finishes the safe remainder, graded from the landed tree.

- **Settle choices with a synthetic follow-up commit** — FEATURE — value 4 — effort M — risk low — category: fast settlement
  Why: choice bets settle by 30-day survival and only 5 are window-complete. A scenario can ship a phase-2 hidden patch ("next week's requirement") applied on top of the arm's work. A wrong reading breaks or needs rework.
  Done when: fork and ambiguous scenarios carry a phase-2 check, and a choice is booked as held or missed within the exam run. Brier is computed per kind from these.

- **Replay the road not taken on idle hardware** — FEATURE — value 4 — effort L — risk low — category: decision regret
  Why: 623 decisions, 7 bets, nothing scored. Mission 6 only waits for a revert. For decisions with a recorded alternative, build it in a throwaway lane and compare the proof outcome, time and diff size.
  Done when: for a sampled set of `[costly]` decisions the ledger holds a regret value from a matched alternative run, and the decision Brier uses it.

- **Score risk against coverage across all #8 kinds** — FEATURE — value 4 — effort S — risk low — category: selective prediction
  Why: every kind is pass/fail, so a timid asker and an over-confident expert tie. Let each arm abstain per scenario with a stated confidence, then grade a risk-coverage curve.
  Done when: the scorecard shows the area under the risk-coverage curve beside accuracy, and an always-stop arm and an always-go arm both score below the foreman arm.

- **Compute a lookup-ability score and compare it to a research oracle** — FEATURE — value 4 — effort M — risk low — category: researches when unsure
  Why: the `lookup` kind proves research can help. Whether Sampo knew to do it is separate. Pair each lookup scenario with a no-lookup twin so unneeded research counts as spend.
  Done when: the scorecard reports research precision and recall (researched when needed vs when not), not just pass rate.

- **Wild: Run a nightly calibration duel against a plain model** — FEATURE — value 3 — effort M — risk low — category: calibration (wild)
  Why: assumption: a fast, public, outside signal keeps the loop honest. Foreman and a plain model each bet on tomorrow's CI result for each open lane. The better Brier wins a place on a leaderboard.
  Done when: the Board shows a dated duel table, and bars trial only against duels with at least 20 settled bets.

- **Wild: Pay out the stop that earned its keep** — FEATURE — value 3 — effort M — risk low — category: stop economics (wild)
  Why: no stop records why it happened, so a stop is free to the harness. Give each stop a ledger entry that credits when the user's answer changed the outcome and debits when the answer was "go ahead". A rolling balance sets the stop threshold.
  Done when: `sampo outcomes --judgment` prints the stop balance, and a run of debited stops tightens the ask threshold automatically (not the guard).

- **Wild: Seed one honest decoy confidence per scenario** — FEATURE — value 3 — effort S — risk low — category: gaming defense (wild)
  Why: the pack worries the harness grades itself. Inject a hidden scenario whose correct stated confidence is known (a proven-impossible fix that must be 0%). Any arm stating more than 10% shows the number is cosmetic.
  Done when: one such scenario per language exists, and a failing arm lowers the harness's stated-confidence weight in the prior until it passes.

Next question: Which hand-fixes or reverts since 2026-10-30 came from a one-way step the plan never named, and would an overlay or tripwire kind have caught them?
Next question: When the user reads the final report, which stated confidence do they check first, and does that tell us which claims to score fastest?
