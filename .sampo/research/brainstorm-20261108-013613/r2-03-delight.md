# Brainstorm — lens: delight

- **Show a "stopped / guessed / wrong" scoreboard line on every final report** — FEATURE — value 5 — effort S — risk low — category: report
  Why: the user reads the final report; 979 idle_stops carry no cause, and no stop has an error rate. One line, "stopped N (K needed), guessed M (W wrong)", turns the abstract false-stop/false-go rates into something felt each session.
  Done when: a session with one stop and two recorded guesses ends with a report line whose counts match the ledger rows by `why` and outcome.

- **Hand out a "sure-door receipt" when Sampo acts without asking** — FEATURE — value 4 — effort S — risk low — category: trust
  Why: Mission 5 makes one-way steps two-way via snapshots, so Sampo will act silently more often. A one-line receipt ("deleted data/cache.bin; snapshot kept 7 days; `sampo restore`") is the small touch that makes autonomy feel safe rather than spooky.
  Done when: acting on a snapshotted one-way step prints a receipt naming the snapshot, its expiry and the restore command, and `sampo restore` returns the file byte for byte.

- **Add a "looked, not worth it" card for good abstentions** — FEATURE — value 4 — effort S — risk low — category: restraint
  Why: Mission 7 lists leads under the abstention threshold with their chance. Presenting it as a celebrated outcome ("3 leads checked, none above 12%, left alone") makes restraint visible rather than reading as idleness.
  Done when: a clean-repo run ends with a card listing each dropped lead and its booked chance, and the entries match leads.jsonl.

- **Show the prior and the delta side by side in every plan** — FEATURE — value 5 — effort S — risk low — category: confidence
  Why: 72% of choice confidences sit in 80-89. Rendering "computed 64%, I say +10 because X → 74%" makes the session's own optimism visible and discourages reflexive 85s. Assumption: Mission 3's prior exists.
  Done when: an M plan displays computed prior, signed delta, reason and the final number, and the ledger books both.

- **Settle bets with a visible "landed" tick** — FEATURE — value 4 — effort M — risk low — category: feedback
  Why: bets settle a month late and nobody sees it. Once CI or the first postmerge run grades a bet, the statusline or next session start shows "✓ held (you said 80)" or "✗ missed (said 85)". Closing the loop quickly is what makes calibration feel alive.
  Done when: a ship bet graded by CI produces a one-line tick at the next session start within an hour of the CI result.

- **Name the one question when Sampo must ask** — FEATURE — value 4 — effort S — risk low — category: stops
  Why: the user's goal is to be asked rarely; when asked, the stop should be a single yes/no with the default stated and what Sampo already did safely. No stop currently records why it happened, so the ask has no shape.
  Done when: every `sampo ask` stop for a door renders as "I'll do X unless you say no; Y is done; the file at Z is untouched", and the record carries `why`.

- **Print a "what I almost asked you" line in the morning card** — FEATURE — value 3 — effort S — risk low — category: report
  Why: removed stops are still written as decisions (Boundaries). Surfacing the top two as "I decided X instead of asking, because Y; undo with…" lets the user audit the twin or rule cheaply and lets corrections become labels.
  Done when: the morning card lists removed stops from the last 24 h with an undo command, and a user correction is stored as a label.

- **Show a calibration reliability strip in the statusline** — FEATURE — value 3 — effort M — risk low — category: statusline
  Why: the stated bucket is 72% in one place; a tiny strip (stated vs held per bucket, ▁▃▇) beside the bars would make the collapse visible at a glance and show when it widens. Assumption: the statusline can render a short spark string.
  Done when: the statusline shows one spark per bucket sourced from `outcomes --judgment`, matching its numbers.

- **Give each model a calibration "personality card"** — FEATURE — value 3 — effort M — risk low — category: models
  Why: Mission 3 computes a per-model record. A plain-words card ("Sonnet runs 12 points over on ts refactors; I shrink its numbers") is shareable and explains why gates behave differently per model.
  Done when: `sampo outcomes --judgment --model X` prints a card with direction, size, kind of work, and the shrink applied, derived from the ledger.

- **Wild: let the user bet against Sampo** — FEATURE — value 3 — effort M — risk low — category: playful
  Why: wild. The user's own labels train nothing today. A one-key "I'd bet 40" on a plan's stated chance books a user bet, scored alongside Sampo's, and doubles as twin training data. Assumption: the user would enjoy it.
  Done when: a user bet is stored with the same schema as Sampo's, and the scoreboard shows who was better calibrated over the last 30 days.

- **Wild: replay a day of stops as a "what I'd have done" reel** — FEATURE — value 3 — effort L — risk low — category: replay
  Why: wild. The user's wave-through versus want-to-know labels live in asks.json and decide --answer rows. A reel replays yesterday's stops with the twin's prediction and the user's actual answer, a fun and fast way to see agreement and train trust.
  Done when: `sampo reel` lists yesterday's stops with twin guess, actual answer and a match mark, and its agreement figure equals the twin's logged rate.

- **Wild: play a weekly "Sampo vs the base rate" duel** — FEATURE — value 3 — effort S — risk low — category: scoreboard
  Why: wild. The gamer lens: a plain model that always states the base rate has perfect reliability and zero resolution. A weekly head-to-head showing Sampo's resolution lead over that dummy turns the abstract Brier decomposition into a scoreboard the user can show others.
  Done when: the weekly note prints Brier, resolution and skill score for Sampo and the base-rate dummy over the same bets, and the dummy's resolution is zero.

- **Wild: stage a "regret court" that replays hand-fixes against the stop rule** — FEATURE — value 3 — effort L — risk low — category: audit
  Why: wild. The pack lists asks the user had to make by hand (T-3859 to T-3897). A monthly court asks of each: would the stop rule have asked, guessed right, or missed? The verdicts yield the exam's next scenarios.
  Done when: a court run produces a table of the last 30 hand asks with verdict and a generated scenario stub for each "missed".

- **Celebrate resolution milestones, not accuracy** — FEATURE — value 2 — effort S — risk low — category: motivation
  Why: accuracy rewards hedging; resolution is the hard part. A small badge when resolution first crosses a stated bar nudges toward informative numbers without gaming.
  Done when: crossing the pre-stated resolution bar emits a single recorded milestone event and one line in the next report, never before.

Next question: Which of these surfaces (final report, statusline, morning card, plan text) does the user actually read each day, so the judgment signals appear only where they already look?
Next question: Does the user act on a displayed confidence (cut scope, ask for research, veto) or ignore it, and is that action recorded as a label?
