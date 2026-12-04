# Brainstorm — lens: simplicity

- **Derive every lane status from one function** — FIX — value 5 — effort S — risk low — category: lane state
  Why: `resume_cause` matches reason text ("changes needed … after N fix round") and misses 8 lanes, while pilotsig refuses closed tasks, so runner, pilot and board read the same fact and disagree (B, A).
  Done when: a table test feeds every recorded pilot reason string through one status function, each maps to exactly one status, and no other code parses reason text.

- **Report a lens that cannot read its inputs as unavailable** — FIX — value 5 — effort S — risk low — category: pilot review
  Why: lens reviewers are denied Read/Grep outside allowed dirs and fail closed to "changes needed", which sends lanes to exception (E, T-6296).
  Done when: a lens run with denied tools yields `unavailable`, the lane is retried rather than parked, and a test denies Read and asserts no exception is recorded.

- **Replace the three log files with one lane event journal** — CLEAN — value 4 — effort M — risk low — category: observability
  Why: runner, pilot and land write run-foreman log, land.log and pilot.log, and the lead reads them by hand hours later (the "capture on their own" section).
  Done when: `sampo log T-x` prints a lane's full history from one file, and the three old logs are generated views of it.

- **Retire one park-and-retry table** — CLEAN — value 4 — effort S — risk medium — category: reliability
  Why: RECOVERIES_MAX=2, EXCEPTION_TRIES=3, the 45-minute cooldown, blocked and recovery-cap states each park lanes separately (B, D).
  Done when: a single table maps each park reason to a retry count and cooldown, and a test enumerates every park reason and asserts it has a row.

- **Retry a refused close when its cause clears, without a lead turn** — FIX — value 4 — effort S — risk low — category: take-back
  Why: 26 refused closes were never retried after the cause went away (C).
  Done when: a refusal records its cause, the runner re-runs the close when that cause changes, and a test fixes the cause and watches the close land.

- **Measure NUMBERS automatically and retire the hand-typed line** — FEATURE — value 4 — effort S — risk low — category: close gates
  Why: hot-path lanes block on an empty NUMBERS line (F), so builders type numbers nobody measured.
  Done when: a hot-path lane with no NUMBERS line gets a runner-measured benchmark attached, and its speed review passes without a builder turn.

- **Give every gate a one-line purpose or delete it** — CLEAN — value 4 — effort S — risk low — category: gates
  Why: the close form asks for docs, lesson, why-not-caught, NUMBERS and proof, and ~52 lanes needed hand closes over fields some gates never read (C).
  Done when: `sampo gates` lists each gate with its purpose and last catch date, and `sampo doctor` fails on a gate with no purpose.

- **Cap the ideas page at 30 and archive the rest** — CLEAN — value 3 — effort S — risk low — category: brainstorm
  Why: the "ideas so far" list repeats the same ideas in several phrasings, and every child reads all of it.
  Done when: a run writes at most 30 ranked ideas to the pack, moves the rest to an archive file, and a test keeps the pack under a fixed byte cap.

- **Make `fm` and `sampo` one verb table** — CLEAN — value 3 — effort M — risk low — category: developer experience
  Why: `plugin/bin/fm` and `plugin/bin/sampo` both exist and the standing rules keep old names working, so two verb sets drift.
  Done when: both names resolve through one verb table, and a test asserts every verb in the table is reachable under both names.

- **Show every lane as one of three outcomes: land, hold, drop** — FEATURE — value 4 — effort S — risk low — category: user-facing status — wild
  Why: wild: the many internal states collapse into three words for the lead, with the detail one keystroke away. Assumption: the lead acts on outcome, not on reason.
  Done when: the board and the lead's summary show only those three words, and every internal state maps to exactly one of them in a test.

- **Run the whole pipeline as one cron-driven loop** — FEATURE — value 3 — effort L — risk high — category: runner — wild
  Why: wild: the resident runner, pilot, land, lock files and suite slot become one short loop that takes one step per lane and exits, woken every few minutes. Assumption: minute-level latency is acceptable for landing.
  Done when: a loop run from cron lands a green lane end to end with no resident process, and its wall time is within 2x of the daemon on the same lane set.

- **Brainstorm with one child, not nine lenses** — PERFORMANCE — value 3 — effort S — risk medium — category: brainstorm — wild
  Why: wild: the nine lenses repeat each other heavily, and the cost of duplicates is paid in every later read. Assumption: one well-briefed child finds most of the same top ideas.
  Done when: on the same pack, a one-child run and the nine-lens run share at least 80% of their top 10 ideas, measured by a script.

Next question: Which lane outcome does the lead act on, and is any fact it needs still only in a log line it must read by hand?
Next question: Which gates changed a land outcome in the last 30 days, and what would have landed if each one were deleted?
