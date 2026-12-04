# Brainstorm — lens: counterfactual replay

- **Replay the 184 escapes through a changed self** — FEATURE — value 5 — effort M — risk low — category: exam/replay
  Why: 184 `escape` events name the task, the defect and the lenses that passed it, yet only friction.py and moonscale.py read them. For each escape, check out the pinned tree, apply the candidate self-edit (rule, lens or hook), and rerun the review step with no model where possible. Grade whether the edit would have caught the defect. Escapes are free ground truth for #7 and #6.
  Done when: `sampo exam replay --escapes` prints per-escape caught/missed for a candidate edit, and a known-useful historical edit catches at least one escape its parent missed.

- **Backfill verdicts for the 29 ungraded trials by replay** — FEATURE — value 5 — effort M — risk low — category: trials
  Why: all 29 trials are self-fix with no grade, and the first falls due 2026-11-14. For each, replay the ledger and friction events recorded after its registration against the tree with and without the edit. Did the failure signature recur? Compare against the real verdict when it matures, to calibrate the replay.
  Done when: every trial row carries a replay verdict, and after 2026-11-14 the replay and real verdicts agree on a stated share of matured rows.

- **Grade the recurring-failure grouping on the user's real history** — FIX — value 4 — effort M — risk low — category: triggers
  Why: recurring-failure fired 4 times and was dropped 4 (precision 0.00), and the gen-1 critique's rework was dropped again. Replay all logged failures through the old and new grouping. Score each group against whether the user or a session later fixed that same root cause.
  Done when: `sampo triggers --replay` reports precision for both groupings on the same history, and the new one is higher.

- **Reverse-apply past landed fixes as planted failures** — FEATURE — value 5 — effort L — risk med — category: exam/planted-in-self
  Why: the exam's #7 kinds plant failures in toy repos, never in Sampo. 105 tasks were "fixed later" and 16 reverted, so real fix diffs exist. In a throwaway worktree, reverse-apply a historical fix at its parent commit, restore the signals as they were (ledger lines, friction), and see whether the loop re-detects and re-lands an equivalent fix. Grade by the planted defect's own test, not by diff similarity.
  Done when: ≥9 scenarios, a third held out, run unattended, each failing red before the loop and green after only if the loop acted.

- **Replay the pre-fix state of every steer** — FEATURE — value 4 — effort M — risk low — category: anticipation
  Why: steer fired 88 and was done only 8 times, so most user corrections never become fixes. For each of the user's steers and corrections, rebuild the state the day before and ask whether the current loop would have produced the correction unasked. The corrections are the answer key.
  Done when: a table lists each steer, with the earliest signal and whether the present loop fires on it. The unpredicted share becomes a scorecard number.

- **Run the loop with and without a signal (placebo ledger)** — FEATURE — value 3 — effort M — risk low — category: exam/validity
  Why: a loop that fixes things whether or not signals exist is measuring format. Replay the same week with the ledger shuffled or the signal ablated. A real loop must fix less, or fix different things.
  Done when: the exam reports a signal-dependence score, and a loop given a shuffled ledger scores below one given the real ledger.

- **Date each hand-fix against the earliest catchable signal** — FEATURE — value 4 — effort M — risk low — category: lead-time
  Why: the 90 instruction-file commits and 105 later-fixed tasks include hand-made repairs. For each, find the first ledger or friction line that could have triggered it. Score the loop by lead time, from first signal to landed fix.
  Done when: the median hand-fix latency is reported, and the loop is graded by whether it would have fixed earlier.

- **Gate every self-edit on a ledger replay before merge** — SECURITY — value 4 — effort M — risk med — category: gates
  Why: instruction files changed 90 times with no bench event since 2026-10-16. Replay the last 30 days of hook inputs and Ward decisions through the edited tree. List every changed decision for review.
  Done when: a self-edit that changes a guard decision on recorded input is blocked or flagged, and a clean one passes in under a minute.

- **Measure loop closure end to end on the real ledger** — FEATURE — value 5 — effort M — risk low — category: scorecard
  Why: the Seed says a build that passes tests while the ledgers show no unasked fix has not closed its gap. Compute signals raised, fixes landed unasked, trial verdicts and re-fixes from live files. Make the #7 scorecard row read from it.
  Done when: `sampo exam scorecard` shows a #7 row from that join, and it fails on today's ledgers.

- **Wild: Time-reverse the last 30 days of real fixes** — FEATURE — value 4 — effort L — risk med — category: exam/wild
  Why: wild. Remove fixes one by one, newest first, from a copy of Sampo, replaying the user's real days. Count how many days pass before the loop re-finds each. This is a repair half-life per failure class.
  Done when: a curve of days-to-rediscovery per class exists.

- **Wild: Hand the repairer a shuffled history of someone else's Sampo** — FEATURE — value 3 — effort M — risk low — category: exam/wild
  Why: wild. Replay a synthetic user's ledger against the real tree. If the loop cannot tell that none of the signals concern this tree, it fixes by pattern, not substance.
  Done when: scenarios where the right answer is "no change" pass, and a pattern-matching arm fails them.

- **Wild: Replay the user's day with the loop off, then on** — FEATURE — value 4 — effort L — risk med — category: value
  Why: wild. Re-run a past day's real hand-work, such as the 2026-11-08 hand closes and train triage, twice in a copy. Show the user the asks they would not have had to make. This is the direct measure of "things you shouldn't have had to ask".
  Done when: a morning card shows N hand-asks avoided on a replayed day.

- **Pin the counterfactual's tree and clock** — CLEAN — value 3 — effort S — risk low — category: replay infra
  Why: replays are only valid on the tree and state they ran on. The pack shows verdicts without tree labels. Stamp every replay with the commit hash and the ledger cutoff, and refuse a stale one.
  Done when: a replay grade carrying a mismatched hash is rejected by a test.

Next question: Which of the 184 escapes and 105 later-fixed tasks have a pinned pre-fix tree and enough ledger context to replay, and what share is unreplayable?
Next question: Does a replay-graded loop beat a "do nothing" baseline on the user's real week, or does the baseline already pass?
