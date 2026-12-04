# Brainstorm — lens: observability and alarms

- **Burn-rate alert on builder-to-trunk age** — FEATURE — value 5 — effort M — risk low — category: landing SLO
  Why: Builder-done to trunk runs at a median of 40 h and p90 of 136 h, and no alarm watches it. A single threshold either pages constantly or never. Use two windows (fast 1 h, slow 24 h) and page only when the backlog grows faster than it drains. Assumption: the land stage already records builder-return and merge timestamps.
  Done when: replaying last week's lanes pages once at the first pile-up and stays silent through the steady 40 h median.

- **Correlate alarms into one incident with a shared suspect** — FEATURE — value 4 — effort M — risk low — category: alarm correlation
  Why: The 27 "not started" refusals, the 22 dirty lanes and the lock-held-past-5s crash share causes in the lead's report, but they arrive as separate lines and read as separate problems. Group alarms whose lanes share a lock holder, runner epoch or refusal code, and name the common cause first.
  Done when: three injected alarms sharing one lock holder render as one incident that names that holder.

- **Replay each user-found problem as a missed-alarm test** — FEATURE — value 5 — effort M — risk low — category: alarm coverage
  Why: Every problem the user found by looking (orphaned lanes at 5 h to 475 h, the lock crash, the not-started lanes) had a disk signal before it was noticed, and nothing read it. Each one becomes a fixture: the alarm set must fire on the recorded state or the test fails.
  Done when: all eight incidents listed in the pack fire their alarm on replayed state.

- **Measure each alarm's detection lag against a real stall** — FEATURE — value 4 — effort S — risk low — category: alarm quality
  Why: No alarm reports how long it takes to notice a stall, so the orphans ran for days unnoticed. Record stall start and first page for every rule, and show the slowest rule on the Board.
  Done when: a seeded stall pages within the rule's stated lag, and the Board lists the lag per rule.

- **Dump every thread's stack when the runner stops making progress** — FEATURE — value 3 — effort S — risk low — category: diagnostics
  Why: The lock-held-past-5s crash left no stack, so the cause came from guessing. After N seconds without a pass the runner should write all thread stacks to its log.
  Done when: a test that holds the lock past the threshold writes a stack that names the waiting call.

- **Keep the full journal only for lanes that went wrong** — PERFORMANCE — value 3 — effort S — risk low — category: telemetry
  Why: Three logs (run-foreman, land.log, pilot.log) record every pass, and the lead reads them by hand. Keep every failed, slow or refused lane in full and sample healthy lanes at 1 in 20, so the journal stays readable and cheap. Assumption: journal volume is a real cost.
  Done when: a 500-lane replay keeps 100% of refused lanes and under 10% of the bytes.

- **Thread one correlation id from the ask to the landed commit** — FEATURE — value 4 — effort M — risk low — category: tracing
  Why: An ask like T-7195 passes through the runner, pilot, land and a hook before it lands. The only join is the task id, which the user never sees. Carry one id from capture through lane, review round, land and commit subject.
  Done when: `sampo trace <ask-id>` prints every event from capture to the trunk commit, in order.

- **Forecast when the pilot backlog clears and page when that slips** — FEATURE — value 4 — effort S — risk low — category: forecast
  Why: 100 items wait at the pilot stage, and nobody knows whether they clear before the next runner restart or the weekly reset. Project the clear time from the last hour's landing rate, and page once when the projection moves past a deadline.
  Done when: a replay of the 2026-11-27 backlog projects a clear time within the measured error and pages once when it slips.

- **Give the pager a monthly allowance per alarm rule** — FEATURE — value 3 — effort S — risk low — category: alert budget — wild
  Why: Each rule spends from a fixed number of pages per week. A rule that exhausts its allowance stops paging and files a retune task, so noisy rules are pruned by evidence rather than by mood.
  Done when: a rule past its allowance stops paging and a retune task appears without a lead turn.

- **Learn alarm thresholds from the user's dismissals** — FEATURE — value 3 — effort M — risk med — category: alert tuning — wild
  Why: An alarm the user dismisses twice without acting is evidence it is wrong. Demote it, and show the user the change before it takes effect.
  Done when: two dismissals of the same rule with no action queue a demotion proposal that the user can accept or reject.

- **Show a daily weather report for the pipeline** — FEATURE — value 3 — effort S — risk low — category: status summary — wild
  Why: One line a day in forecast form: backlog age as pressure, refusal rate as humidity, lanes moving per hour as wind. A "storm" is reported only when two readings cross their lines together.
  Done when: a replayed day produces a one-sentence forecast that agrees with the alarms that fired.

Next question: Which of these alarms would have fired during the five-hour orphan window, and what must an alarm carry for the user to act within the first minute?

Next question: What is the cheapest way to tell a stalled lane from a lane that is slow by design, so alarms stop treating every long wait as a failure?
