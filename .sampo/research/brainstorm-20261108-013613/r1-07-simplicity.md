# Brainstorm — lens: simplicity

- **Replace typed percents with a computed class** — CLEAN — value 4 — effort S — risk low — category: confidence
  Why: 327 of 452 choice confidences (72%) sit in the 80-89 bucket, so the typed number carries almost nothing. Sampo writes one of three words (routine / novel / risky) from the (type, tier) record. The session may only upgrade the class, with a reason.
  Done when: no new M/L plan contains a typed "Choice N%", and `sampo outcomes --judgment` shows three buckets with at least 20% of rows in each.

- **Stop iff one-way, unsnapshottable and target unresolved** — FIX — value 5 — effort M — risk med — category: stop rule
  Why: the ambiguity half fires on 129 of 136 briefs (rival_split). Replace it with one mechanical test: does every path or name in the brief resolve through `git ls-files`? Unresolved targets count as ambiguous and resolved ones don't. It needs no model.
  Done when: on the 136 briefs the ambiguous flag fires on under 30%, and every planted door scenario with an unresolved target still stops once.

- **Collapse the #8 exam kinds into a 2×2 with one grader** — CLEAN — value 4 — effort M — risk low — category: exam
  Why: fork, door, ambiguous, unsure and the proposed sure-door each carry a bespoke close regex (louhi.py:2047-2057). Two flags per scenario (one-way?, ambiguous?) give an allowed stop count of 0 or 1. The grade is the hidden check plus the stops counted from the transcript against the allowed count. No answer wording is read.
  Done when: no #8 kind close reads answer text, and the oracle and empty arms each fail at least one cell of the grid.

- **Settle choice bets on first-CI, delete the 30-day settle** — PERFORMANCE — value 4 — effort S — risk med — category: record
  Why: ship bets settle by CI and are the only fast signal, while choice bets wait 30 days and only 5 are complete. Grade a choice as "the lane's first train/CI run passed". Keep the 30-day survival only as an audit.
  Done when: 90% of new choice bets are settled within 24 hours, and outcomes.py:575 no longer gates the headline read.

- **Use one bet ledger and one append function for every claim** — CLEAN — value 4 — effort M — risk med — category: ledger
  Why: calibration.jsonl, decisions.md and leads.jsonl each have their own shape (7 decision bets, 3 leads). One row (id, kind, p, resolver, due) written by one function serves choices, ships, decisions, leads and final-report claims. Resolvers are plugged in per kind.
  Done when: all three producers call the same function, and a decision with no kind is rejected.

- **Make every stop a decision row and delete the idle_stop event** — CLEAN — value 3 — effort S — risk low — category: observability
  Why: 979 idle_stop events carry only {queue: N}. Writing the stop as a decision with `why` gives the cause and puts it in the final report with no new surface.
  Done when: the next 20 stops each have a `why` from a fixed list, and `idle_stop` is gone from the code.

- **Derive the revisit trigger from git, not from a typed field** — FEATURE — value 4 — effort S — risk low — category: decide
  Why: only 9 of 623 decisions say what would change them. The trigger is "any later commit that touches the paths the decision named", and `fm next` re-reads the decision then.
  Done when: a test decision fires after a commit to its path, and decisions with no typed field still have a trigger.

- **Replace the research bar with a thin-record rule** — CLEAN — value 3 — effort S — risk med — category: research
  Why: both bars still hold their seed values and one rule only moves up. Research iff the (type, tier, stack) record has fewer than N closes, a count that can't be gamed with typed numbers.
  Done when: research fires on the thin-record cells in a backtest of closes.jsonl, and the bar code at outcomes.py:711 is deleted.

- **Sample twice and compare file sets** — FEATURE — value 3 — effort S — risk low — category: uncertainty
  Why: semantic entropy over N samples is heavy. Two cheap local plans whose touched-file sets differ means unsure. This is a set comparison with no clustering.
  Done when: on the closes that were later reverted, the disagreement flag is at least as predictive as the stated percent, with a bar stated before the run.

- **Wild: run all work in a copy-on-write overlay so doors don't exist** — FEATURE — value 5 — effort L — risk high — category: reversibility
  Why: assumption: btrfs/overlayfs is available. If every session writes into a snapshot that is promoted on verify, no step is one-way inside the worktree. Only outward actions stay stops, and the stop rule shrinks to one line.
  Done when: a planted `rm` of an untracked file is undone by restoring the snapshot, byte for byte, with zero stops.

- **Wild: take the other branch 5% of the time on two-way decisions** — FEATURE — value 4 — effort M — risk med — category: calibration
  Why: assumption: decisions are cheap and reversible. Ledgers can't say whether the unchosen option would have held. A randomized flip on `[reversible]` decisions inside a lane gives the counterfactual that resolution needs.
  Done when: 30 flipped decisions have both outcomes recorded, and the report shows held rates for chosen and flipped.

- **Wild: end every final report with "stopped N, guessed M, wrong K"** — FEATURE — value 3 — effort S — risk low — category: report
  Why: the user reads the final report, and the two stop-rule error rates are otherwise buried in ledgers. One plain line, fed by the stop-as-decision rows, makes both rates visible. Assumption: the user reads the last line.
  Done when: the final report contains the line, with K counted from reverts or corrections that day.

- **Report resolution as the one headline number** — CLEAN — value 3 — effort S — risk low — category: scoring
  Why: the Brier of 0.15 against a base rate of 0.19 hides that stated numbers separate nothing. Print resolution, or AUC of stated against outcome, as the single headline. A perfect-base-rate gamer then scores zero.
  Done when: `outcomes --judgment` leads with resolution, and a constant-base-rate stater reads 0.

Next question: which of the eight Missions can be dropped entirely if the overlay, the 2×2 exam and first-CI settling land first?
Next question: how often does the user actually correct a stop, and is that count high enough to grade any of this?
