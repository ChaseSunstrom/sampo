# Brainstorm — lens: unspoken needs

- **Forecast the finish line for every tower** — FEATURE — value 5 — effort M — risk low — category: goal-to-finish
  Why: gen-0 promises "knows when it's actually done", and Kalevala now climbs unattended. Nothing says how far a tower is from DONE-WHEN, what that costs, or when it lands. The user has already hit the cap-semantics change (SESSION_K 2→4), so they will ask "how long and how much?" next.
  Done when: `sampo kalevala eta` prints, per tower, remaining gaps, a spend-and-days band from its last 10 steps, and the gap count that bounds it. A test with a fake ledger checks the band.

- **Retire a finished tower into a dossier and a watch mode** — FEATURE — value 4 — effort M — risk low — category: goal-to-finish
  Why: assumption: DONE has no defined aftermath, and a tower that keeps spending or silently idles are both bad. Gen-0 says to stop when done, but not what the user is left holding.
  Done when: a tower meeting DONE-WHEN writes `done.md` (what was built, what was deliberately left out, the one command to re-open it), drops to a zero-model weekly check, and a fixture tower shows zero session spend afterward.

- **Make "done" a lease that expires** — FEATURE — value 3 — effort S — risk low — category: reliability
  Why: assumption: a best-in-class plan goes stale as rivals and models change. The user's 2026-11-08 steer shows an external fact (the 5-hour window) invalidating a stored constant.
  Done when: each done tower carries a re-check date and a short list of external facts it assumed, and the hourly tick files one re-open task when a listed fact's probe changes.

- **Reap merged lanes on their own** — FIX — value 4 — effort S — risk med — category: reliability
  Why: 22 lanes counted as unmerged after hand closes refused every builder on 2026-11-07, and a dropped item shows lanes left behind after their task closed. The cap fix helps, but the pile still grows.
  Done when: a lane whose branch is an ancestor of main and whose task is closed gets removed after a grace period, with a tombstone that `sampo lane restore` can undo. A test makes 5 merged lanes and checks 0 remain and that the restore works.

- **Regenerate README visuals when the surfaces change** — FEATURE — value 4 — effort M — risk low — category: docs
  Why: the user asked for real screenshots of the Board, Sampo Code and the Claude Code mod, plus diagrams. Those go stale the next time the UI moves, and the demo SVG already pins "Claude Code 2.1.301".
  Done when: `sampo ship` re-renders each README image whose source surface changed in the diff. It stamps the app version in the image, and fails the ship if an image is older than its surface's last change.

- **Cluster twin tasks across towers before building them** — CLEAN — value 3 — effort M — risk low — category: simplicity
  Why: several aspect towers feed one queue, and the deferred pile (T-0788 to T-0799, T-0826 to T-0869) shows overlapping "Later from…" clusters. Parallel towers will file the same mechanism twice.
  Done when: filing a task whose brief has a near-twin in another tower attaches it to the twin, with a one-line note naming it. A fixture with two such briefs yields one task.

- **Add `sampo report` for strangers' bug reports** — FEATURE — value 4 — effort M — risk med — category: developer experience
  Why: T-0352 plans to publish Desktop on GitHub, and the README points strangers to install. Today a failure needs the user's own state to diagnose.
  Done when: the command bundles `sampo doctor`, versions, hook p95s and the last 50 ledger lines with paths and secrets redacted. It prints the bundle before anything leaves the machine, and a canary secret never appears in it.

- **Age every friction entry on a visible board** — FEATURE — value 3 — effort S — risk low — category: observability
  Why: the 2026-11-08 steer says Sampo's own process must self-improve. The metric that shows it is how long a friction note lives before a fix, and nothing shows it.
  Done when: `sampo scorecard` lists the median and oldest age of open friction notes. An entry older than 14 days with no task gets one filed, and a test with seeded ages checks the order.

- **Promote a project skill to user level when it recurs** — FEATURE — value 3 — effort M — risk med — category: user value
  Why: the user asked for skills drafted from history, and they work across repos (parlor, this one). A skill that proves useful in one place stays invisible in the next.
  Done when: a drafted skill used successfully in 2 projects is offered once for user-level install, with the run evidence attached. It never installs without a yes, and a fixture across two repos shows the offer.

- **Wild: draft the user's next standing steer** — FEATURE — value 4 — effort M — risk med — category: unspoken needs
  Why: wild. The steers file shows clear patterns ("never block on me", "keep working the queue", "lean first"). When the same correction arrives for the third time, Sampo could propose the rule in the user's own words before they have to state it.
  Done when: after a third repeated correction, the morning card shows a drafted steer with its three source quotes. One key accepts it through `fm decide --check`, and a replay of past steers reproduces at least 3 real ones.

- **Wild: write each morning card as a verse of the Kalevala** — FEATURE — value 2 — effort S — risk low — category: delight
  Why: wild. The project is named for the epic and has a deliberate Finnish-myth design language. A trochaic-tetrameter stanza of the night's work, set above the plain facts, would be something the user shows others.
  Done when: the card opens with a 4-line stanza of 8-syllable trochaic lines, derived only from ledger facts, followed by the plain list. A test checks the meter and that every number in the verse matches the list.

- **Wild: strike a forge bell when a tower reaches DONE** — FEATURE — value 2 — effort S — risk low — category: delight
  Why: wild. Finishing is the rarest event in this system, and nothing marks it. The live page already carries the forge theme, so a struck-metal flash and an opt-in sound would mark it.
  Done when: a DONE tower triggers a one-time animation and sound on the live page, off by default and silenced under reduced motion. It never replays on reload.

- **Wild: film how the architecture grew from git history** — FEATURE — value 3 — effort L — risk low — category: delight
  Why: wild. The map shows 9243 files and the site has an astrolabe design. A time-lapse of modules appearing, grouped by tower generation, would explain Sampo to a newcomer in 30 seconds and make a strong README header.
  Done when: `sampo film` outputs an SVG or MP4 under 3 MB from commit history, with one frame per generation and a legend, and the README embeds it.

Next question: What does the user do in the first 5 minutes after waking, and which of these cards, forecasts or bells do they actually look at, as shown by their opens and edits?
Next question: Which of Sampo's stored constants and steers quote an external fact, and which of those facts has already changed without anyone noticing?
