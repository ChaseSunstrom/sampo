# Brainstorm — lens: counterfactual replay

- **Replay the 184 escapes against a changed self** — FEATURE — value 5 — effort M — risk low — category: replay
  Why: 184 `escape` events name the task, the defect and the lenses that passed it; only friction.py and moonscale.py read them. The question "would the loop have caught this?" is unasked.
  Done when: `sampo exam replay --escapes` re-runs each escape's recorded pre-close state through the current lens set and prints caught/missed counts, with one named missed-lens per miss.

- **Backfill trial verdicts for the 29 ungraded trials by replay** — FEATURE — value 5 — effort M — risk med — category: trials
  Why: 29 self-fix trials, all registered 2026-10-31 to 11-07, none graded; the first falls due 2026-11-14 (14-day window). Replaying the ledger from before each fix against its tree shows whether the failure would have recurred.
  Done when: each trial row gets a replay verdict ("would recur / would not / no data") and a test compares the replay verdicts with the real verdicts on any trial that matures.

- **Run the loop twice over the same history, with and without the signal** — FEATURE — value 4 — effort M — risk low — category: exam validity
  Why: the exam currently cannot tell a repair driven by the ledger from a repair that happens by luck. A placebo ledger (events shuffled across days) is the control. assumption: replays are deterministic enough to compare.
  Done when: for a self-recur scenario, the real-ledger arm fixes the planted failure and the shuffled-ledger arm does not, in at least 8 of 9 scenarios.

- **Score the recurring-failure grouping on the user's real history** — FIX — value 4 — effort M — risk low — category: triggers
  Why: recurring-failure fired 4, dropped 4 (precision 0.00); the gen-1 critique asked for a rework after 3 of 3 drops and it dropped again. No replay says whether a rewrite groups better.
  Done when: replaying the full ledger through old and new grouping prints precision and recall against hand-labelled groups, and the new one beats the old.

- **Gate every instruction-file self-edit on a ledger replay** — SECURITY — value 4 — effort L — risk med — category: gates
  Why: 90 commits touched plugin/rules, skills, agents and commands since 2026-10-29, with no bench event since 10-16. A cheap replay of the last month's real prompts and tool calls through the changed hooks and rules would show behaviour change before merge.
  Done when: a commit touching plugin/rules/* reports "N of M replayed events changed outcome" and blocks past a threshold unless waived with a reason.

- **Date each hand-fix against its earliest catchable signal** — FEATURE — value 4 — effort M — risk low — category: measurement
  Why: the user's asks (T-3859, T-3867 and others, the pack's "missed" list) are hand-made repairs; the open question "which self-edits were hand-fixed or reverted, and what first signal would have caught each" has no answer. This gives a latency figure for the loop.
  Done when: `sampo misses --latency` lists each hand-fix with its first-signal date, the gap in days, and the signal kind, or "no signal existed".

- **Replay the user's corrections as a leave-one-steer-out exam** — FEATURE — value 4 — effort M — risk low — category: exam
  Why: steer fired 88 with 0.42 precision; the user's corrections are the best answer key. Remove one steer from the rules, replay the session state before it, and check whether the loop re-derives it.
  Done when: for 10 past steers, the exam reports re-derived / not, and the not-derived set is filed as gaps.

- **Pin the counterfactual's tree and clock** — CLEAN — value 3 — effort S — risk low — category: reproducibility
  Why: replay is only meaningful if the same commit, state folder and fake clock are used. assumption: the sandbox pin is a git bundle, not a moving ref.
  Done when: running the same replay twice gives byte-identical verdicts, and a changed pin changes the verdict hash.

- **Wild: Run the user's day with the loop off, then on** — FEATURE — value 5 — effort L — risk med — category: replay
  Why: wild. A whole-day replay shows the difference between "the loop exists" and "the loop saved the user an ask". Unattended-asks count is the metric.
  Done when: a report lists asks the user made on a past day and, per ask, whether the loop-on arm would have acted first.

- **Wild: Hand the repairer a shuffled history from a different Sampo** — FEATURE — value 3 — effort M — risk low — category: exam validity
  Why: wild. If the loop "repairs" an alien ledger with equal confidence, it is matching format, not substance — an inversion check on the replay exam itself.
  Done when: the alien-ledger arm yields zero fixes that touch files the alien ledger does not name.

- **Wild: Revert a past real fix and time the loop's noticing** — FEATURE — value 4 — effort M — risk med — category: replay
  Why: wild. Reverse-applying a landed fix in the sandbox is a free planted failure with a known right answer.
  Done when: for 5 historical fixes, time-to-refix in the sandbox is reported, with "never" counted as a failure.

- **Wild: Back-date a changed rule over a month of tool calls and print the diff** — FEATURE — value 3 — effort M — risk low — category: rules
  Why: wild. A "what this rule would have blocked or changed" view makes hidden rule cost visible, so rule edits are judged on evidence.
  Done when: `sampo rule add --preview` lists the past calls it would have affected, with counts.

- **Compress the trial clock in the sandbox** — PERFORMANCE — value 3 — effort S — risk low — category: trials
  Why: a 14-day window makes trial verdicts untestable in the exam; a fake clock matures them in seconds.
  Done when: a sandbox scenario reaches a trial verdict in under a minute of wall time.

Next question: Which of the 184 escapes keep enough pre-close state (diff, lens verdicts) in the ledger to replay at all, and what must the ledger start recording for the rest?
Next question: When a replay and the real outcome disagree, which one does the exam trust, and who records the call?
