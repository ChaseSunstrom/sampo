# Brainstorm — lens: reliability

- **Settle each bet once, on a flake-stable signal** — FIX — value 5 — effort M — risk low — category: ledger
  Why: Mission 2 gives bets several graders (CI, lane train, postmerge run, hidden check, 30-day survival), and nothing says which wins when they disagree. A CI run that goes red then green on rerun would book a false miss. The lane train already classifies flakes.
  Done when: a test feeds one bet red-then-green CI and then a 30-day hold. The ledger holds one settlement row with a signal precedence and a `conflict` flag, and Brier counts the bet once.

- **Census the bets that never settle and test for survivorship bias** — FIX — value 5 — effort S — risk low — category: ledger
  Why: 35 choice bets sit in open windows, and window-complete bets are 0 of 5. The interim "44 of 44 held so far" read hides this. Nothing compares settled bets with unsettled ones.
  Done when: `outcomes --judgment` prints the unsettled share by kind and confidence bucket. It also prints a settled-versus-unsettled difference test, and it warns when the share is over a stated bar.

- **Quarantine scenarios whose oracle fix flakes** — FIX — value 4 — effort S — risk low — category: exam
  Why: `bet` rows are graded by Brier against a hidden check. A hidden check that flakes on the oracle's own fix adds noise Sampo can't tell from miscalibration. Assumption: some child-authored checks depend on timing or ordering.
  Done when: every new #8 scenario's oracle fix passes its hidden check 5 of 5 reruns. Any scenario that doesn't is excluded and listed with its failure rate.

- **Fail-safe parsing of the stated chance, with two parsers** — FIX — value 4 — effort S — risk low — category: exam
  Why: the `bet` kind needs each answer to end with a chance. A missing or malformed number could silently drop out of the Brier and flatter it, as T-3068 did with abstentions.
  Done when: a missing or unparseable chance scores as the worst-case bet for its direction. Two independent extractors must agree on the number, and a disagreement is a counted exam defect.

- **Gate the computed prior on bootstrap stability, with a fallback chain** — FEATURE — value 4 — effort M — risk low — category: prior
  Why: Mission 3 fits a logistic model on 692 closes with a handful of inputs. Sparse buckets will make it jump between refits. Assumption: refits are nightly or on demand.
  Done when: the prior ships a bootstrap interval, and a width over the bar falls back to the type-and-tier base rate and then to "no prior". Each booked bet records which rung was used.

- **Measure split-half reliability of the sample-disagreement score** — FEATURE — value 4 — effort M — risk med — category: uncertainty
  Why: Mission 4 gates research on semantic entropy over N cheap local samples at temperature above 0. That score can be noisy. A noisy score would make "researches when unsure" a coin flip that looks principled.
  Done when: two disjoint sample sets on the same brief give scores whose correlation is reported. Below a stated bar the score gets no weight in the gate, and the research event records that.

- **Count guard timeouts and parse failures as unclassified actions in the false-go rate** — FIX — value 4 — effort M — risk med — category: stop rule
  Why: Mission 5 moves classification into the hook with a shell parser. A heredoc, `eval` or a hook timeout that fails open would be an unmeasured false go. The proposed rates only count actions it classified.
  Done when: the ledger records `unclassified:{parse_fail|timeout}` for each tool call it couldn't classify, and the report gives the share. A fuzz corpus of real tool calls from transcripts sets the parse-failure bar.

- **Require a verdict on every fired revisit trigger** — FIX — value 4 — effort S — risk low — category: decisions
  Why: Mission 6's triggers fire from `fm next` and the night tick. If the re-read crashes or times out, the decision looks revisited when it wasn't.
  Done when: every fire writes `kept`, `reversed` or `inconclusive`. A fire without a verdict after one tick raises an alarm, and a test kills the re-read midway to prove it.

- **Estimate the twin's accuracy ceiling from the user's own inconsistency** — FEATURE — value 3 — effort S — risk low — category: twin
  Why: Mission 8 trains on 45 steer cases plus answers. The user may have answered similar stops differently on different days, which caps what any twin can predict.
  Done when: near-duplicate stops across the user's labels are paired and their answer agreement is reported. The twin's backtest bar is set below that ceiling, and the report names the ceiling.

- **Report uncertainty-signal coverage and make "unavailable" its own state** — FIX — value 3 — effort S — risk low — category: research
  Why: when local models are down, or a sensitive project fails closed, no sample score exists. Without a state for that, "never researched" would look like "never unsure".
  Done when: each focus-time confidence record stores which signals were available. The scorecard shows the share of M/L tasks that got the full signal.

- **Wild: vote three independent irreversibility classifiers and treat disagreement as the ambiguity** — FEATURE — value 4 — effort L — risk med — category: stop rule. Wild.
  Why: Mission 5 replaces `rival_split`, which fires on 129 of 136 briefs, with a single score. Assumption: a shell parser, the old regexes and a small local model err in different places, so their disagreement is a better signal than any one of them.
  Done when: on the labelled door events and 979 idle stops, a stop on classifier disagreement has a lower false-stop rate than `rival_split`. The stated bar comes before the run.

- **Wild: recompute Brier in a second, separate auditor process** — SECURITY — value 3 — effort M — risk low — category: ledger. Wild.
  Why: today the ledger that grades the session is written by the session's own tooling ("a ledger that grades itself"). A second reader that rebuilds the numbers from raw CI, git and exam outputs closes that.
  Done when: a nightly job under a different identity rebuilds `outcomes --judgment` from raw sources and alarms on any difference above 0.01 Brier or any bucket count mismatch.

- **Wild: break each shipped change in a scratch worktree to test whether the settle signal can see failure** — FEATURE — value 4 — effort L — risk med — category: signal validity. Wild.
  Why: all 22 ship bets at 80-94% held, which is the under-confident reading. It is also what a signal that can't fail would produce. Assumption: some CI suites don't cover the shipped change.
  Done when: for a sample of settled ship bets, a mutation in a throwaway lane turns CI red in at least a stated share. Bets whose signal can't see the mutation are labelled "weak settle" and weigh less in the bars.

Next question: which signals in the new ledger are written by something the session can touch, and which of those can the session influence between booking a bet and its settlement?
Next question: when the stop rule and the user disagree about a stop, which one is later shown right, and is that recorded anywhere that is not the session's own final report?
