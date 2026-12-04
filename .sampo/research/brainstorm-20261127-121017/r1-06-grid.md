# Brainstorm — lens: grid

- **Capture pilot and land findings as tasks** — FEATURE — value 5 — effort M — risk med — category: intake
  Why: Cell: runner × unattended × missing. The runner, pilot and land print findings only to pilot.log, land.log and run-foreman. The lead found causes A–F hours or days late by reading logs. Assumption: `sampo capture --source discovered` accepts these calls without a lead turn.
  Done when: a forced pilot refusal in a test files one deduped discovered task carrying its evidence line, and no finding path ends in a log only.

- **Resume dirty and blocked lanes on their own** — FIX — value 5 — effort S — risk low — category: take-back
  Why: Cell: runner × unattended × missing. 22 dirty-worktree lanes, 12 blocked lanes and 5 lanes at the recovery cap are never acted on, and no task is filed for them.
  Done when: a fixture lane with uncommitted files and a fixture blocked lane each resume or file a task within one runner pass.

- **Match changes-needed reasons by structured code, not text** — FIX — value 4 — effort S — risk low — category: take-back
  Why: Cell: pilot × unattended × wrong. resume_cause matches a string, so 8 "changes needed … after N fix round" lanes slip past it.
  Done when: every fix-round reason variant in a parametrised test resumes, and a new reason string fails the test instead of slipping through.

- **Alarm when lanes pile up** — FEATURE — value 5 — effort S — risk low — category: observability
  Why: Cell: Board × user × slow. 53 lanes sat returned but unlanded, and 16 were parked past 2 h before anyone noticed.
  Done when: five lanes parked past 30 min raise one Board banner and one notification within 5 min, checked in a fixture.

- **Show "waiting on you" only when true** — FEATURE — value 4 — effort S — risk low — category: web UI
  Why: Cell: Board × user × unclear. Items that only the user can unblock are spread across the inbox and logs.
  Done when: a fixture with one user-only item shows the line, and an empty fixture hides it.

- **Draft missing close fields from the diff** — FEATURE — value 5 — effort M — risk med — category: lane close
  Why: Cell: lane × builder × missing. About 52 lanes need a hand close for absent docs, lesson, why-not-caught, NUMBERS or proof fields. Assumption: the diff carries enough to draft them.
  Done when: a lane missing NUMBERS or proof gets a drafted block that passes `sampo task finish --dry-run`.

- **Send an empty NUMBERS prompt back to the builder** — FIX — value 4 — effort S — risk low — category: review
  Why: Cell: pilot × builder × unclear. A hot-path lane with an empty NUMBERS line blocks silently, and T-7386 is stuck on it.
  Done when: an empty NUMBERS line puts a one-line request into the builder's lane within one runner pass.

- **Retry refused closes when their cause changes** — FIX — value 4 — effort S — risk low — category: retry
  Why: Cell: train × unattended × missing. EXCEPTION_TRIES dead-ends a lane for 45 min with no follow-up, and 26 refused closes are never retried.
  Done when: a refused close re-runs when its recorded cause changes, shown by a state fixture.

- **Label a lens with no tool access as blocked, not as changes needed** — FIX — value 5 — effort S — risk low — category: review
  Why: Cell: pilot lens × unattended × wrong. A Read or Grep denial makes the cheap lens answer "changes needed" by default, which sends lanes to exception.
  Done when: a denied lens yields "review blocked: tool denied" in its own state, and no lane reaches exception from it.

- **Keep builders alive when the runner waits on the land lock** — FIX — value 5 — effort M — risk med — category: safety
  Why: Cell: runner × unattended × unsafe. A land holding the lock past 5 s makes the runner exit, and that kills every live builder (T-7195).
  Done when: a land holding the lock 30 s leaves every builder PID alive, and the runner waits.

- **Push a lead digest on state change, not on polling** — FEATURE — value 4 — effort S — risk low — category: lead cost
  Why: Cell: lead × user × slow. Fewer lead turns is the main lever on usage, and polling spends turns that read nothing new.
  Done when: one lane state change writes one digest entry and wakes no lead turn.

- **Wild: a tide line for the backlog on the Board** — FEATURE — value 3 — effort S — risk low — category: web UI
  Why: Cell: Board × user × unclear (wild). A waterline rises with parked lanes and drains as they land, and turns red past 2 h, so the state reads at a glance.
  Done when: a fixture with 16 parked lanes shows the line above the 2 h mark, and it falls as lanes land.

- **Wild: a dead-man switch on landing** — FEATURE — value 4 — effort M — risk med — category: reliability
  Why: Cell: runner × unattended × slow (wild). If no lane lands for 6 h while work is queued, the runner files a self-incident and halves its width.
  Done when: a clock fixture with no landings for 6 h files exactly one incident and halves the width.

- **Wild: approve or hold from a read-only phone view** — FEATURE — value 3 — effort L — risk high — category: devices
  Why: Cell: phone × user × missing (wild). A signed one-word verdict (land, hold, drop) from the read-only twin reaches the runner within a minute. The pack lists a phone twin as a seed, but no write path exists.
  Done when: a signed verdict from a test client changes one lane's state, and an unsigned one changes nothing.

Empty cells: phone × builder × every failure (no builder surface on the phone is planned); Board × unattended × unsafe (the Board is read-only by design, so there is no write path to abuse); lead × builder × wrong (the lead brief and the builder report are covered by the existing task-state ideas, so I added none).

Next question: Which findings does the pilot produce as structured records today, and which exist only as prose that a parser would have to guess at?
Next question: What is the runner's width and lane timeout when the host is under memory pressure, and does that state reach the Board?
