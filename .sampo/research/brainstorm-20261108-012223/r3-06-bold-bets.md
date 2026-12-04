# Brainstorm — lens: bold bets

- **Run the Anticipation Exam as a lead-time scoreboard on replayed incidents** — FEATURE — value 5 — effort L — risk med — category: exam
  Why: The request is an exam of Sampo's ability to foresee failures. The pack lists the 2026-11-07/08 incidents (22 stuck "unmerged" lanes, no ship for 10+ hours, stale live server, stale skills in running sessions), and each was a miss found by hand. Assumption: each incident can be reconstructed from git and ledger state at its eve.
  Done when: `sampo exam anticipate` replays at least 6 past incidents from their eve-state, prints per-incident lead time (or "missed"), and a naive churn × FIX-history baseline is scored on the same set.

- **Gate "fixed" closes on a registered recurrence probe** — FEATURE — value 5 — effort M — risk low — category: anticipation
  Why: The same classes recur: stale processes (live server, skills) and counters that disagree with the truth (merged lanes counted as unmerged). Assumption: most FIX closes can name one cheap command that would show the failure returning.
  Done when: closing a FIX task without a `Recurs-if:` probe is refused, and `sampo doctor` runs every registered probe and prints which have gone red.

- **Model-check the lane, cap and ship state machine** — FIX — value 5 — effort M — risk low — category: liveness
  Why: Evidence: merged-but-open lanes blocked every builder, and priority trains never shipped. Both are liveness bugs in one small state machine. Assumption: the states and transitions can be written as a table.
  Done when: an exhaustive small-scope search over lanes {open, merged, closed, left-out} × caps proves "work waiting and capacity free implies progress", fails on a replay of the 2026-11-07 state, and passes on the fixed code.

- **Forecast resource exhaustion with a run-out date per finite quantity** — FEATURE — value 4 — effort M — risk low — category: forecasting
  Why: The usage window changed under Kalevala (SESSION_K 2 → 4), cache reads are ~70% of tokens, and state folders hold 9,243 files. Assumption: the spend ledger and folder sizes have enough history to fit a trend.
  Done when: `sampo almanac` lists spend share, state size, inbox size and lane count, each with a projected date or "stable", and a back-test on the last 30 days reports forecast error.

- **Report fail-open versus fail-closed headroom for hooks, timeouts and caps** — PERFORMANCE — value 4 — effort M — risk med — category: performance
  Why: Capped Kalevala children were killed with nothing filed, the 5-hour assumption broke, and hooks must stay lean without weakening the Ward. Assumption: timings are already logged by the bench.
  Done when: a per-hook and per-step table shows p95 against its budget with percent headroom, and the ship gate fails if any Ward-path hook drops below a set margin.

- **Run an update-path matrix from every released tag in a ghost home** — SECURITY — value 4 — effort L — risk med — category: update safety
  Why: T-3874 adds automatic updates on by default, and the rename left many old-name paths (`foreman` shims, `~/.claude/foreman`). A failed update on a user's live state is costly. Assumption: tags exist for past releases.
  Done when: CI builds a fixture home per past tag, runs `sampo update` on a copy with lanes in flight, and asserts the Ward still refuses its corpus afterwards, with automatic rollback if the first session fails.

- **Pin a guard-parity check to every lean cut and self-edit** — SECURITY — value 5 — effort M — risk low — category: guard integrity
  Why: Standing steers push token cuts and Kalevala self-edits while the Ward must keep refusing. The pack shows lean cuts as the stated direction. Assumption: a refusal corpus already exists in the tests.
  Done when: the ship gate replays the refusal corpus through the full Ward and every fast path, and fails if any previously refused command is allowed.

- **Wild: Run a Cassandra lane paid only for predictions that come true** — FEATURE — value 4 — effort M — risk med — category: anticipation — wild
  Why: Without a cost for false alarms, forecasting turns into noise. A child that must name a probe command, and is charged for each wolf cried, gives the exam an adversary. Assumption: probes can be run read-only.
  Done when: each prediction carries a probe, a resolver date, and a hit or miss record, and the scorecard shows the lane's precision and lead time.

- **Wild: Replay the system on a stub host from next year** — SECURITY — value 4 — effort L — risk med — category: host drift — wild
  Why: Claude Code removed the 5-hour window, and renamed skills and plugins broke running sessions. A stub host that renames hook fields, drops events and changes payloads would show what breaks next. Assumption: hook payloads can be recorded and mutated.
  Done when: the suite runs against three mutated host payload shapes, and each failure either fails closed in the Ward or is listed with a fallback.

- **Wild: Seal a weekly forecast of the user's next correction, then score it** — FEATURE — value 3 — effort S — risk low — category: user model — wild
  Why: The pack's corrections come in classes (stale process, wrong counter, missing skill), and the earlier ideas call this a pre-mortem. Assumption: a short weekly seal is enough to compare against later steers.
  Done when: a hash-sealed prediction file is written each Sunday, and the next week's steers are matched against it with a hit rate on the scorecard.

- **Add a ship-lag alarm and a `sampo why-idle` verb** — FIX — value 4 — effort S — risk low — category: liveness
  Why: GitHub got no code from 13:16 to 23:5x with merged work waiting. Idle capacity with queued work was visible only by hand. Assumption: merge and ship timestamps are in the ledger.
  Done when: merged-unshipped work older than one train cadence raises an alert, and `sampo why-idle` names the blocking cap, lock or hold for each idle slot.

- **Make the Kalevala session budget a precomputed worst-case envelope** — PERFORMANCE — value 3 — effort S — risk low — category: spend control
  Why: A recent commit changed the cap from a 5-hour window to a per-round bound across four sessions, and timeouts are booked at the cap. Assumption: the model prices and caps are in config.
  Done when: before a round starts, `sampo kalevala plan` prints the maximum possible spend and refuses a round whose envelope exceeds the remaining weekly share.

- **Wild: Mutate a hostile host, then see which guards notice** — SECURITY — value 3 — effort M — risk med — category: guard coverage — wild
  Why: Guards that never fire are unproven, and the pack lists many fail-open timeouts. Assumption: a mutation harness can wrap the existing hook runner.
  Done when: a nightly job injects timeouts, missing fields and crashes into each hook, and reports the guards that failed open without a logged reason.

Next question: Which of the corrections in the user's history were predictable from the repo state one commit earlier, and which could only have been known from outside the repo?
Next question: What does a false alarm cost the user in attention, and what alarm budget per week keeps trust in the anticipator?
