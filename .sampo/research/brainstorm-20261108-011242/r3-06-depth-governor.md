# Brainstorm — lens: depth governor

- **Randomize depth on a small slice so history can be learned from** — FEATURE — value 5 — effort M — risk med — category: calibration
  Why: the ledger only records outcomes at the depth that was chosen, so any fitted knee is confounded. Hard tasks got deep thinking and easy ones didn't. Assumption: nothing assigns depth at random today.
  Done when: 1 in 10 non-L tasks gets a depth drawn at random from {tier-1, tier, tier+1}, the draw is logged, and a test shows the fitted per-tier knee comes from randomized rows only.

- **Count novelty by canonical failure-mode key** — FEATURE — value 4 — effort S — risk low — category: measurement
  Why: "stop when new failure modes per token drops" needs a countable unit. The earlier ideas count overlap loosely. Assumption: readings are free text.
  Done when: each reading line is reduced to a (area, symptom class, trigger) key, and a unit test shows two paraphrases of one mode collapse to one key while two distinct modes do not.

- **Stop with a missing-mass estimate (Chao1 / capture-recapture)** — FEATURE — value 4 — effort M — risk med — category: stopping rule
  Why: a bare "yield dropped" rule stops too early on a lucky dry streak. Two independent passes (tool-less children or lanes) give an overlap-based estimate of how many modes remain unseen. Assumption: keys from the previous idea exist.
  Done when: on the 27 scenarios the estimator's predicted unseen count correlates with the answer key's real miss count (rank correlation ≥ 0.5, recorded in the exam line).

- **Credit a reading only if it survived to close or outcome** — FEATURE — value 4 — effort M — risk med — category: yield accounting
  Why: yield claimed in the Approach section is cheap to inflate. Credit should require that the mode shows up in a test, a diff hunk, a kill probe, or a later FIX touching the same files. Assumption: close receipts and FIX task links are queryable.
  Done when: `sampo scorecard` prints credited versus claimed yield per tier, and a planted padded-reading task shows claimed > 0 with credited = 0.

- **Stop a race when the candidate diffs converge** — PERFORMANCE — value 4 — effort S — risk low — category: race cost
  Why: the third lane is waste when lanes 1 and 2 touch the same files with the same hunk shape. Assumption: diff shape is cheap to compare (file set plus hunk-header overlap, no model).
  Done when: `fm lane race` skips launching further lanes when the first two diffs share ≥ 80% of files and hunk anchors, logs "converged", and a fixture where they diverge still launches all lanes.

- **Key the depth knee by model id, with a widened cold start** — FEATURE — value 4 — effort M — risk med — category: calibration
  Why: the model families change every release (Fable, Opus, Sonnet, Haiku 5.x), and the Kalevala SESSION_K rationale already changed once on 2026-11-08. A knee fitted on an older model is stale. Assumption: the ledger records the model per task.
  Done when: a new model id starts from its nearest family's knee, runs at a higher randomized-depth rate for its first 30 tasks, then fits its own, and a test covers each of the three stages.

- **Pick the next thinking step by yield per token across step types** — FEATURE — value 3 — effort M — risk med — category: allocation
  Why: readings, approaches, falsifiers, probes and races have very different plan-changing rates per token. A greedy chooser would spend where the measured rate is highest. Assumption: the per-type flip counts from earlier ideas exist.
  Done when: the governor prints a ranked next-step menu with expected yield per 1k tokens, and a replay over closed ledgers shows it reaches the final plan in ≤ the tokens of the fixed order.

- **Keep a fixed-count governor as the permanent control arm** — CLEAN — value 3 — effort S — risk low — category: simplicity
  Why: the standing rule says a free arm that beats the session arm is a top gap. "Exactly N readings per tier" is the zero-model baseline every fancy stop rule must beat on credited yield per token.
  Done when: `fm exam` reports both arms per tier and fails the governor change if it doesn't beat the baseline at the lower confidence bound.

- **Floor depth on guard paths and fall back to fixed defaults when the ledger is bad** — SECURITY — value 4 — effort S — risk low — category: safety
  Why: tuning depth down on edits to the Ward, hook wiring or the exam key is the same hazard as loosening a guard. A missing or corrupt ledger must not mean zero thinking. Assumption: the protected-path list from the self-edit fence can be reused.
  Done when: a task touching a protected path ignores any fitted reduction, and a test with a truncated ledger returns the per-tier defaults, not 0.

- **Score the recall-versus-tokens curve in the exam** — FEATURE — value 4 — effort M — risk low — category: exam
  Why: the exam scores only the endpoint (readings versus key). The governor is a stopping rule, so it needs the whole curve and a score for stopping point versus the knee.
  Done when: each scenario run emits (tokens, key items found) points, the scorecard prints area-under-curve and stop regret, and a deliberately early stopper scores worse than the shipped one.

- **Stop brainstorm rounds on the unique-idea rate** — PERFORMANCE — value 4 — effort S — risk low — category: brainstorm cost
  Why: this pack carries thousands of prior ideas, and themes such as trigger exams, the ceiling register and lean ratchets recur dozens of times. Round 3 is already mostly repeats. This is the evidence-backed use of the open lens-scaling task T-0829.
  Done when: each round logs how many ideas had no near-duplicate in the prior set, the next round isn't launched below a threshold, and the stop reason lands in the round receipt.

- **Generate the depth policy as a readable page** — FEATURE — value 2 — effort S — risk low — category: docs
  Why: the knobs sit in a ledger the user never sees. A generated table (tier, readings cap, stop rule, credited yield, regret, last fit date, model) gives the user something to override.
  Done when: `sampo depth policy` prints the table from the ledger, the same output appears in MASTER.md between generated markers, and an override line is honored on the next task.

- **Wild: shadow deep pass on sampled closes using idle hardware** — FEATURE — value 4 — effort M — risk low — category: counterfactual
  Why: after a shallow task closes, a deep pass runs offline on the same brief. If it surfaces a plan-changing mode, that is a measured under-thinking miss with no risk to the original work. Assumption: idle local or cheap-model capacity exists.
  Done when: 1 in N closed S/M tasks gets a shadow pass, the miss rate per tier is on the scorecard, and the shadow result never touches the task's files.

- **Wild: detect a stuck thinker by compression ratio, with no model call** — FEATURE — value 3 — effort S — risk low — category: loop detection
  Why: when a new reading compresses to almost nothing given the earlier ones, it is redundant. It is also a cheap tripwire for a Smith or Kalevala session going in circles.
  Done when: a fixture of five near-repeat readings trips the detector on the third, a fixture of five distinct readings never trips, and the check costs under 5 ms.

- **Wild: distil the stop rule into a readable decision tree after ~500 ledgers** — FEATURE — value 3 — effort L — risk med — category: self-modification
  Why: a small tree over reading count, overlap, tier, area churn and model, trained on credited yield, can be committed as a plain rules file the user edits. It replaces fitted constants nobody can read.
  Done when: the tree file is generated, replay-gated against the baseline arm, and a hand edit to one split changes the next task's stop point.

Next question: Can credited yield be computed fully from the ledger today, or does close-time attribution of a reading to a diff hunk, test or later FIX need new fields?
Next question: How many closed tasks per tier exist with a recorded depth and a reopen or FIX outcome, and is that enough to fit a knee without the randomized slice?
