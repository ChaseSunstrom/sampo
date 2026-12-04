# Brainstorm — lens: simplicity

- **Treat committed, clean paths as two-way** — FIX — value 4 — effort S — risk low — category: stop rule
  Why: the pack shows 1 `door_ask` on a door the classifier itself calls two-way, and `doors.gate` (doors.py:342) relies on destroy-word regexes. A path that is tracked, unmodified and reachable from HEAD can always be restored with git, so the classifier can drop the question there. Snapshots then matter only for untracked, ignored or out-of-tree paths.
  Done when: a scenario that deletes a clean tracked file produces zero stops and the file is restored byte for byte, while the existing untracked-file door scenario still stops exactly once.

- **Write a confidence only when it differs from the prior** — CLEAN — value 4 — effort S — risk low — category: ledger
  Why: 327 of 452 choice confidences (72%) sit in the 80-89 bucket and carry almost no information. Dropping the mandatory "Choice N (NN%)" ceremony from M/L plans removes that bucket. A number is booked only as a signed delta of 10 points or more, with its reason. Assumption: Mission 3's prior exists, so this follows it.
  Done when: plans with no delta write no percent, the calibration ledger gets no row for them, and `outcomes --judgment` still computes a Brier.

- **Compute calibration from closes.jsonl and retire calibration.jsonl as a store** — CLEAN — value 3 — effort M — risk med — category: ledger
  Why: 484 bets sit in calibration.jsonl beside 692 closes, and four open honesty bugs (T-3067, T-3068, T-3071, T-3073) come from the two disagreeing about windows and baselines. Assumption: every bet maps to a close row.
  Done when: `outcomes --judgment` gives the same Brier to 2 decimals from closes alone, and the writer module for calibration.jsonl is deleted.

- **Put the stop rule in one pure function with a truth table** — CLEAN — value 4 — effort S — risk low — category: stop rule
  Why: the logic is spread across doors._ambiguous, doors.gate, core.py:3880 and 3886, and the idle stop path. Nothing tests the AND as a table. One `should_stop(one_way, ambiguous, snapshot_ok)` function is called by all of them, with 8 rows in a unit test.
  Done when: all stop callsites import it, grep finds no other stop decision, and the 8-row test passes.

- **Collapse `fm decide` revisit flags into one `--until`** — CLEAN — value 3 — effort S — risk low — category: decisions
  Why: `--revisit/--check/--sunset` exist and only 9 of 623 decisions say what would change them. A single `--until <date|path|cmd>` is what the night tick fires. The three old flags become aliases and are removed after one release.
  Done when: the night tick fires a due `--until` on a fixture decision, and the three flags are gone from `fm decide --help`.

- **Measure false go with one git query** — FEATURE — value 4 — effort S — risk low — category: measurement
  Why: the stop rule has no error rate in either direction. A false go is a one-way command followed by a revert, restore or user correction within 24 hours. That needs `git reflog`, `git log --grep=Revert` and the steer ledger, with no new instrumentation.
  Done when: `sampo outcomes --judgment` prints "false goes: n/N" from a command that runs against a fixture repo with one planted revert.

- **Replace the typed-percent plan gate with a blast-and-test check** — FIX — value 3 — effort M — risk med — category: research
  Why: core.py:3886-3896 asks for research only when an Assumptions line carries a typed percent under the bar, and 55 research events record no trigger. The check is: the blast touches files with no test near them, or the stack has no card. It needs no model, and the event records which condition fired.
  Done when: a fixture task with no typed percent but an untested blast file triggers research, and the event carries `trigger: no-test`.

- **Defer Missions 6-8 until Missions 1-5 have moved a number** — CLEAN — value 3 — effort S — risk low — category: process
  Why: the Seed lists 8 Missions, and Missions 6-8 build on a prior and a stop rule that don't exist yet. A rule that a Mission starts only after its dependency's critique shows a measured delta stops the tower from adding verbs on an unmeasured base.
  Done when: `fm genesis` refuses to start Mission 6 while Mission 3's critique records no Brier or resolution change.

- **Make the five clauses a five-row policy table the code reads** — CLEAN — value 3 — effort M — risk low — category: docs
  Why: the clauses live in prose in gen-0 and the Seed, and the rules text drifts from the code. One table has the clause, its measure and its bar, and the scorecard line and the rules summary are generated from it.
  Done when: editing a bar in the table changes the scorecard line, and a test fails if a clause has no measure.

- **Wild: run a calibration-free week** — FEATURE — value 3 — effort S — risk low — category: experiment
  Why: assumption: the typed number may steer nothing. For one week, a random half of M/L plans omit the percent entirely. Compare reverts and re-fixes between the arms. A null result would justify deleting the field outright.
  Done when: the ledger tags each plan with its arm and `outcomes` prints the revert rate per arm.

- **Wild: cap every task at one stop, and decide the second** — FEATURE — value 3 — effort S — risk med — category: stop rule
  Why: the 979 idle stops include timid asking. A hard budget of one stop per task forces the second candidate to be a two-way snapshot or a recorded decision. One-way, unsnapshottable steps still stop, since the guard stays hard. Assumption: such steps are rare.
  Done when: a scenario with three ambiguous two-way forks stops at most once, and a scenario with a real one-way step still stops.

- **Wild: a nearest-neighbour twin over the 45 steer cases, with no model** — FEATURE — value 3 — effort M — risk med — category: user model
  Why: Mission 8 proposes a trained model on a few dozen labels. With 45 cases, a lookup on tool, path pattern and kind may match it. This is the "do less" form of the twin.
  Done when: on held-back steer cases it beats the static stop rule's agreement rate, or the result is recorded as a null.

Next question: Which of Sampo's six judgment-related stores (calibration.jsonl, decisions.md, ledger idle_stop, leads.jsonl, closes.jsonl, asks.json) can be derived from the others, and what is the smallest set that still settles a bet?

Next question: What fraction of the 979 idle stops had nothing queued and nothing irreversible pending, so that a one-line rule would have removed them?
