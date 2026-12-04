# Brainstorm — lens: foreseeing breakage

- **Score anticipation by lead time** — FEATURE — value 4 — effort M — risk low — category: exam
  Why: a prediction filed after the incident is a post-mortem. 2026-11-07 shipped nothing to GitHub for about 10 hours, and a warning at hour 9 would not have helped. Assumption: incident and prediction timestamps are both in the ledger.
  Done when: `sampo exam anticipate` prints hit rate and median hours-early per scenario, and a prediction dated after its incident scores 0 in a test.

- **Run a leave-one-incident-out recall exam** — FEATURE — value 5 — effort M — risk low — category: exam
  Why: the incident pack lists stale-holder bugs (running session, live server, renamed skill) that were each found by hand. Remove one from Sampo's incident memory and see whether the siblings predict it.
  Done when: for each of the 5+ named incidents, the exam reports whether a cold predictor with the other incidents (minus that one) names that failure class before it. The aggregate recall is on the scorecard.

- **Model-check the lane/cap/ship pipeline for liveness** — RELIABILITY (FIX) — value 5 — effort M — risk med — category: reliability
  Why: 22 merged-but-open lanes refused every builder (UNMERGED_MAX), and merges sat unshipped because priority trains never ship. These are all "work exists, capacity exists, no action is enabled" states.
  Done when: a small state-machine model built from the real constants (`BUILDER_CAP`, `UNMERGED_MAX`, train and ship rules) proves "open work and idle capacity implies an enabled action". It fails on a fixture reproducing 2026-11-07.

- **Embargo predictions of unfixed exploitable flaws** — SECURITY — value 4 — effort S — risk low — category: security
  Why: every tower change publishes `site/genesis` data to main. An anticipation record such as "Ward bypass via X" would sit in a public repo before anyone fixes it. Assumption: predictions are stored under `research/` or `genesis/`.
  Done when: a prediction tagged `exploitable` is written to a git-ignored path, never to `site/genesis`, and is published only after its fix task closes. A test pushes a fixture and greps the output.

- **Withhold and watch to price prevention** — FEATURE — value 4 — effort M — risk med — category: measurement
  Why: nothing shows whether a prevented failure would have happened. Randomly leave a small slice of low-risk predictions unacted in shadow and log whether the predicted failure occurs.
  Done when: the scorecard shows a per-detector "would have happened" rate from the withheld slice. A test shows only reversible, low-blast predictions can be withheld.

- **Beat a churn × FIX-history baseline** — FEATURE — value 4 — effort S — risk low — category: exam
  Why: a steer says a free arm that beats a session arm is the top gap. `sampo hotfn` already ranks by churn × size × FIX touches. Use it as the zero-model predictor Anticipation must outscore.
  Done when: the exam prints baseline recall@k next to Sampo's, and a Sampo score at or below the baseline is flagged first.

- **Reject vague predictions by grammar** — CLEAN — value 3 — effort S — risk low — category: exam
  Why: a hedged "may break under load" can never be wrong. Each prediction must be one record: trigger condition, symptom, horizon date, and a command that detects it.
  Done when: a prediction missing any of the four fields is refused at filing with the missing field named.

- **Forecast reference breaks across open lanes on renames** — FEATURE — value 4 — effort M — risk med — category: lanes
  Why: the folder rename (`mods/foreman-ui` to `sampo-ui`, `~/.claude/foreman` to `~/.claude/sampo`) is landing while other lanes are open. Text merges cleanly while a path, env name or verb is dead. Existing conflict forecasts are textual.
  Done when: merging a lane that renames a path or verb lists every other open lane, doc, unit file and hook referencing the old name. A fixture with one stale reference is flagged before merge.

- **Rehearse the merge-train gate under 2× lane load** — PERFORMANCE — value 4 — effort M — risk low — category: reliability
  Why: a dropped task recorded a load-time flake in `test_check_paths`, and a fork-server idea was dropped as only about 4%. Flakes that appear only at lane counts nobody has run yet are still unpredicted.
  Done when: a nightly run of the suite with 2× concurrent CPU load lists tests whose pass/fail differs from idle, filed as tasks with the load level at which each failed.

- **Generate a "known ways this breaks" page from true predictions** — FEATURE — value 3 — effort M — risk low — category: docs
  Why: the answers to 2026-11-07's incidents live in task text and nowhere a new user can read them. Each confirmed prediction yields one entry: symptom, cause, detector command.
  Done when: `MASTER.md` carries a generated section whose every detector command runs and exits as documented in CI.

- **Page only on reversible lead time, with a ready patch lane** — FEATURE — value 3 — effort M — risk med — category: devices
  Why: a phone page saying "something may break" is noise. Notify only when the lead time is over an hour and a pre-built lane exists, and let one tap merge it through the normal gate. Assumption: the phone surface and notification path exist.
  Done when: a fixture prediction with a staged lane sends one notification with an approve action. A prediction without a staged lane sends none.

- **Wild: Bet against the day's fortune line** — FEATURE — value 3 — effort S — risk low — category: delight
  Why: this makes the user a second predictor. Session start shows one predicted breakage with an ETA, and a keypress bets for or against. Sampo then compares the user's calibration with its own, and the bets become labels. Assumption: wild.
  Done when: bets are stored, and the weekly scorecard shows user and Sampo Brier scores side by side.

- **Wild: A doom-clock ring on the astrolabe** — FEATURE — value 2 — effort M — risk low — category: ui
  Why: the Kirjokansi look already has a turning sky. The outer ring's marker shows time to the next predicted break, glows only when lead time is short, and is still while nothing is predicted. Assumption: wild.
  Done when: the Board ring moves from a prediction's ETA, respects reduced-motion, and stays still with an empty ledger. A screenshot test covers both.

- **Wild: An abandonment pre-mortem** — FEATURE — value 3 — effort S — risk low — category: user value
  Why: the worst breakage is the user leaving. A tool-less child is told "six months on, the user stopped using Sampo; why?" using only the user's own complaints, and each answer becomes a scorecard measure.
  Done when: the exam reports each retention risk with a measure that triggers a task, and one risk is wired to a live check.

Next question: Which of the incidents on 2026-11-07 and 2026-11-08 had a signal Sampo already held before it happened, such as a count, a timestamp or a stale mtime, and how many hours earlier?
Next question: Does the user act on a predicted-breakage warning, and how would we tell silence-because-fixed from silence-because-ignored?
