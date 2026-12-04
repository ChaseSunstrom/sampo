# Brainstorm — lens: inversion

- **Seal the first instinct before the race** — FEATURE — value 5 — effort M — risk low — category: thinking-exam
  Why: the inversion lens flags "a race rigged by the first instinct". Assumption: no record today of what the first plan was before `fm lane race` ran.
  Done when: a task's first-draft approach is hashed before the Approach section is written, and `fm exam` reports per task whether the winner equals that sealed instinct.

- **Report the changed-answer rate** — FEATURE — value 5 — effort S — risk low — category: observability
  Why: depth is theatre if it never changes the outcome. Assumption: no metric records whether the exhaustive pass altered the choice, or whether the change survived to close.
  Done when: `sampo scorecard` prints, per tier, the share of tasks where the final approach differed from the sealed instinct, and how many of those closed first-time-pass versus the unchanged ones.

- **Fail fake alternatives with a distance check** — FIX — value 4 — effort M — risk med — category: thinking-exam
  Why: "fake alternatives" are a listed failure. Rejected options that touch the same files by the same mechanism are one option in three phrasings.
  Done when: an Approach section whose options share more than a set threshold of touched files and plan tokens fails `fm check`, and a planted all-same-option fixture is caught.

- **Demand a run probe for every rejected approach** — FEATURE — value 5 — effort M — risk med — category: straw-man ledger
  Why: this is the straw-man ledger lens. A kill reason that is only prose can't be falsified.
  Done when: each rejected option carries a kill reason plus a probe command and its recorded exit or output, and a rejected option without a run receipt blocks close for M and L tasks.

- **Cap exhaustive thinking by tier, and audit the skips** — PERFORMANCE — value 5 — effort M — risk low — category: depth governor
  Why: the system prompt and MASTER.md say an S task must not pay an L task's cost. The exam scores tokens per verified result. Assumption: no hard S ceiling exists.
  Done when: S tasks over a token ceiling for thinking get flagged. A sample of the S tasks that skipped depth is re-run at full depth, and the regret rate (full depth would have changed the answer) is reported.

- **Stop on marginal yield, not on count** — FEATURE — value 4 — effort M — risk med — category: depth governor
  Why: this is the depth governor lens, and it also guards against analysis paralysis. Each new reading or approach should add a new failure mode; after N rounds with none, stop and commit.
  Done when: the thinking step logs "new failure modes per round", halts after two empty rounds, and records the decision with `fm decide`. A fixture with a known answer terminates in at most the expected round count.

- **Score precision as well as recall of readings** — FIX — value 4 — effort S — risk low — category: thinking-exam
  Why: the exam scores "readings considered vs answer key". Listing twenty readings games recall. Assumption: no precision penalty exists.
  Done when: padding a response with implausible readings lowers its exam score. A planted padded-list scenario scores below a tight correct one.

- **Add "obvious" scenarios where the right depth is zero** — FEATURE — value 4 — effort S — risk low — category: thinking-exam
  Why: the kinds are ambiguous, exists and race. None rewards restraint, so a model can't be told off for over-thinking a one-reading task.
  Done when: the exam gains an `obvious` kind with a held-out third, and listing alternatives or asking a question there scores negative.

- **Lint rituals: the same Approach phrasing across tasks** — CLEAN — value 3 — effort S — risk low — category: docs
  Why: "ritual lists that all read alike" is a listed failure, and the standing coverage rule already rejects templated cells. Apply the same test to Approach sections.
  Done when: a lint flags two Approach sections sharing a long run of identical wording across different tasks, with a planted pair as the fixture.

- **Require crossbreeds to beat both parents** — FEATURE — value 4 — effort M — risk med — category: thinking-exam
  Why: the request says "crossbreed". A combined plan that is just the union of two proposals proves nothing.
  Done when: a crossbred candidate is accepted only if it passes a probe that each parent fails, and a concatenation fixture is rejected.

- **Wild: run a placebo depth arm** — FEATURE — value 4 — effort L — risk low — category: measurement
  Why: wild. Run matched tasks with ritual-only depth (the right-looking sections, no real probes) against real depth. If outcomes and survival are indistinguishable, the ritual is cut.
  Done when: `fm exam` prints a real-versus-placebo delta on held-out scenarios, with a written rule for what delta keeps the practice.

- **Wild: pay a devil's-advocate lane only for a failing probe** — FEATURE — value 4 — effort L — risk med — category: agents
  Why: wild. An adversary lane that is rewarded only when it produces a runnable probe that fails the leading plan can't rubber-stamp the leader.
  Done when: for L tasks, the adversary's output is a command that ran against the leader, either failing it (the plan is revised) or passing it (logged as the leader surviving).

- **Wild: pre-register a one-line prediction and credit only surprises** — FEATURE — value 3 — effort S — risk low — category: delight
  Why: wild. A short "I expect the answer is X" written before thinking turns the exhaustive pass into a testable bet, and the close card can show "depth changed my mind".
  Done when: the close card shows predicted versus final, and tasks where they differ are counted in the changed-answer rate.

- **Wild: count paralysis as a failure the exam can see** — FIX — value 3 — effort M — risk low — category: thinking-exam
  Why: wild. A scenario with a time or token box where the best answer is "commit to the dominant reading now, note the risk" would punish the opposite failure.
  Done when: the exam includes boxed scenarios, and a response that exhausts the box without committing scores zero.

Next question: Does the answer key itself favour long lists, and has a cold child been asked which of its readings no real user would mean?
Next question: How much of the thinking cost sits in Sampo's own session steps compared with Claude's, and can the changed-answer rate be measured per model?
