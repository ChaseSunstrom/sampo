# Brainstorm — lens: inversion

- **Inherit the parent's decision tree in split tasks** — FEATURE — value 4 — effort M — risk low — category: cost
  Why: L work is split into parts (T-3874 into T-3881/3882/3883), and each part would pay a full Approach again. Assumption: parts currently re-derive readings from scratch.
  Done when: a child task opens with its parent's tree, re-opens only nodes it flags as changed, and a test shows the child's thinking tokens are at most 30% of a standalone S task's on the same brief.

- **Park the tree after the choice** — PERFORMANCE — value 4 — effort M — risk med — category: context
  Why: cache reads are about 70% of all tokens, and a long Approach section is re-read on every later turn. Exhaustive thinking therefore costs its length times the turns remaining. Assumption: the Approach text stays resident until close.
  Done when: after the pick, the tree goes to a file and only a pointer plus a verdict line stays in context. A fixture shows the same task closing with fewer cumulative input tokens and the rejected-approach list still retrievable.

- **Filter approaches through standing steers before listing them** — FEATURE — value 4 — effort S — risk low — category: waste
  Why: more than 60 steers are in force, many of them hard bans (no blocking on the user, no mid-run asks, gen-0 never changes). An approach that breaks one is a fake alternative that costs tokens.
  Done when: a candidate approach matching a steer is printed pre-killed with the steer's date and quote, and a scenario that plants a steer-violating option shows it never reaches the race.

- **Order depth by premise falsification first** — FEATURE — value 4 — effort S — risk low — category: ordering
  Why: five recent dropped items died on a refuted or outdated premise (the skipped-test-files claim, the stale baseline red, the fork-server idea measured at 4.5%). Each had already been given full depth.
  Done when: the thinking template requires one premise probe whose result is recorded before any reading list, and a refuted premise ends the pass with a drop and no approaches written.

- **Test the exam judge for verbosity bias** — FIX — value 4 — effort S — risk low — category: exam validity
  Why: the exam scores readings and approaches against an answer key. A judge that likes length rewards ritual padding, which is the failure this task is meant to avoid.
  Done when: each scenario has a padded and a terse answer with identical key coverage, and the score gap between them stays under a set tolerance, reported on the scorecard.

- **Re-tier from the actual diff and flag chronic under-tiering** — FIX — value 3 — effort M — risk low — category: tiering
  Why: depth scales by S/M/L, so an L labelled S gets no thinking at all. Assumption: tier is set at filing and never rechecked.
  Done when: at close, tier is recomputed from diff size and `fm graph blast`, and a mismatch of two or more steps is logged per filer. A planted mislabelled task is caught.

- **End every thinking pass in a filed artifact** — FEATURE — value 3 — effort S — risk low — category: anti-paralysis
  Why: Kalevala already treats a session that files nothing as failed. The same rule fits thinking.
  Done when: a pass ends in exactly one of decision, ask, or time-boxed spike, and a pass that produces none is counted as failed on the scorecard.

- **Turn probe-proof uncertainty into a spike** — FEATURE — value 3 — effort M — risk med — category: stop rule
  Why: stopping on low marginal yield wastes the uncertainty that remains. `lane spike` already exists. Assumption: today the options are keep thinking or guess.
  Done when: if two probes in a row fail to narrow the readings, the pass opens one capped spike lane with a stated question, and a fixture confirms it opens and that the spike's result enters the tree.

- **Scale depth by churn and FIX history in the blast radius** — FEATURE — value 4 — effort M — risk low — category: depth calibration
  Why: `sampo hotfn` already ranks functions by churn × size × FIX touches. A one-line change to a hot function deserves more thought than a large change to cold docs.
  Done when: the depth tier receives the hotfn score of the touched files, and a comparison on 20 closed tasks shows it separates reopened tasks from clean ones better than S/M/L alone.

- **Audit approach diversity across model families** — FEATURE — value 3 — effort M — risk low — category: correlated blind spots
  Why: cold reviews by a different model are already a steer. Several brainstormers sharing one model will agree on the same wrong set.
  Done when: two families produce approach lists for the same brief and the overlap is logged. Overlap above 90% on a brief where an answer-key reading is missed by both counts as a diversity failure in the exam.

- **Add a per-message depth dial with a regret ledger** — FEATURE — value 3 — effort S — risk low — category: user control
  Why: assumption: a user in a hurry can't tell Sampo to skip the ceremony without fighting it, and "tokens per verified result" is exactly what they pay for.
  Done when: a `quick:` or `deep:` prefix sets depth for that task, and the ledger records whether the task later reopened. Over a month it shows regret per setting.

- **Wild: lazy-twin bounty** — FEATURE — value 3 — effort L — risk med — category: depth pricing
  Why: wild. A cheap-model lane is paid only for matching the deep lane's final diff at a fraction of the cost. A class where the twin always matches loses its mandatory depth. A class where it fails keeps it.
  Done when: a per-class table of twin-match rates exists and drives the tier default for at least two task kinds, behind a replay gate.

- **Wild: autopilot flag** — FEATURE — value 3 — effort S — risk low — category: self-report
  Why: wild. The thinker states in one bit whether the brief matches something it has done before or is genuinely novel. That flag is later correlated with outcomes. Ritual thinking on a novel task, or novelty claimed on a routine one, becomes visible.
  Done when: the flag is logged per pass, and the scorecard shows reopen rate by flag value.

- **Wild: stop-loss with a next-five-minutes note** — FEATURE — value 2 — effort S — risk low — category: anti-paralysis
  Why: wild. Every pass carries a token stop-loss set at the start. When it trips, the thinker must write what it would investigate next, so the stop is auditable and resumable and doesn't feel like abandonment.
  Done when: a pass that hits the stop-loss writes the note file, and a later pass can resume from it.

Next question: which closed tasks reopened because of a missed reading rather than a bad implementation, and are there enough of them to tune depth from, or does the first step have to be labelling them?
Next question: what do the 27 exam scenarios not cover that real `ambiguous` and `exists` failures look like in this repo's own history?
