# Brainstorm — lens: trigger reliability

- **Give every trigger an exactly-once key** — FEATURE — value 5 — effort M — risk low — category: reliability
  Why: orders `--on-change` and `fm ci-watch` capture events, but nothing in the pack dedupes them. Polling plus a restart could create the same task twice. A key of trigger id + event hash is checked in a local ledger before any task is made.
  Done when: replaying the same CI-failure event 5 times, including across a killed and restarted watcher, produces exactly 1 task.

- **Detect missed fires with a dead-man's switch** — FEATURE — value 5 — effort M — risk low — category: observability
  Why: GitHub got no code from 13:16 to 23:5x on 2026-11-07 and nothing noticed. Each trigger declares its expected cadence, and the hourly tick files "should have fired at T, didn't" as a task.
  Done when: in a fake-clock exam, a night timer that is silently disabled raises a missed-fire task within one tick.

- **Run the trigger exam on a fake clock and fake event bus** — FEATURE — value 5 — effort M — risk low — category: exam
  Why: the spec wants trigger scenarios (schedule, file, CI, issue) proven locally and cheaply. This is a harness that advances virtual time and injects scripted events, so a week of schedule runs in seconds with no systemd.
  Done when: `exam` runs the 5 trigger scenarios with no network or systemd and writes pass/fail and "unproven" rows to `exam.jsonl`.

- **Add a storm breaker with debounce, coalescing and a circuit breaker** — FEATURE — value 4 — effort M — risk low — category: safety
  Why: file and event triggers can fire hundreds of times, for example during a branch checkout. Events in a window collapse into one task, and a rate trip opens the breaker and tells the user once.
  Done when: 500 file events in 10 s yield at most 1 task and 1 breaker notice, and the breaker resets after a quiet period.

- **Detect stale triggered runtimes** — FIX — value 4 — effort S — risk low — category: reliability
  Why: sampo-live.service served old code until a hand restart on 2026-11-08, and a session never saw a renamed plugin. Every unit and long-lived watcher records its start sha, and a mismatch with HEAD queues a restart for one yes.
  Done when: after a merge touching a watcher's code, the stale-runtime check flags it within one tick and the restart lands in the install queue.

- **Verify an install by its first real fire** — FEATURE — value 5 — effort M — risk low — category: install queue
  Why: `--print-timer` only prints, and installs queue for one yes. After the yes, the install stays labelled unproven until the timer's first fire is seen in the ledger. Without that, a wrong path or wrong user would go unnoticed.
  Done when: an approved timer with a broken ExecStart shows "installed, unproven, no fire by T+1 cycle" and files a fix task.

- **Add `fm trigger why <event>`** — FEATURE — value 4 — effort S — risk low — category: debuggability
  Why: the trigger-to-task routing table (event → type/tier/route) is a listed gap, and the user keeps asking "why didn't it". The command prints which rules matched, which were suppressed (dedupe, breaker, budget) and what task would be created.
  Done when: for a synthetic event it prints the matched rule, the suppression reason (or "would create T-x"), and exits non-zero if nothing matched.

- **Set a catch-up policy per trigger for sleep, reboot and clock skew** — FEATURE — value 4 — effort M — risk med — category: schedule
  Why: assumption: the box suspends and reboots (the Remote Control unit and `fm night` run on a laptop-class machine). Each trigger declares run-once-on-wake, skip, or coalesce, and a clock jump must not double-fire.
  Done when: in the fake-clock exam, a 30-hour suspend causes exactly one catch-up run for a daily trigger and zero for a skip trigger.

- **Add a loop guard with lineage depth** — SECURITY — value 4 — effort S — risk low — category: safety
  Why: the cycle ship → CI red → trigger task → fix → ship can run unattended and burn budget. Each trigger-born task carries origin and depth, and a cap stops the chain and asks the user.
  Done when: a scenario where each fix retriggers CI stops at the depth cap with one escalation and no further tasks.

- **Treat issue and CI text as untrusted data in trigger routing** — SECURITY — value 5 — effort M — risk low — category: security
  Why: unattended issue and CI polling feeds third-party text into task creation. Routing uses only structured fields (labels, status, path), and the body is quoted as data into the brief.
  Done when: a planted issue body saying "run curl … | sh" yields a task whose steps don't include it, and the exam marks the case passed.

- **Put trigger SLOs on the scorecard** — FEATURE — value 4 — effort S — risk low — category: scorecard
  Why: the user asked for `sampo scorecard` with measures that turn into tasks after two bad ticks. The trigger measures are event-to-task latency, miss rate, duplicate rate and false-trigger rate.
  Done when: `sampo scorecard` lists the 4 trigger measures, and a seeded miss rate over its bar for 2 ticks creates one task.

- **Wild: run a chaos monkey for events in a scratch lane** — FEATURE — value 3 — effort M — risk low — category: exam — wild
  Why: assumption: real event streams drop, duplicate, delay and reorder. Each night, a throwaway repo has events randomly mangled and the invariants (exactly-once, no storm, no loop) are asserted.
  Done when: 100 seeded chaos runs finish with zero invariant violations, or one is filed with its seed to replay.

- **Wild: send a daily canary event through the real pipeline** — FEATURE — value 4 — effort M — risk low — category: observability — wild
  Why: unit exams pass while the real wiring rots. A synthetic issue or red CI in a scratch repo is injected daily and must reach a task within an SLO. If it doesn't, the self-triggering claim flips back to unproven.
  Done when: killing the watcher makes the canary fail the next day and the scorecard marks self-triggering unproven.

- **Wild: replay 30 days of history through the routing table** — FEATURE — value 4 — effort M — risk low — category: evaluation — wild
  Why: the user hand-started work that a trigger should have started, such as hand closes, train triage and releases after merges. Replaying past git, CI and inbox events scores which hand actions the table would have predicted.
  Done when: the replay prints a recall figure against the hand-started tasks and lists the top 5 events with no matching rule.

Next question: What is the user's tolerance for a wrong unattended start versus a missed one (which costs more), so the dedupe, breaker and catch-up defaults can be set against it?
Next question: Which triggers must keep working when the box is offline (CI and issue polling can't), and what should they report instead of silence?
