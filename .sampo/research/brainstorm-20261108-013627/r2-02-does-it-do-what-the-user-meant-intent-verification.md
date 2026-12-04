# Brainstorm — lens: does it do what the user meant (intent verification)

- **Fact-check the ask at intake** — FEATURE — value 4 — effort M — risk low — category: intake
  Why: several asks quote numbers or states ("22 'unmerged' lanes", "no code from 13:16 to 23:5x"), and the drop list holds "premise refuted by review" and "premise outdated" entries. A premise that was wrong was only found after work started.
  Done when: a planted ask claiming "7 unmerged lanes" while state shows 3 produces a one-line mismatch at capture, and the brief is built on the measured value.

- **Measure the why, not the what** — FEATURE — value 5 — effort M — risk med — category: purpose metric
  Why: asks carry reasons ("because GitHub got no code for hours", "cache reads are about 70% of tokens"). A task can satisfy the instruction and miss the purpose.
  Done when: a task whose brief has a because-clause carries a purpose metric (ship lag, tokens per first reply) read before and after, and a close with an unmoved metric is labelled "instruction done, purpose unproven".

- **Prove the ask is unmet before building** — FEATURE — value 4 — effort M — risk low — category: red-first for intent
  Why: red-first exists only for unit tests, and several asks were already satisfied (the drop list shows closed or outdated premises). An intent-level probe has to fail on the start tree.
  Done when: a task with an intent probe records its red run on the start tree, and a probe that is already green turns the task into "already true" with the evidence.

- **Check parts against the parent's clauses** — FEATURE — value 4 — effort S — risk low — category: split asks
  Why: T-3874 was split into parts 1–3, and nothing checks that the parts together cover every clause of the parent. Dropped parts leave a half-delivered ask that looks closed.
  Done when: a parent ask lists each clause with the part and done-when that covers it, and closing the last part fails if any clause is uncovered. A fixture with a dropped "one switch turns it off" clause fails.

- **Report hunks no clause asked for** — FEATURE — value 3 — effort M — risk low — category: scope
  Why: "Did it do what I meant" has an over-reach side, and a diff can contain changes nobody asked for. The existing ideas link hunks to readings but don't list the orphans.
  Done when: the close lists hunks that map to no clause of the ask or its Approach, each with a keep or split-out choice. A planted drive-by rename shows up.

- **Mine the user's acceptance rituals** — FEATURE — value 5 — effort M — risk med — category: user's own check
  Why: the asks show hand verification: restarting sampo-live by hand, hand closes, checking that GitHub received code, and reading the pane. The user already knows how they judge "meant", and Sampo doesn't learn it.
  Done when: from shell and session history, `sampo prove` proposes the command the user usually runs after a change of this kind and runs it as one of the proofs. Replaying 20 past hand checks, it names the right one in at least 14.

- **Predict which asks will be misread** — FEATURE — value 4 — effort M — risk med — category: scrutiny routing
  Why: the "missed asks" list and the corrections show that long compound asks, ones using "like", ones with pronouns, and ones that touch state the user can't see are the ones corrected. Today every ask gets the same scrutiny.
  Done when: each ask gets a misread-risk score from features, with the model's own P(accepted as meant) recorded at close and scored against later corrections. High-risk asks get a cold restate pass automatically, and the score's calibration shows on the scorecard.

- **Declare where it must hold, then read back from the far side** — FEATURE — value 5 — effort M — risk med — category: target set
  Why: asks span this machine, the JARVIS box, the plugin cache, running sessions and the live server. A fix proved here did not reach a stale session, and the live server ran old code for hours.
  Done when: a task's Close names its target set (this repo, installed copy, running process, remote box). Each target is read back from its own side, such as the process's loaded hash or the remote `sampo version`, and an unreachable target is labelled unproven rather than skipped.

- **Sweep the reported instance into its class** — FEATURE — value 4 — effort M — risk low — category: generalisation
  Why: users report one instance (a lane that was merged and still open), and the fix may cover only that shape.
  Done when: the brief lists the axes of the instance (merged or not, closed or not, hand-closed or not, count over the cap), and the proof runs a fixture over the neighbouring cells. A fix covering one cell is reported as "instance fixed, class partly proven".

- **Keep a lexicon of the user's verbs** — FEATURE — value 3 — effort M — risk low — category: vocabulary to predicate
  Why: "keep in sync", "carry on", "land", "ship after each train" and "automatic" each hid a testable meaning that was only found after a correction ("sync" included reloading plugins and carrying the session on).
  Done when: each verb in a file maps to a predicate template, learned from accepted and corrected closes, that is applied at intake. A new ask using "sync" is expanded to its checks and shown for veto.

- **Check open asks against shared budgets** — FEATURE — value 3 — effort S — risk low — category: conflicting asks
  Why: the lean-context ask (cut tokens per turn) and the ask for hooks that offer skills at the right moment both spend the same context and hook-latency budget. Nothing totals the net.
  Done when: asks that add or cut tokens, hook milliseconds or resident text are summed against the live budget, and a pair whose combined effect breaks a cap is flagged at pick time.

- **Wild: build the ask twice, blind, and diff the behaviour** — FEATURE — value 4 — effort L — risk med — category: ambiguity detection — wild
  Why: assumption: two independent builders that see only the user's words, with no brief, disagree exactly where the ask is ambiguous. That is a behaviour diff, which the plan-level race of decompositions doesn't give.
  Done when: for an L ask, two tool-limited lane builds run on fixture inputs, and each input where their outputs differ is shown as a "did you mean A or B?" with a default.

- **Wild: retrieve the nearest past objection at close** — FEATURE — value 4 — effort M — risk low — category: user's voice — wild
  Why: the steers and corrections hold the user's actual objections. A new diff resembles an old corrected one more often than Sampo notices.
  Done when: at close, the three most similar past corrections to the diff are shown with their dates, and the cold reviewer must answer whether each applies. A planted repeat of an old correction is caught.

- **Wild: file a canary ask with a hidden ambiguity each week** — FEATURE — value 3 — effort S — risk low — category: pipeline canary — wild
  Why: nobody knows whether the intake pipeline states its assumptions or silently picks one, because the evidence only appears as later corrections.
  Done when: a synthetic ask with one planted ambiguity ("sync the box") runs through the real intake in a scratch queue. The canary passes only if the brief names the ambiguity or carries a default, and a failure files a task.

Next question: Which of the user's asks were "already true" or "premise refuted" at pick time, and what did intake fail to look at that would have said so?
Next question: When the user doesn't correct a close, is that acceptance, or did they not look, and which signal separates the two?
