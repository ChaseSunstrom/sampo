# Brainstorm — lens: trigger reliability

Lens: trigger reliability. Many earlier ideas covered storms, dead-man switches, fake clocks, shadow mode, and canaries. These go past them: failure classes at the seams between triggers, the host, and the user's own machine.

- **Fingerprint every trigger's environment at fire time** — FEATURE — value 4 — effort M — risk low — category: reliability
  Why: assumption: timers and units run with a bare environment (PATH, HOME, git identity, GPU or endpoint visibility), so a trigger can pass in a session and fail silently under systemd. `fm night` is the only unattended driver shown.
  Done when: each fire writes an env digest next to its receipt, and a planted scenario that strips PATH makes the run report "env drift: <var>" instead of exiting 0.

- **Detect a double-installed trigger path** — FIX — value 4 — effort S — risk low — category: duplicates
  Why: the pack shows several overlapping starters (`fm night`, `orders --every`, `ci-watch`, `serve`), and the user has already hit 22 phantom "unmerged" lanes from overlapping state. Two paths can start the same work without either being wrong.
  Done when: a scenario installing an order and a night pass that both target one task yields exactly one run and one "suppressed duplicate: <path>" line.

- **Record a trigger's input-freshness bound** — FEATURE — value 4 — effort M — risk med — category: staleness
  Why: the user's complaints (live server serving old code, sessions not learning renamed skills) are all "ran on stale state." A trigger deciding from a stale issue list or old checkout is the same class.
  Done when: each trigger declares a max input age; a scenario with a 3-hour-old cache makes the fire refresh first or refuse with "stale input", and the exam scores both.

- **Run a post-fire liveness probe on the work itself** — FEATURE — value 5 — effort M — risk low — category: proof
  Why: "fired" is not "worked." The spec's rule is that unproven things get labelled. Today fire receipts prove start, not progress. assumption: a triggered task can hang after launch.
  Done when: a scenario whose launched task blocks on a prompt is flagged "started, no progress after N min" in the morning card.

- **Give every trigger a per-kind reliability SLO in the scorecard** — FEATURE — value 4 — effort M — risk low — category: measurement
  Why: the user asked for `sampo scorecard` with model-free measures and a tick that turns a measure past its bar into a task. Triggers have no measure yet.
  Done when: scorecard lists fire-on-time rate, lost-fire rate, and false-fire rate per trigger kind, and a breach over two ticks files a task.

- **Classify skipped fires by cause and make unknown an alert** — FEATURE — value 3 — effort S — risk low — category: observability
  Why: assumption: skips for lock held, budget, quiet hours, and dirty tree all look alike (silence). Only "orders first" and flock appear in the pack.
  Done when: every skip emits one of a closed set of reasons, and a skip with no reason fails a unit test.

- **Verify upgrade-safety of triggers across `sampo update`** — FIX — value 4 — effort M — risk med — category: lifecycle
  Why: T-3874 adds automatic self-update, and the rename from foreman to sampo already broke a live session. Installed units can point at moved paths.
  Done when: a scenario that runs the update migration on a repo with an installed timer leaves the unit's ExecStart resolvable, or queues a one-yes repair.

- **wild — Fire a rehearsal of tomorrow's triggers tonight** — FEATURE — value 4 — effort M — risk low — category: rehearsal
  Why: the machine knows its next five fires. Running each in dry-run mode ahead of time catches missing env, locked files, and dead endpoints before the real moment. wild.
  Done when: each night a dry-run of the next day's schedule prints "will work / will fail: reason", and a planted breakage appears there.

- **wild — Hold a "locked-out day" where only triggers are allowed to start work** — FEATURE — value 4 — effort M — risk med — category: proof
  Why: nothing proves that Sampo can run without the user nudging it. A day with no interactive starts, and a ledger of everything the user would have had to do by hand, measures it directly. wild.
  Done when: a sandboxed repo runs 24 simulated hours with no user input and the report lists tasks started, tasks the user would have needed to start, and the gap.

- **wild — Let the trigger layer file its own reliability regressions as exam scenarios** — FEATURE — value 5 — effort L — risk med — category: self-improvement
  Why: the exam is meant to be permanent and the user wants the engine to improve itself. Each real misfire becoming a held-out scenario closes the loop. wild.
  Done when: a recorded real lost fire turns into a generated scenario that fails on the old code and passes on the fix, with a third of such scenarios withheld.

- **Prove ordering between two triggers that touch one lane** — FEATURE — value 3 — effort M — risk med — category: concurrency
  Why: a merged lane waiting on its close blocked builders for a day, so lane-state interactions are a known pain. Two triggers racing on a lane is the next case.
  Done when: a scenario firing a file trigger and a CI trigger on the same lane completes in a defined order with no lost update.

- **Count how often the user overrides or reverses a triggered action** — FEATURE — value 5 — effort S — risk low — category: user value
  Why: the open question from earlier brainstorms is the cost of a false alarm. Reversal rate is the cheapest honest signal and needs no model.
  Done when: scorecard shows a per-trigger reversal rate, and a trigger above its bar for two ticks drops to shadow mode pending a yes.

Next question: What does a trigger do when the machine was asleep or off across its slot, and has anyone checked that it neither skips the work nor fires a backlog of every missed run at once?
Next question: Which trigger failures would the user only notice days later, and what is the smallest signal that would show them sooner?
