# Brainstorm — lens: corrections

- **Score anticipation by recall against the user's later corrections** — FEATURE — value 5 — effort M — risk low — category: exam
  Why: the exam asks whether Sampo foresees failures, but every correction in the pack (lane cap, ship gap, stale server, vacuous prove) was found by the user, not by Sampo. Earlier ideas score forecasts by Brier and calibration but never ask what share of real corrections had been forecast beforehand.
  Done when: `sampo scorecard` prints "foreseen N of M corrections in the last 30 days", where foreseen means a dated, sealed prediction or alarm of the same failure class predates the user's message.

- **Rebuild the eve-of-incident state and time the detection** — FEATURE — value 5 — effort L — risk med — category: exam
  Why: for each dated correction (e.g. 2026-11-07 ship gap 13:16 to 23:5x, 22 stuck lanes) git history and the ledgers can reconstruct the state a day before. Run Sampo's checks there and score time-to-detect. Earlier "replay corrections" ideas replay the asks, not the machine state.
  Done when: an exam scenario restores the eve snapshot, runs the checks, and reports whether and after how many minutes an alarm named the failure.

- **Map failure classes to detectors and list the empty rows** — FEATURE — value 4 — effort M — risk low — category: coverage
  Why: the corrections fall into classes (stale premise, leaked counter, vacuous proof, stale process, unshipped output). Nothing shows which classes have a live detector and which have only a fix.
  Done when: `sampo doctor` prints a class table with detector, last-fired date, and "none" rows, and each closed FIX must name its class.

- **Record every gate refusal and alarm on sustained refusal with idle capacity** — FEATURE — value 5 — effort S — risk low — category: reliability
  Why: "22 unmerged lanes refused every builder" went unnoticed until the user said so. A cap that refuses for N minutes while the queue is non-empty and the box is idle is itself the signal.
  Done when: in a fixture with a saturated cap and open tasks, a FIX is filed within one tick naming the cap and its holders.

- **Add `sampo why-idle`** — FEATURE — value 4 — effort S — risk low — category: observability
  Why: the user's unspoken question during a silent stretch is "why is nothing running?". The refusal ledger above can answer in one line (cap, holders, since when, the one command that frees it).
  Done when: with a planted stuck cap, the verb names it and the freeing command in under 2 seconds.

- **Watch the host's release notes for premises they break** — FEATURE — value 4 — effort M — risk low — category: premises
  Why: the 2026-11-08 steer says Claude Code dropped the 5-hour window, which invalidated SESSION_K's rationale. A diff of each new host version's changelog against premise strings in the code and docs could have flagged it before the user did.
  Done when: a fixture changelog line mentioning "usage window" files a task citing every constant and doc line whose rationale contains that phrase.

- **Chase a changed constant through prose** — FIX — value 3 — effort S — risk low — category: docs
  Why: SESSION_K went 2 → 4, and the rationale also lives in MASTER.md, commit text and tests. When a steer changes a value, the old number and reason survive in prose and mislead later sessions.
  Done when: changing a registered constant lists every doc and comment still stating the old value or reason, and `sampo check` fails until they are updated or waived.

- **Rate each filer by its drop rate and throttle the worst** — FEATURE — value 3 — effort S — risk low — category: simplicity
  Why: the drops in the pack are mostly self-filed items ("premise refuted", "load-time flake", "lane left behind after merge"). Per-source drop rates show which filers waste queue and reviews.
  Done when: the scorecard lists drop rate per filer, and a filer over a set threshold for two ticks has its new items held for a premise check.

- **Run a pre-night readiness check** — FEATURE — value 4 — effort M — risk low — category: unattended
  Why: the overnight failures (ship stopped for ten hours, builders refused) were fixable at 22:00. A short check of caps, ship lag, stale servers and spend headroom, posted before the user leaves, beats a morning card that reports the damage afterward.
  Done when: running it against the 2026-11-07 eve snapshot lists the stuck merge-train ship and the lane count.

- **Count post-ship corrections per feature as a teething score** — FEATURE — value 3 — effort S — risk low — category: user value
  Why: T-3841 then T-3842 on prove, and repeated lane fixes, show features that bite in their first week. The user's messages naming a feature within 7 days of ship are a free signal for where to audit next.
  Done when: each shipped task shows a count of later user messages that mention it, and the top three get an audit task.

- **Wild: Run a Cassandra lane that is paid only for predictions that come true** — FEATURE — value 4 — effort M — risk med — category: agents
  Why: an idle lane writes dated, specific failure forecasts. It is credited when one is realized and debited for cry-wolf, which feeds the recall score above and lets the exam rank forecasters.
  Done when: a week of forecasts yields a table of hits, misses and false alarms per forecaster, with the unfired ones expiring visibly.

- **Wild: Add a weekly one-line worry slot** — FEATURE — value 3 — effort S — risk low — category: delight
  Why: the user's corrections show worries they only voice after the failure. One typed line a week ("I worry the train stops shipping") compiles overnight into a detector or a documented "can't detect", and the morning reply says which.
  Done when: a typed worry produces either a registered probe or a stated reason it cannot be probed, within one night.

- **Wild: Drill each past correction as a staged recurrence** — FEATURE — value 4 — effort L — risk med — category: reliability
  Why: re-create the lane-cap leak or the stale server in a sandbox state directory and check the alarm fires within N minutes. This turns each fixed correction into a standing fire drill rather than a one-time test.
  Done when: a nightly drill runs one random past correction and fails loudly if the matching alarm stays silent.

Next question: Which of the user's 2026-11 corrections were found by the user's own eyes rather than by any Sampo check, and how many hours did each run undetected?
Next question: Does the pack show any alarm that fired correctly and was ignored, which would show whether the gap is detection or surfacing?
