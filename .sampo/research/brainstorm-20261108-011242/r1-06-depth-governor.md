# Brainstorm — lens: depth governor

- **Log a novelty curve for every thinking pass** — FEATURE — value 5 — effort M — risk low — category: depth governor
  Why: assumption: the exam scores readings and approaches against an answer key but nothing records when the useful ones appeared.
  Done when: a trace lists each reading or approach with a "new failure mode found" bit, and a fixture ends on the stop rule "two consecutive adds found nothing", printing that reason.

- **Calibrate depth per tier from the 27 scenarios** — FEATURE — value 5 — effort M — risk med — category: calibration
  Why: S/M/L tiers exist, but the pack shows no depth numbers tied to history. Take the position at which each answer-key reading first appeared and set the minimum depth per tier at its 90th percentile, fit on the 18 train scenarios only.
  Done when: a generated table gives per-tier minimum depths, and the 9 held-out scenarios run once against it show answer-key recall at or above the target with fewer tokens than the flat baseline.

- **Block a stop at the first plausible answer** — FIX — value 5 — effort S — risk low — category: floor
  Why: the request says to stop stopping at the first plausible answer. A stop needs one falsification attempt on the leading option and one "use what exists" check, whatever the governor says about marginal value.
  Done when: in an "exists" scenario where the first plausible plan is wrong, the governor refuses to stop until both checks have run.

- **Require a kill reason and a ran probe for every rejected approach** — FEATURE — value 4 — effort S — risk low — category: straw-man ledger
  Why: this is the straw-man lens. A list of rejected options with no probe is a fake alternative.
  Done when: a plan with a rejected option lacking a kill reason, or lacking a probe result, fails `sampo check`, and a plan with both passes.

- **Count decision flips per reading type and drop the ones that never flip** — FEATURE — value 4 — effort M — risk med — category: self-tuning
  Why: assumption: the Approach template asks for every reading type equally. Record whether each added reading changed the chosen plan, and after 50 tasks demote reading types with a zero flip rate.
  Done when: a report shows flip rate per reading type, and a fixture with a never-flipping type shows it demoted to optional.

- **Score depth regret in both directions** — FEATURE — value 4 — effort M — risk low — category: scorecard
  Why: "an S task must not pay an L task's cost" needs a cost side and a rework side. Under-thinking shows as reopened or reworked tasks. Over-thinking shows as tokens spent where the plan never changed.
  Done when: `sampo scorecard` prints both regret rates per tier, computed with no model, from the ledger and the flip log.

- **Add S-task trap scenarios where deeper thinking loses** — FEATURE — value 4 — effort S — risk low — category: exam
  Why: the exam kinds (ambiguous, exists, race) all reward breadth. Without cost traps the governor can win by always going deep, so tokens per verified result needs a counterweight.
  Done when: at least 3 new S scenarios, one in held-out, fail any run that exceeds the S-tier token ceiling.

- **Order probes by how much of the field each one splits** — FEATURE — value 3 — effort M — risk med — category: value of information
  Why: assumption: probes currently run in list order. Run the cheapest probe that eliminates the most approaches first, so the stop rule triggers earlier.
  Done when: on a 5-option fixture the chosen probe order reaches the correct pick with fewer probe tokens than list order.

- **Escalate depth when two independent cheap readings disagree** — FEATURE — value 4 — effort M — risk med — category: disagreement signal
  Why: a depth signal that doesn't come from the planner's own confidence. Two cheap readings from different models are compared, and only a large diff buys the deeper pass.
  Done when: on an ambiguous scenario the diff size triggers the deep pass, and on a clear one it does not.

- **Tune depth thresholds on train only and burn held-out after one grade** — SECURITY — value 3 — effort S — risk low — category: anti-Goodhart
  Why: the standing rules keep held-out scenarios apart from the builder. A governor tuned against the exam it is graded on would pass by overfitting.
  Done when: the tuning command refuses held-out ids, and a second grade of the same held-out set is flagged as spent.

- **Wild: run a falsifier whose only reward is killing the leading plan** — FEATURE — value 4 — effort L — risk med — category: adversarial depth
  Why: wild. Stop when the falsifier fails to kill the leader twice, with the second attempt allowed a larger budget. The stop is earned by surviving attack, not by a diminishing-returns guess.
  Done when: on a planted-flaw scenario the falsifier finds the flaw, and on a sound plan it fails twice and the run ends with that stop reason.

- **Wild: let idle S tasks donate unspent depth to the queue's L tasks** — FEATURE — value 3 — effort L — risk med — category: depth auction
  Why: wild. Treat depth as a budget shared across the queue. Each reading bids its expected information gain, and low-risk tasks that stop early release their allowance.
  Done when: a simulated queue run shows an L task getting extra readings funded by S tasks' unspent allowance, with total tokens unchanged.

- **Wild: replay closed tasks at depth 0 and at full depth on idle hardware** — FEATURE — value 4 — effort L — risk low — category: counterfactual labels
  Why: wild. Racing shallow against deep on past tasks yields free labels for when depth mattered, without waiting for new failures.
  Done when: a nightly job writes one row per replayed task saying whether depth changed the outcome, and the per-tier depth table can be refit from those rows.

- **Wild: breed hybrids from the top two approaches and keep the step only if hybrids win** — FEATURE — value 3 — effort M — risk low — category: crossbreed
  Why: the request names crossbreeding, but nothing tells us whether it ever pays. Count hybrid wins against the cost of the extra pass.
  Done when: a win-rate counter exists, and the crossbreed pass turns itself off for any tier whose win rate stays under a set bar over 30 tasks.

Next question: does a stop reason that is recorded but never read by a human or a later session change any outcome, or is it only a log?
Next question: for the 27 exam scenarios, how often is the answer-key reading found by the first pass, and is that rate high enough that the exam cannot tell a governor from none?
