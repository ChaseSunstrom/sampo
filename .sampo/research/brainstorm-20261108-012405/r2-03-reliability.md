# Brainstorm — lens: reliability

Reliability reading: what keeps a multi-day Kalevala climb correct through crashes, hand interventions, host drift and concurrent sessions. None of these repeat the list above.

- **Fence every session-step filing with an epoch token** — FIX — value 4 — effort M — risk low — category: tower integrity
  Why: Kalevala now runs waves of K headless sessions and holds towers after two failures. A session that outlives its timeout, or belongs to a crashed driver, can still file into a tower a newer driver has moved on from.
  Done when: a test starts step A, bumps the epoch as a restarted driver would, lets A finish, and A's filing is refused and logged as `stale-epoch` with nothing written.

- **Sweep global invariants every tick and repair hand-made drift** — FEATURE — value 5 — effort M — risk med — category: state consistency
  Why: 22 "unmerged" lanes, mostly merged and left open after a hand close, refused every builder on 2026-11-07. Hand actions leave state that the cap accounting then misreads.
  Done when: `sampo invariants` lists named rules (merged lane counted as unmerged, closed task with open lane, ship pointer behind main). A planted violation is detected, repaired or filed within one tick, and a clean state gives zero output.

- **Hold a tower only for content failures, not infrastructure ones** — FIX — value 4 — effort S — risk low — category: Kalevala
  Why: "held after two failures" treats a 429, OOM, killed process or disk-full the same as a session that filed nothing. The first kind says nothing about the tower.
  Done when: a fault-injected step failing with a transport error twice does not set a hold. Two "filed nothing" results do, and the hold record names the cause class.

- **Lint that every subprocess and network call has a timeout and a process-group kill** — CLEAN — value 4 — effort M — risk low — category: hangs
  Why: the drive is meant to run for days. One unbounded `git`, `claude` or `curl` call freezes it silently. Timeouts are already booked at the cap, which shows they matter.
  Done when: a static check fails CI on any `subprocess.run`, `Popen` or `urlopen` without a timeout. An allowlist entry needs a reason string.

- **Reserve spend before launch and settle after, so a wave of K cannot overshoot the cap** — FIX — value 4 — effort M — risk med — category: spend safety
  Why: the cap "bounds spend between share checks", and four sessions run per round. Booking after the fact lets concurrent sessions and crashes undercount.
  Done when: a test launches 4 sessions against a cap that fits 3. The fourth waits, a crash mid-session settles at the reserved amount, and total booked spend never exceeds the cap.

- **Run a headless-runner contract canary when the host version changes** — SECURITY — value 3 — effort S — risk low — category: host drift
  Why: Claude Code just dropped its 5-hour window, which invalidated SESSION_K's rationale. The session runner parses host output and flags that can drift without notice.
  Done when: on a changed `claude --version`, one cheap session runs against a golden schema. A mismatch pauses wave launches and files one FIX naming the field that changed.

- **Age lanes in the merge train so none starves** — PERFORMANCE — value 3 — effort S — risk low — category: fairness
  Why: lanes are "left out" of trains and need hand triage. Priority trains that jump the queue make a quiet lane's wait unbounded.
  Done when: a simulated train with a steady stream of priority lanes merges a low-priority lane within N trains. Its wait time shows in `sampo status`.

- **Roll back automatically if three ticks fail after an update** — FEATURE — value 4 — effort M — risk med — category: update safety
  Why: T-3874 adds automatic updates, on by default, so a bad release reaches an unattended box with nobody to run `--rollback`.
  Done when: a deliberately broken release makes the post-update health probe fail three times. The previous version is restored, the update is pinned off for that tag, and a note is left for the user.

- **Put a monotone sequence number on every ledger and alarm on gaps or duplicates** — SECURITY — value 3 — effort M — risk low — category: ledger integrity
  Why: parallel lanes and a crash can lose or double-append. Today that only shows up as a wrong count later, such as the 22 stuck lanes.
  Done when: deleting or duplicating a ledger line in a test is detected on the next read, with the missing sequence number named.

- **Wild: simulate the whole drive deterministically** — FEATURE — value 5 — effort L — risk med — category: testing
  Why: wild. Real-time chaos runs catch few interleavings. A virtual clock, virtual filesystem and scripted fake `claude`, all driven from a seed, would let CI run thousands of crash, timeout and concurrency schedules in minutes.
  Done when: `sampo sim --seeds 2000` runs the real drive code. A planted fencing or cap bug is found by some seed, and the failing seed replays exactly.

- **Wild: bisect the queue when the drive crash-loops** — FEATURE — value 4 — effort M — risk med — category: poison pills
  Why: wild. A crash-loop quarantine is only deferred in T-0798, and it is blind. Dry-running candidate tasks or lanes in a scratch copy finds the one that wedges the drive and parks it with a repro.
  Done when: a planted poison task makes the drive crash on every tick. Within N ticks it is parked, the other work continues, and a repro command is attached.

- **Wild: hire a wedge hunter against a throwaway copy of the install** — FEATURE — value 3 — effort L — risk med — category: adversarial testing
  Why: wild. A sandboxed agent using only public verbs tries to deadlock, starve or desync the drive, and it is rewarded for each wedge it finds. Each win becomes a sim scenario, so the hunter finds failures the authors would not think to write.
  Done when: one run against a copy with a planted lost-update bug reproduces it and writes a failing scenario. It touches nothing outside the copy.

- **Expose `sampo healthz` with per-subsystem staleness ages and exit codes** — FEATURE — value 3 — effort S — risk low — category: ops
  Why: the live server served stale code for hours, and the drive, ship and the live page each fail in their own way. External monitors and the hourly tick have no one cheap, scriptable "is it alive and current" check.
  Done when: `sampo healthz --json` gives nonzero exit if the drive tick, ship pointer or live server is older than its bound. Each age is shown, and a stopped service turns it red.

On the left-over question about what a wrong stop costs: record every reopen with the stop reason that preceded it. That is the only label that scores stop rules against what the user actually felt.

Next question: which Kalevala failures so far were infrastructure rather than content, and are they recorded with a cause class?
Next question: when the user hand-edits state (closes a lane, merges by hand), which of Sampo's counters silently disagree afterwards?
