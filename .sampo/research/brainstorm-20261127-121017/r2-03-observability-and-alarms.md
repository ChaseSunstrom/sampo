# Brainstorm — lens: observability and alarms

- **Count silent tool denials as infrastructure errors** — FIX — value 5 — effort S — risk low — category: review pilot
  Why: The lens reviewers' Read/Grep calls are silently denied outside their allowed dirs, and the cheap lens then answers "changes needed" (cause E, T-6296). The denial never reaches the verdict record, so nothing counts it.
  Done when: a denied tool call writes a typed `infra_denied` record with the path and tool name, the pilot's verdict is marked blocked rather than changes-needed, and a test with a forbidden path fails if either is missing.

- **Give every refusal line a stable code** — CLEAN — value 4 — effort S — risk low — category: logs
  Why: `[lane pilot: not started]` printed for 27 lanes with no code, so the lead had to read prose by hand. Stable codes make the counts greppable.
  Done when: every lane refusal and hold line carries a code from one table, and `sampo status --codes` prints a count per code that matches the lane list.

- **Show the project-lock holder and its wait live** — FEATURE — value 4 — effort S — risk low — category: runner lock
  Why: The runner died when a land held the project lock past 5 s and took every live builder with it (T-7195). Nobody could see who held the lock or for how long until the crash.
  Done when: while a lock is held, the Board shows holder, purpose, and seconds held; a 5 s hold raises a `lock_long` event in the journal.

- **Stamp each lane state with its entry time and show its age** — FEATURE — value 5 — effort S — risk low — category: lane state
  Why: An orphaned lane sat in `building` for 475 h with no alarm (orphaned-lanes ask). Age in state is the signal that would have caught it on day one.
  Done when: every lane carries `state_since`; a lane in one state past its stage's p90 shows as stale on the Board and in `sampo status`.

- **Measure the runner's own loop lag and expose heartbeat age** — FEATURE — value 4 — effort S — risk low — category: runner health
  Why: The runner's pool crashed on its next pass (T-7284) and nothing noticed for hours. A loop that stops ticking looks identical to a loop with no work.
  Done when: each pass writes a heartbeat with its duration; a pass gap over 60 s raises one alarm, and a test that blocks the loop triggers it.

- **Export runner metrics as Prometheus text on localhost** — FEATURE — value 3 — effort M — risk low — category: metrics
  Why: The lead reads logs by hand and has no numbers to graph over time; the cost and landing measures live only in one-off reports.
  Done when: `curl localhost:<port>/metrics` returns lane counts by state, builder-done-to-trunk histogram, refusal counts by code, and the lock-hold gauge, and a parser accepts the output.

- **Alarm on a refusal signature never seen before** — FEATURE — value 4 — effort M — risk med — category: anomaly
  Why: Known refusal kinds already get grouped, but a brand-new failure mode (like the denied-tool case) gets no page until someone reads the log.
  Done when: a refusal whose code-and-reason signature has not appeared in the last 30 days emits one alarm, and replaying the pack's logs fires it on the denied-tool case.

- **Attach a one-command fix and a re-check to every alarm** — FEATURE — value 4 — effort M — risk med — category: runbooks
  Why: Each alarm so far tells the lead what broke but not what to run next, so every fix is a fresh lead turn (about 52 lanes needed hand closes).
  Done when: each alarm rule names an allowlisted command and a check that must pass afterward, and `sampo alarm <id>` runs the command only from the allowlist and records the check result.

- **Keep an always-on on-disk ring of the last 500 events** — FEATURE — value 3 — effort S — risk low — category: forensics
  Why: Logs were split across run-foreman log, land.log and pilot.log, and the cause of each stall had to be pieced together from all three.
  Done when: each event is appended to one ring file that survives a crash, and `sampo ring dump` reconstructs the last 500 events in order after a kill -9.

- **Wild: Make the factory audible** — FEATURE — value 2 — effort S — risk low — category: ambient signal
  Why: Assumption: a stall that prints nothing is easiest to miss when you are not watching the Board. A steady tone for throughput that drops to silence on a stall is hard to ignore.
  Done when: with the sound setting on, a stalled pipeline for 10 min goes silent and a landing plays one short tone, and the sound is off by default.

- **Wild: Ask stuck builders for a one-line status on a timer** — FEATURE — value 3 — effort M — risk med — category: builders
  Why: Assumption: a builder that is blocked often knows why and cannot say it unless asked. A timed question ("one line: blocked on what?") turns a silent lane into a labelled one.
  Done when: a lane with no state change for 2 h gets one status question, the one-line answer lands on its card, and no more than one question per lane per 2 h is sent.

- **Wild: Page the lead when the digest goes unread** — FEATURE — value 3 — effort S — risk low — category: attention
  Why: Assumption: the lead cannot read the alarms it is paged on. If lanes wait while the last digest is unread for 6 h, that gap is itself the incident.
  Done when: a digest with waiting lanes and no read receipt after 6 h raises one alarm, and reading the Board clears it.

Next question: Which alarms actually fired on the user's machine over the last month, and how many of those pages did the user act on within an hour?
Next question: What does the Board's alarm panel show when the metrics exporter, the journal and the heartbeat all fail at once, and which of those failures would be silent?
