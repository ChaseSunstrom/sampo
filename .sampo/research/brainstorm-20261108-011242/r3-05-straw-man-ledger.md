# Brainstorm — lens: straw-man ledger

- **Make a rejected option carry a strongest-version brief** — FEATURE — value 5 — effort M — risk low — category: straw-man
  Why: the ideas list covers kill reasons and steelman children, but nothing fixes *who writes the strongest version*. If the chooser writes the rejected option, it is a straw man by construction. A tool-less child that never sees the chosen plan writes each loser's best case in ≤5 lines; the chooser must then answer that text, not its own paraphrase.
  Done when: for a planted scenario whose answer key says the "rejected" option was correct, the child-written case is present in the Approach section and the kill reason quotes a claim from it.

- **Reject kill reasons that don't name a probe result** — FEATURE — value 5 — effort S — risk low — category: kill reasons
  Why: the earlier items ask for a probe per kill; the gap is a lint distinguishing "probe ran, here is its output" from "probe described". Reasons like "too complex" or "risky" without a command and an observed line fail.
  Done when: a unit test feeds an Approach with one kill reason lacking an observed output line and `fm check` fails naming that option.

- **Add a kill-reason taxonomy with a per-class overturn rate** — FEATURE — value 4 — effort M — risk low — category: calibration
  Why: assumption: kill reasons fall into a few classes (cost, risk, exists-already, premise-false, blocked). Tagging each and joining with later reopen/FIX data shows which class is wrong most often, so depth can be spent on that class.
  Done when: `fm` prints an overturn rate per class over closed tasks, and at least one class has a count from real history.

- **Force the "do less" option to be the most developed loser** — FEATURE — value 4 — effort S — risk low — category: straw-man
  Why: "do less" and "use what exists" are named in the Approach template but are the options most often dismissed in one line. Require them to have the longest steelman among rejected options and a cost estimate in tokens/lines vs. the chosen plan.
  Done when: lint fails an Approach where "do less" has fewer words than any other rejected option.

- **Run a swap test: ask a cold child to choose with the labels shuffled and the chosen marker removed** — FEATURE — value 4 — effort M — risk low — category: bias
  Why: order invariance is listed; the stronger version hides which one the author picked. If the cold chooser, shown only the options and evidence, picks differently, the ledger records a disagreement and the task gets a second probe before edits.
  Done when: a fixture where the first-listed option is the wrong one yields a recorded disagreement.

- **Make rejected approaches expire into a re-open list with a trigger condition** — FEATURE — value 3 — effort M — risk low — category: reversibility
  Why: assumption: kills are decided on facts that change (a lib upgrade, a new local model). Each kill stores the one fact that would flip it; a nightly check re-evaluates cheap ones (file exists, flag present, version ≥ N).
  Done when: changing a stored trigger fact causes `fm` to list the killed option as reopenable.

- **Score the straw-man ledger on a "winner was the loser" exam kind** — FEATURE — value 5 — effort M — risk med — category: exam
  Why: exam kinds are ambiguous/exists/race only. Add scenarios where the obvious option is wrong and the dismissed one is right (key held out); measure how often the ledger's steelman surfaces the truth vs. a no-ledger arm, per token.
  Done when: the exam has ≥9 such scenarios with a third held out, and the scorecard shows both arms.

- **Charge the ledger only on L and on S tasks that touch fix-heavy files** — PERFORMANCE — value 4 — effort S — risk low — category: depth governor
  Why: the stated risk is an S task paying L cost. Gate the full ledger by tier, but escalate when the blast radius hits a high-churn file from `fm hotfn`.
  Done when: an S task on a quiet file produces a ≤3-line ledger; one touching a hot function produces the full one.

- **Detect an unreadable steelman: flag cases where the strongest-version child agrees with the chooser** — FIX — value 3 — effort S — risk low — category: ritual detection
  Why: if every steelman ends "but the chosen plan is better," the child is being sycophantic. Track the concession rate; a rate near 100% over a window means the lens is decorative.
  Done when: the scorecard prints a concession rate and warns above a stated threshold.

- **Wild: Hold a monthly inversion day where the ledger's losers are built in spikes** — FEATURE — value 3 — effort L — risk med — category: wild
  Why: wild. Once a month, idle capacity builds the top-voted rejected option for the last 10 closed L tasks in lanes and compares test/diff size to what shipped; the gap becomes the true cost of each kill.
  Done when: a report lists ten tasks with chosen-vs-loser outcome and at least one kill labelled "wrong".

- **Wild: A kill-reason bounty paid to a child that finds the cheapest probe overturning it** — FEATURE — value 3 — effort M — risk med — category: wild
  Why: wild. Each kill gets a tool-less adversary rewarded only if it names a ≤1-minute probe that, when run, contradicts the kill. Rewards stop after a set budget, so the cost is bounded.
  Done when: on a planted false kill, the adversary's named probe runs and flips the ledger entry.

- **Wild: Keep a graveyard of killed approaches that a later brainstorm must read before proposing** — FEATURE — value 4 — effort S — risk low — category: wild
  Why: the "ideas so far" list in this very pack shows repetition risk. Feeding killed options with reasons into brainstorm packs prevents re-proposing dead ideas and highlights ones whose trigger facts changed.
  Done when: a brainstorm pack includes graveyard entries and a duplicate proposal is rejected with a reference to its entry.

- **Bind each kill to the file hash set it was decided on** — SECURITY — value 3 — effort S — risk low — category: staleness
  Why: assumption: a kill decided against an old tree silently persists. Store the hashes of files cited; if any change, the ledger marks the kill stale before the option is used or ruled out again.
  Done when: editing a cited file turns the kill's status to stale in `fm` output.

Next question: Which past closed tasks were reopened or followed by a FIX in the same area, and was the missed option already among the ones the original Approach rejected?
Next question: Does a cold child steelmanning a loser cost less than the rework from one wrongly killed option, measured in tokens on real closed tasks?
