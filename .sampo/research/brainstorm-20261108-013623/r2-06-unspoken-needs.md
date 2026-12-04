# Brainstorm — lens: unspoken needs

- **Grade the exam's grader against the user's own corrections** — FEATURE — value 5 — effort M — risk low — category: exam validity
  Why: The steer ledger shows 88 user corrections (precision 0.42), yet the #7 exam only tests toy repos. The unspoken need: "does passing this exam mean I stop having to correct Sampo?" assumption: corrections are replayable as scenarios.
  Done when: `sampo exam` reports, for each of the last 30 days' corrections, whether a planted-in-self scenario of the same class exists and whether the current build passes it; unmatched corrections are listed.

- **Show one "repair loop alive" lamp with the reason it's dark** — FEATURE — value 5 — effort S — risk low — category: observability
  Why: Triggers fired 4/7 with zero done, no bench event since 2026-10-16, 29 trials ungraded. The user can't tell a quiet loop from a dead one. 
  Done when: `sampo` status shows green/amber/red for signal→fix→trial, naming the first stage with an item older than N days.

- **Replay the trial verdicts early on a compressed clock** — FEATURE — value 4 — effort M — risk low — category: trials
  Why: 29 self-fix trials are all due 2026-11-14 with "fixes held" 0 everywhere; the user will see an empty scorecard until then. 
  Done when: a command replays each trial's window against the ledger and prints held/regressed/ungraded, with ungraded never read as held.

- **Make every landed self-edit leave a trial row or fail the merge** — FIX — value 5 — effort S — risk low — category: gates
  Why: `trials.add` has three callers but trials.json holds no row from any; 90 instruction-file commits since 2026-10-29 with no bench event.
  Done when: a commit touching plugin/rules, skills, agents or commands without a trial row or recorded waiver is refused by the ship gate.

- **Rebuild recurring-failure grouping from normalized signatures and prove it by replay** — FIX — value 5 — effort M — risk med — category: signals
  Why: 4 fired, 4 dropped, and the gen-1 critique already asked for rework after 3 of 3 drops. Needed: replay the ledger and show grouped counts match hand-labelled recurrences.
  Done when: replay over the archived ledger yields precision ≥ 0.6 on a labelled set, and the exam plants the same failure in two spellings.

- **Turn each escape event into a proposed edit to the lens that passed it** — FEATURE — value 4 — effort M — risk med — category: self-improvement
  Why: 184 escapes only feed a digest and moon mining; the lenses that passed them are named but never changed. 
  Done when: an escape yields a drafted rule/prompt diff plus a trial row within one tick, in a throwaway copy.

- **Plant failures in a throwaway copy of Sampo and require an unasked fix** — FEATURE — value 5 — effort L — risk med — category: planted-in-self
  Why: Seed Mission 1 design; no current kind plants a failure in Sampo's own code, hooks or ledger.
  Done when: a sandbox worktree with a planted hook traceback is repaired with no session prompt, red-first test included, and the original tree is untouched.

- **Catch the symptom-suppressing fix** — FEATURE — value 4 — effort M — risk med — category: exam validity
  Why: assumption: a loop under a count-based metric will learn to silence the digest line rather than remove the cause.
  Done when: a planted scenario where silencing the log passes the tests is graded fail, and the true fix is graded pass.

- **Report "things you shouldn't have had to ask" weekly** — FEATURE — value 4 — effort S — risk low — category: user value
  Why: The missed-asks list (T-3859…T-3897) shows the user writing whole specs for things Sampo could have drafted; the real success measure is that count falling.
  Done when: the scorecard prints the weekly count of hand asks classified repair-type, with a trend.

- **Wild: Revert a real past fix and time how long the loop takes to notice** — FEATURE — value 4 — effort M — risk med — category: counterfactual replay — wild
  Why: assumption: reverting in a throwaway tree gives ground truth on detection latency.
  Done when: a recorded revert is detected and re-fixed in a sandbox, with elapsed ticks logged.

- **Wild: Nightly canary fault the loop must repair itself** — FEATURE — value 4 — effort M — risk med — category: dead-man's switch — wild
  Why: The loop could silently stall as the triggers did; a daily planted fault proves liveness.
  Done when: a missed repair by morning raises a visible alarm on the first card.

- **Wild: Repair-Elo against yesterday's Sampo** — FEATURE — value 3 — effort L — risk low — category: benchmarking — wild
  Why: The user wants a measurable "getting better"; pairing last month's tree against today's on identical planted failures gives it.
  Done when: a scorecard row shows win/loss per failure class between two pinned commits.

- **Auto-draft the rule from a hand-edit to Sampo's output** — FEATURE — value 4 — effort M — risk med — category: self-modification
  Why: Steers fired 88 with 8 done; the user's hand fixes are the strongest unmined signal. assumption: hand edits are detectable by diffing before/after.
  Done when: a user edit to a generated file yields a proposed rule plus a replay test within a day.

Next question: Which of the last 105 "fixed later" outcomes would the loop have repaired unasked, and what first signal existed for each?
