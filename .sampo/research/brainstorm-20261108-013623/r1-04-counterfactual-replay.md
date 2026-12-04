# Brainstorm — lens: counterfactual replay

- **Tabulate self-edit survival from git and the ledger** — FIX — value 5 — effort S — risk low — category: measurement
  Why: 90 instruction-file commits since 2026-10-29, and the "which self-edits were hand-fixed or reverted" question is open. Nothing joins the commits to the later FIX or revert commits and the escapes that name the same files.
  Done when: `sampo selfedits --survival` prints one row per commit (held, fixed within 7 days, reverted, first signal) and the counts reconcile with `git log`.

- **Replay signal history through the repair loop at the pinned tree** — FEATURE — value 5 — effort L — risk med — category: counterfactual exam
  Why: the seed says the signals are collected but fixes still wait on a session. Replay friction, escape and miss events in date order against a worktree pinned at each day's commit. Score the loop on how many later hand-FIX commits it would have proposed unaided, and how many days earlier.
  Done when: `sampo exam replay --from 2026-10-04` reports hindsight recall and median days gained, and a no-op loop scores 0.

- **Backfill trial verdicts by replay and calibrate against the real ones** — FEATURE — value 4 — effort M — risk low — category: trials
  Why: 29 trials are ungraded and the first real verdict falls due 2026-11-14. Grade each now by replaying its post-edit window with and without the edit, then compare to the verdicts that land.
  Done when: each trial row carries a `replay_verdict` and, after 2026-11-14, an agreement rate prints on `sampo trial`.

- **Grade the recurring-failure grouping by replay** — FIX — value 4 — effort M — risk low — category: triggers
  Why: recurring-failure fired 4, dropped 4, precision 0.00, and the gen-1 critique's rework didn't help. Replay all 184 escapes through candidate groupings (by file, lens, error signature, task kind). Score each against what the user dropped or accepted.
  Done when: the grouping with the best precision on the replay is the one wired in, and the table of alternatives is in the ledger.

- **Run the leave-one-steer-out exam** — FEATURE — value 4 — effort M — risk med — category: counterfactual exam
  Why: 88 steers fired and 8 were done, so the loop rarely turns a correction into code. Hide steer N, give the loop steers 1..N-1 plus the ledger, and see whether it writes a rule that matches N.
  Done when: a scenario kind `steer-holdout` has at least 9 cases and reports a match rate, with a held-out third.

- **Replay escapes through alternative lenses** — FEATURE — value 4 — effort M — risk low — category: verifying
  Why: each of the 184 escape events names the lenses that passed it, but only the digest and moonscale consume them. Re-run the original diff through the other lenses and models to build a catch matrix, then retune the lens set from it.
  Done when: `sampo lenses --matrix` shows catch rate per lens over the escapes, and one lens change is proposed from it.

- **Count rule hits across history** — FEATURE — value 3 — effort M — risk low — category: rule hygiene
  Why: `sampo rule add` registers no trials, and rules are added without any check of reach. Replay all past transcripts against each rule to count how often it would have fired. Flag rules that fire zero times or only before their own date.
  Done when: `sampo rule audit` lists hits per rule and every rule has a count.

- **Compare self-edit twins on paired briefs** — FEATURE — value 4 — effort L — risk med — category: gates
  Why: no bench event since 2026-10-16 while 90 edits landed. For a landing edit, run 10 sampled closed briefs with tool-less children on the parent instruction file and the child file. Compare escapes and tool calls on the pairs.
  Done when: a self-edit lands only with a paired diff attached, and a deliberately harmful edit shows a worse pair in a test.

- **Wild: replay the ledger with its events shuffled (placebo ledger)** — FEATURE — value 3 — effort S — risk low — category: inversion
  Why: assumption: a loop that still "fixes" things when dates and task identities are permuted is reacting to ledger format, not substance. Run the loop on the shuffled ledger as a control arm.
  Done when: the placebo arm's proposed-fix count is below half the real arm's, or the exam fails loudly.

- **Wild: show a multiverse diff on the morning card** — FEATURE — value 3 — effort L — risk med — category: delight
  Why: assumption: the user trusts self-edits more if shown the day they didn't have. Re-run yesterday's finished briefs on yesterday's Sampo versus today's, tool-less, and show the three most different outcomes.
  Done when: the card shows three paired outcomes with a one-line cause each, and costs less than the set cap.

- **Wild: build a time-capsule tree store for exact replay** — CLEAN — value 3 — effort M — risk low — category: infrastructure
  Why: assumption: ledger rows carry no plugin tree hash, so replay can only approximate the Sampo each event ran under. Stamp every event with its tree hash and keep a shallow archive of each pinned tree.
  Done when: any ledger event from the last 30 days restores its tree with one verb and the test suite passes on it.

- **Compare the loop's fix latency against the human baseline** — FEATURE — value 4 — effort S — risk low — category: scorecard
  Why: the seed says "without being asked" is the unmet #7 clause. Compute days from first friction or escape line to hand fix for the 105 fixed-later tasks. That median is the number the loop must beat.
  Done when: the scorecard shows median hand latency and the loop's latency on the replay, with the target stated.

Next question: Which of the 105 fixed-later tasks have a recoverable pre-fix tree and original brief, so the replay set is real rather than reconstructed?
Next question: Does the user ever read the replay verdicts, or would they only act on a one-line "this edit would have cost N escapes" gate at landing?
