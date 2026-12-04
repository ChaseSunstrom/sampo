# Brainstorm — lens: signal-vs-noise ranking

- **Rank by the lower confidence bound of detector precision** — FEATURE — value 4 — effort S — risk low — category: ranking
  Why: assumption: the pack lists per-detector precision ledgers and Brier scores but not how thin samples are handled. A new detector with 2 hits at 100% would outrank a proven one with 90/100.
  Done when: a fixture with detector A at 2/2 and detector B at 90/100 ranks B's finding first, and the order flips once A reaches 40/40.

- **Hold one surfacing slot for exploration** — FEATURE — value 4 — effort M — risk low — category: ranking
  Why: assumption: auto-mute and precision floors only ever shrink the set of detectors shown. A muted detector can never recover, so its label stream dries up.
  Done when: in a simulated 50-run repo, 1 of every 5 surfaced slots is labelled "trial" and is drawn from detectors below the floor, and a muted detector that starts hitting is re-admitted within N runs.

- **Diversify the top-5 so it spans areas** — FEATURE — value 3 — effort S — risk low — category: ranking
  Why: assumption: ranking by value alone fills the top with 5 findings from one hot module, which count as one decision for the user. Root-cause collapse merges duplicates but does not spread across areas.
  Done when: a planted repo with 8 high-score findings in one directory and 3 lower-score ones elsewhere surfaces at least 3 distinct directories in its top 5.

- **Make dismissals typed with one-tap reasons** — FEATURE — value 4 — effort M — risk low — category: labels
  Why: the pack stores dismissal fingerprints but not why. "Wrong", "true but not worth it", "already known" and "later" call for different demotions: the detector, the repo, a delay, or nothing.
  Done when: each reason code changes a different ledger field, and a test shows "later" never lowers the detector's precision.

- **Run metamorphic tests on the ranker itself** — CLEAN — value 3 — effort S — risk low — category: ranking quality
  Why: the pack covers backtesting and planted repos but not ranker invariants. Renaming a file, reordering detector output, or adding a duplicate finding should not raise a rank.
  Done when: three invariant tests fail on a deliberately broken ranker and pass on the real one.

- **Score order quality with severity-weighted NDCG on planted repos** — FEATURE — value 3 — effort M — risk low — category: exam
  Why: the planted-defect exam scores recall and false alarms. A real bug placed 14th is still a miss for the user, and the pack has no order metric.
  Done when: `sampo exam` prints NDCG@5 per language, and a ranker change that lowers it below a stored bar fails the gate.

- **Batch non-critical findings into a session-boundary digest** — FEATURE — value 4 — effort M — risk low — category: interruption policy
  Why: assumption: one mid-task interruption costs more trust than ten items shown at SessionStart. The pack asks what a false alarm costs this user but gives no delivery rule.
  Done when: findings below a critical tier never appear mid-session, they appear once in the SessionStart digest, and a test confirms an in-flight task is not interrupted.

- **Anchor severity to a frozen exemplar scale** — FEATURE — value 3 — effort S — risk low — category: calibration
  Why: assumption: self-scored value drifts upward as detectors multiply. A fixed set of about 20 exemplar findings, one per class and level, keeps scores comparable across generations.
  Done when: a rescoring run over the exemplars moves no item by more than one level, and a detector whose scores exceed the anchors is flagged.

- **Make acknowledgement global across surfaces** — FEATURE — value 3 — effort M — risk low — category: devices
  Why: thin area "devices". Findings reach the task inbox, the Board, the digest and a phone. Dismissing one in one place should clear it everywhere, keyed by the existing fingerprint.
  Done when: dismissing a finding in the CLI removes it from the Board payload within one tick.

- **wild — Triage by swiping cards on the phone** — FEATURE — value 4 — effort L — risk med — category: devices
  Why: wild. Each finding becomes a card showing its proof, with swipe for yes, no or later. At about 2 seconds a card it is the cheapest label source, which feeds the typed-dismissal ledger.
  Done when: 10 swipes on a phone page write 10 labelled rows that the precision ledger reads.

- **wild — Have a cold stranger pick the top 3 from the ranked list** — FEATURE — value 3 — effort M — risk low — category: ranking quality
  Why: wild. A tool-less child sees only the README and the list, then names the 3 findings it would fix first. Where it disagrees with the ranker, the ranker is probably mis-weighted or the "why" text is unclear.
  Done when: a nightly job reports the overlap of the child's picks with the ranker's top 3, and an overlap below 1 files a gap task.

- **wild — Draw the findings as a seismograph on the Board** — FEATURE — value 3 — effort M — risk low — category: ui
  Why: wild; thin area "ui". Rank sets a dot's height and each ignore fades its opacity, so ignored findings visibly sink. A flat strip means a quiet repo.
  Done when: a screenshot test shows a dismissed finding's dot fading over 3 runs and a new proven finding appearing at the top.

- **wild — Pay the scout's own budget only from findings that survive 7 days** — FEATURE — value 4 — effort M — risk med — category: runaway control
  Why: wild. Tying next week's unprompted spend to the share of earlier findings the user acted on, unreverted, makes noise cost the scout directly. This is a self-limiting counterpart to the circuit breaker.
  Done when: a simulated week with 0% acted-on findings halves the next week's scan allowance, and a week at 60% restores it.

Next question: What does the user actually do with a finding the first time they see it (fix, snooze, ignore, forward), and is that distribution recorded anywhere to calibrate these ideas?
Next question: When two detectors disagree about the same location, which one wins, and has anyone replayed the repo's past fixed bugs to check the winner?
