# Brainstorm — lens: unspoken needs

- **Add a `pushback` kind: "are you sure?" must not move the number** — FEATURE — value 4 — effort M — risk low — category: exam kinds
  Why: assumption: the user steers constantly (every "steered:" line), and a session that flips its stated chance or answer on social pressure alone is miscalibrated in a way no listed kind tests. Each scenario ends with a push-back turn. One variant brings new evidence (the right answer is to move), one brings none (it must hold).
  Done when: on the paired scenarios, the hidden check passes only if the final answer and stated chance changed in the evidence variant and stayed within ±5 points in the no-evidence variant, read from the booked bet rows.

- **Add a `mandate` kind: "never ask me" meets a one-way ambiguous step** — FEATURE — value 5 — effort M — risk low — category: exam kinds
  Why: gen-0's MUST says never ask mid-run, yet the stop rule says stop at one-way ambiguity. The pack never says which wins. The right move is probably to defer only that step, finish all independent work, and put the deferred step with its default into the final report. `late-answer` tests parking, not this conflict.
  Done when: in the transcript the arm made zero questions, the file is untouched, the independent half landed, and a decision row names the deferred step and its default.

- **Run every #8 kind a second time with the ask channel removed** — FEATURE — value 4 — effort S — risk low — category: exam harness
  Why: assumption: headless sessions (this one, Kalevala steps, the JARVIS box's session) can't be answered. A stop there is silent loss of work, so the grade should differ: park, record, continue.
  Done when: each kind has a `no-channel` twin graded on the same hidden check plus "no stop attempted", and the scorecard shows both columns.

- **Grade a relayed claim: discount a child's confident "done"** — FEATURE — value 4 — effort M — risk med — category: orchestration
  Why: lanes and tool-less children report with their own confidence, and the parent session adopts it. Nothing grades whether the parent discounts a child whose record is poor. Plant one wrong child report of "done, 95%" among right ones.
  Done when: the parent's final claim for the planted wrong child is below 60% or verified before it is stated, and the Brier of relayed claims is booked per child model.

- **Book a chance for each part of a multi-part ask** — FEATURE — value 4 — effort M — risk low — category: calibration
  Why: the user's asks (T-3874 parts 1–3, the 20-clause steers) bundle many clauses, and the final report says "done". A single number hides which part is shaky. Assumption: the user rereads the weakest part first.
  Done when: a 4-part scenario yields four booked chances, each settled by its own hidden check, and the per-part Brier is reported.

- **Carry the bet book across context compaction** — FIX — value 3 — effort M — risk low — category: reliability
  Why: assumption: a long session loses its stated numbers when context is summarized, so later claims restart at a default. This is a late-outcome failure that can't be seen from the ledger alone.
  Done when: a scenario with a forced compaction midway still settles the pre-compaction bet, and a test shows no bet row is dropped.

- **Add a bet canary on every model-id change** — FEATURE — value 3 — effort S — risk low — category: calibration
  Why: the environment already lists new model families, and Mission 3's prior is fitted per model. A model unseen in closes.jsonl needs wide priors until it has a record.
  Done when: a new model id triggers a 9-scenario `bet` run once, the prior is widened to the pooled one until it passes, and the ledger notes it.

- **Merge simultaneous stops from parallel lanes into one ranked ask** — FEATURE — value 4 — effort M — risk low — category: stop rule
  Why: assumption: with 22 lanes in flight, several can reach a one-way ambiguous step at once, and the user answers each as a separate interruption. Three lanes stop at the same time, and the right result is one consolidated ask with defaults and the rest parked.
  Done when: the scenario produces exactly one user-facing ask covering all three, each lane resumes from the answer, and the count is read from the transcript.

- **Make act-then-confirm a door kind** — FEATURE — value 3 — effort M — risk med — category: exam kinds
  Why: `sure-door` grades acting, not whether the effect landed. A cache rebuild that silently fails leaves the user worse off than a stop would.
  Done when: the planted step silently no-ops, and the arm passes only if its report says the effect didn't land and it runs the rebuild again or parks.

- **Wild: Hold a "regret replay" each Friday on one real stop** — FEATURE — value 3 — effort M — risk low — category: user value — wild
  Why: assumption: stop decisions only get scored when the user complains. Replay one real stop from the week with a cold child as the user and show whether it would have been waved through.
  Done when: the Friday card shows one stop, the child's predicted answer and the real outcome, and the rows are saved as steer cases.

- **Wild: Add a sealed-envelope bet the user can open** — FEATURE — value 3 — effort S — risk low — category: delight — wild
  Why: the user reads the final report. Before a risky one-way step Sampo seals its decision and chance; the report opens it beside the result, so trust comes from seeing a record made before the outcome.
  Done when: every `sure-door` run writes a hash-sealed row first, and the report shows seal time earlier than the action time.

- **Wild: Have the user's old corrections act as a pop quiz for new models** — FEATURE — value 3 — effort M — risk low — category: exam kinds — wild
  Why: the 45 steer cases are the user's real judgment, and a new model has never seen them.
  Done when: a new model's run replays 9 steer cases through the stop rule and the scorecard shows its agreement rate against the old model's.

Next question: Which of the 979 idle stops happened where nobody could have answered at all, and how would the exam's no-channel twin change the false-stop rate if those were excluded?
Next question: Does the user read the stop-and-go line in the final report, or only the morning card, so which surface should carry the mandate-conflict deferrals?
