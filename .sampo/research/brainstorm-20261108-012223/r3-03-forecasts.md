# Brainstorm — lens: forecasts

- **Treat capped and timed-out runs as censored, not equal to the cap** — FIX — value 4 — effort S — risk low — category: forecast stats
  Why: the Kalevala commit books "timeouts at the cap". Averaging those understates the true cost and duration of the slowest runs, so every spend or ETA forecast built on the ledger comes out too optimistic.
  Done when: a fixture ledger with 5 capped runs gives a fitted P90 above the naive mean-of-booked-values, and a test asserts it.

- **Replay any new cap against 30 days of ledger before it ships** — FEATURE — value 5 — effort M — risk low — category: guard forecasting
  Why: 22 "unmerged" lanes, most of them already merged, refused every builder on 2026-11-07. The SESSION_K change (2→4) was also found by the user, not by Sampo.
  Done when: `sampo cap replay UNMERGED_MAX=<n>` prints would-have-blocked admissions and the longest idle stretch, and the 2026-11-07 ledger reproduces the refusals.

- **Derive SESSION_K and wave size from the measured limit-pause rate** — PERFORMANCE — value 4 — effort M — risk med — category: throughput
  Why: the user steered that the 5-hour window no longer exists, so K is now a guess with a new rationale. The spend cap only bounds spend between share checks.
  Done when: a fixture with a raised pause rate lowers the recommended K, a clean fixture raises it, and the value is shown with its sample size.

- **Lint tests whose margin to their own timeout is under 2x, then run them under contention** — PERFORMANCE — value 3 — effort M — risk low — category: flake forecast
  Why: a dropped item was a "load-time flake", covered only by a one-off load-robust fix (T-3436). Most suite-wide flakes of this kind come from tight sleeps and timeouts.
  Done when: the lint flags a planted test with a 1.2x margin, and `run.py --contend 4` fails it while the unplanted tests stay green.

- **Alarm on regime change in headline ledger series and file a "which premise changed?" task** — FEATURE — value 4 — effort M — risk med — category: premise drift
  Why: Claude Code dropping its usage window was noticed by the user, though tokens per task, pauses and close rate would all have stepped.
  Done when: a synthetic step in a fixture series files exactly one task within two hourly ticks, and the same series with noise only files none.

- **Spend cold-review budget by predicted hazard of the diff** — FEATURE — value 4 — effort M — risk low — category: review allocation
  Why: reviews of the same depth go to every task, while FIX history and churn show some diffs are far likelier to come back (T-1101, T-3841 and T-3842 re-fixes).
  Done when: two fixture diffs with different hazard scores get different review tiers, and the receipt names the score's inputs.

- **Score items in the deferred pile by rot probability and re-verify the likely-dead ones** — FEATURE — value 3 — effort S — risk low — category: backlog forecast
  Why: about 30 "Later from T-xxxx" items sit deferred. Several earlier drops were "premise refuted" or "task closed", which shows items going stale unnoticed.
  Done when: each deferred item gets a rot score from the churn of the files it names, and items above threshold are re-verified or dropped with a reason.

- **Verify an update against a manifest hash published on a second channel** — SECURITY — value 4 — effort M — risk low — category: update trust
  Why: auto-update is being built on by default (T-3874) and trusts one origin. Compromising the repo alone should not install anywhere.
  Done when: `sampo update` refuses when the site-published hash for the release tip differs from the fetched tip, and the refusal names which channel disagreed.

- **Count refusal-then-rephrase pairs as a Ward drift indicator** — SECURITY — value 3 — effort S — risk low — category: guard telemetry
  Why: the Ward is the product's main guard in bypass mode. A rising rate of an agent trying a refused intent again in new words warns of drift well before an escape.
  Done when: a fixture transcript with 3 rephrased retries after a refusal adds 3 to a counter that appears in `sampo scorecard`, and unrelated refusals add 0.

- **Wild: write the post-incident review of the anticipation exam failing silently, a year from now** — FEATURE — value 3 — effort S — risk low — category: meta-exam
  Why: assumption: a tool-less child writing the future postmortem of the exam finds causes (a judge going stale, a key leaking, scenarios saturating) that inspection of the exam does not.
  Done when: each cause in a generated postmortem becomes a runnable check or a recorded n/a with a reason.

- **Wild: add a "failure runway" gauge that names the next resource to bind and when** — FEATURE — value 3 — effort M — risk low — category: forecast UI
  Why: caps, disk, lanes and share each bind separately, so a single line naming the first one to hit its limit saves users from reading five ledgers.
  Done when: the Board and statusline show the resource with the shortest projected runway and the date, and a fixture with one resource near its limit makes that resource lead.

- **Wild: have a forecaster commit to a predicted FIX title before a feature merges, then match it against the real one** — FEATURE — value 3 — effort M — risk med — category: forecast scoring
  Why: assumption: FIX titles are specific enough ("a merged lane waiting only on its close counts against the builder cap") for a child to guess their shape from the diff, which scores anticipation against real corrections instead of invented scenarios.
  Done when: a feature commit gets a sealed one-line guess, and the next FIX within 14 days is scored match or miss.

- **Wild: make a planted "slow burn" scenario that only fails after N simulated days** — FEATURE — value 3 — effort L — risk med — category: long-horizon exam
  Why: the anticipation exam otherwise tests failures that show up within one run, but the live-page server and the stale sessions only hurt after hours.
  Done when: a fixture with a counter that overflows on virtual day 9 is caught by one forecast before day 9 and by none of the same-day checks.

Next question: Which failure classes in the last month first showed up as a slow drift in a metric rather than a single event, and does any current detector watch for drift in them?
Next question: What would the user need to see in a forecast, such as a date, a probability or a one-line cause, before they would act on it instead of dismissing it?
