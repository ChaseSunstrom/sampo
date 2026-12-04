# Brainstorm — lens: forecasts

- **Score anticipation by lead time, against a naive baseline** — FEATURE — value 5 — effort M — risk low — category: anticipation exam
  Why: the request is an exam of failure prediction, but past ideas score recall, not how early. Moon's `sampo hotfn` (churn × size × FIX touches) is a free baseline. Check out the repo at a past commit, have Sampo emit dated warnings, then reveal the FIX tasks that followed.
  Done when: `sampo exam anticipation` prints, per warning class, median hours of lead and a precision/recall delta against the `hotfn` baseline, and fails if Sampo doesn't beat it.

- **Replay the 2026-11-07/08 incidents as lead-time scenarios** — FEATURE — value 5 — effort M — risk low — category: anticipation exam
  Why: the pack names real misses: ship lag from 13:16 to 23:5x, 22 merged-but-open lanes refusing every builder, a stale live server, and the 5-hour window assumption going stale. Each was noticed by the user, not by Sampo.
  Done when: each incident is a fixture with a fake clock, and the exam records the first tick at which Sampo would have warned. The ones where it never warns are listed as gaps.

- **Track headroom on every cap, timeout and counter** — FEATURE — value 4 — effort M — risk low — category: observability
  Why: `UNMERGED_MAX`, the builder cap, session timeouts "booked at the cap", the spend cap and hook budgets all failed only when they hit zero. Nothing recorded how close they ran.
  Done when: a ledger stores used/limit per cap per tick, `sampo scorecard` shows the three tightest, and a trend crossing 80% for two ticks files a task.

- **Simulate the lane-cap state machine under bursts** — FIX — value 4 — effort M — risk low — category: reliability
  Why: a merged lane waiting on its close was counted as unmerged and starved the drive. A queueing model with synthetic bursts would find that class of starvation before it happens.
  Done when: a test drives the real cap logic with 50 synthetic lanes in mixed states and asserts that no state mix refuses all builders for more than N ticks. It must fail on the pre-fix counting rule.

- **Forecast the merge-train outcome when a lane is created** — FEATURE — value 4 — effort M — risk med — category: user value
  Why: train triage is hand work (a left-out lane, read its red classes, merge main, requeue). Past train results plus the touched files could predict left-out risk early.
  Done when: `sampo lane new` prints a risk band with the two nearest past lanes. A backtest on the last 100 lanes shows the "high" band is left out at least 2× as often as "low".

- **Predict whether a Kalevala session step will fail before launching it** — FEATURE — value 4 — effort M — risk low — category: agents
  Why: steps that file nothing count as failed, and timeouts are booked at the cap. Brief size, tower stage and past outcomes should predict timeout or empty-filing risk.
  Done when: a step with predicted failure over a threshold gets a larger cap or a split brief, and the wave log shows the prediction beside the outcome for 20 steps.

- **Forecast the weekly usage-share exhaustion date** — FEATURE — value 4 — effort S — risk low — category: user value
  Why: the 5-hour window is gone and the cap now bounds spend between share checks, so the real limit is weekly. A burn-rate line would let the drive defer heavy L tasks before it hits a wall. The user's standing rule says to wait out limits, not drop work.
  Done when: `sampo budget` prints "share runs out ~Thu 14:00 at the current burn" and the drive moves L tasks later when that date is before the week's end.

- **Project when each state folder crosses a speed cliff** — PERFORMANCE — value 3 — effort S — risk low — category: performance
  Why: `.sampo/research` has 2836 files, `tasks` 2418 and `archive` 1206, and they only grow. A verb that scans them gets slower silently.
  Done when: a weekly job fits growth against per-verb timings and files a task naming the verb and the projected date it exceeds its budget.

- **Wild: Fake-host-from-the-future exam** — FEATURE — value 4 — effort L — risk med — category: anticipation exam
  Why: Claude Code removed the 5-hour window and SESSION_K had to change by hand. A stub host that applies announced or plausible next changes (renamed hook field, removed flag, new permission prompt, changed limits) would show which Sampo assumptions break. Assumption: release notes can be read into a change list.
  Done when: running the suite against the stub host fails with a named list of assumptions, and each one becomes a registered probe.

- **Wild: Cassandra, paid only for lead time, charged for crying wolf** — FEATURE — value 3 — effort M — risk med — category: agents
  Why: a standing forecaster child reads the ledger each tick and posts dated predictions. It earns credit only when a prediction comes true before a human notices, and is charged for false ones. Assumption: the outcome ledger is detailed enough to resolve predictions.
  Done when: after two weeks `sampo scorecard` shows Cassandra's hit rate, mean lead time and false-alarm cost, and it is muted automatically if net value is negative.

- **Wild: Pre-run tomorrow's queue as a dry-run on idle hardware** — FEATURE — value 3 — effort L — risk med — category: reliability
  Why: Sampo already runs lanes and local models. Idle hours could start the next ten tasks in throwaway copies, read-only and capped, to surface blockers such as a missing dependency or a red baseline before the real run.
  Done when: a morning list shows per task "would block because X" or "clear", and a backtest shows at least half of the real blockers were predicted.

- **Wild: Print a failure-weather line at session start** — FEATURE — value 3 — effort S — risk low — category: delight
  Why: the user lives in the terminal. One line such as "train: 30% red · share: 4 days left · live page: stale 2 h" would carry the forecasts above without a new screen. Assumption: the other forecasts exist first.
  Done when: SessionStart shows the line in under 50 ms from cached forecasts, and it is silent when nothing is elevated.

- **Gate "fixed" claims on a recurrence forecast** — FEATURE — value 3 — effort M — risk low — category: reliability
  Why: the hand-work list shows the same class returning (stale services, caps, rename residue). Each closed FIX could name its likeliest recurrence trigger and get a cheap watcher.
  Done when: `sampo task finish` on a FIX requires a recurrence line plus a registered probe. A probe firing after close reopens the task with that line quoted.

Next question: Which past warnings did the user ignore or overrule, and was the user right, so the exam scores usefulness and not only accuracy?
Next question: Can a forecast be wrong in a way that harms (deferring work, blocking a lane), and what is the cost of acting on a false one versus ignoring a true one?
