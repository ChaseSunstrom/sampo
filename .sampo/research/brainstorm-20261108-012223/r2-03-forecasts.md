# Brainstorm — lens: forecasts

- **Require a resolver on every forecast** — FEATURE — value 5 — effort M — risk low — category: anticipation
  Why: the pack proposes hundreds of forecasts (almanac, headroom, lead-time) but nothing says how one gets scored. assumption: forecasts today are free prose.
  Done when: `sampo forecast add` rejects any entry lacking a claim, a probe command and a due date. `sampo forecast due` runs the probes and prints a resolved/unresolved ratio.

- **Scan every push for private user words** — SECURITY — value 5 — effort M — risk low — category: privacy
  Why: `fm ship` pushes to public GitHub, and the map shows `.sampo/research` (2836 files), `.sampo/tasks` (2418) and the steers all in the tree. assumption: some are tracked; the user's email and verbatim steers could ship.
  Done when: a planted canary (the user's email, a steer line) in any tracked `.sampo` file makes the ship gate fail before the push, naming the file.

- **Compute the worst-case envelope of a capped session** — SECURITY — value 4 — effort M — risk low — category: blast radius
  Why: Kalevala sessions run with "no file-editing tools and a spend cap", but the tool allowlist, paths and cap are never combined into one stated maximum. assumption: the envelope can be derived statically.
  Done when: `sampo envelope <step>` prints the maximum paths writable, dollars spent and network reachable. An exam fails if a session's actual footprint exceeds it.

- **Render the Board at three years of data** — PERFORMANCE — value 4 — effort M — risk low — category: ui scale
  Why: the inbox is already 325 items and `.sampo` holds about 9000 files, while the UI is a docked pane plus a live page. assumption: the layout was only checked at today's sizes.
  Done when: a headless render with a synthetic 10x state, with 2k-character titles and 500 lanes, reports overflow and frame time, and each budget breach is a task.

- **Draw a queue-drain ETA band on the Board** — FEATURE — value 4 — effort S — risk low — category: ui forecast
  Why: the user lives in the queue (many asks, Kalevala towers) and has no "when will this be empty" view. assumption: history gives per-tier close times.
  Done when: the Board shows a drain date with a 50% and 90% band. Re-fitting on the last 60 closes keeps the band covering at least 80% of past drains.

- **Forecast the merge-train cost of an edit before the lane starts** — PERFORMANCE — value 4 — effort M — risk low — category: gate timing
  Why: 22 phantom unmerged lanes refused builders, and pushes were silent for about 10 hours on 2026-11-07. assumption: touched modules predict the gate's duration and failure classes.
  Done when: `sampo lane new` prints predicted gate minutes and the red classes seen on past lanes touching the same modules. Over 20 lanes the median error stays under 30%.

- **Score forecasts against a persistence baseline** — FIX — value 4 — effort S — risk low — category: calibration
  Why: the exam asks whether Sampo can predict failures, but a forecaster is only worth its lead over "the last incident repeats".
  Done when: the anticipation exam prints the model's hit rate and lead time beside a rule that repeats the last 30 days of incident classes. The scorecard shows the gap.

- **Hash-pin each forecast to the tree it was made on** — CLEAN — value 3 — effort S — risk low — category: staleness
  Why: the `T-3843` commits show sessions and towers that run for hours while main moves under them. assumption: forecasts today go stale silently.
  Done when: a forecast whose touched-file hashes changed is shown as "stale" and excluded from the scorecard until re-run.

- **Add a privacy sink map with a canary run** — SECURITY — value 4 — effort M — risk med — category: privacy
  Why: user text reaches the ledger, memory, research notes, brainstorm packs given to child sessions, and GitHub. Nothing lists all the sinks. assumption: no complete list exists.
  Done when: one planted canary in a user message appears in the sink report for every artifact writer, and each sink is marked local-only or leaves-the-box. New writers fail doctor until listed.

- **Wild: replay the system on a host from next year** — FEATURE — value 4 — effort L — risk med — category: premise drift
  Why: the user's own correction was that the 5-hour window disappeared, which changed `SESSION_K`. A stub host that renames hooks, drops a flag or changes the usage window turns the next surprise into a test.
  Done when: a fake-host shim with three mutations (removed hook event, changed limit shape, renamed model id) runs `sampo doctor` and the drive. Each mutation yields a named failure rather than a silent no-op.

- **Wild: settle a Cassandra bounty by lead time** — FEATURE — value 3 — effort M — risk med — category: anticipation
  Why: idle lanes could each predict the next failure, scored only when it comes true and charged for false alarms. assumption: incident volume is enough to rank them.
  Done when: a weekly table ranks the predictors by (true lead hours minus false-alarm cost), and the top one's forecasts show first in the digest.

- **Wild: hold a sealed forecast of the user's next correction** — FEATURE — value 4 — effort M — risk med — category: unspoken needs
  Why: the user's recurring steers (lean, never block, wait for the queue) are predictable. assumption: past corrections let a cheap local model guess the next one.
  Done when: before a big close, a one-line guess "you will say X" is written and sealed. Over 30 closes, the share where the user's next message matches it is printed.

- **Wild: print a failure weather line at session start** — FEATURE — value 3 — effort S — risk low — category: ui delight
  Why: today's risks (cap near, train backlog, stale session) are scattered across verbs.
  Done when: session start shows one line of at most 80 characters with the top two risks and a date each, and each links to its probe.

- **Chart the forecast hit rate on the scorecard** — FEATURE — value 3 — effort S — risk low — category: scorecard
  Why: the scorecard already turns a measure past its bar for two ticks into a task, but no forecasting measure exists yet.
  Done when: `sampo scorecard` lists resolved share, hit rate and false-alarm cost per week, and a drop for two ticks files a task.

Next question: Which past incidents (2026-11-07 push gap, phantom unmerged lanes, the stale live server) had a precursor visible at least an hour earlier in a log Sampo already keeps?
Next question: Do forecasts the user never acts on still earn their interruption cost, and where is that recorded?
