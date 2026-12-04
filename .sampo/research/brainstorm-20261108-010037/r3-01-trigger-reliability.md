# Brainstorm — lens: trigger reliability

- **Move trigger state off volatile paths** — FIX — value 4 — effort S — risk low — category: durability
  Why: assumption: the child's working dir is `/run/user/1000/fm-children-1000`, a tmpfs that vanishes at logout or reboot. If cursors, dedupe keys or queue entries share that kind of location, a reboot silently resets "what I've already seen".
  Done when: a scenario kills the user manager and reboots a fake home, and every trigger resumes from its persisted cursor with zero refires and zero lost events. A static check fails if any trigger-state path resolves under `/run` or `/tmp`.

- **Reconcile level-triggered under edge-triggered watchers** — FEATURE — value 4 — effort M — risk low — category: file triggers
  Why: `fm orders --on-change` is sha1-based, but an inotify queue overflow, an editor's atomic-rename save, or a network mount can drop events. assumption: no periodic full diff exists.
  Done when: in an exam that floods 50k file events and drops the watcher's queue, the next reconcile pass fires exactly the changed-file triggers once each. The overflow is logged as a labelled "reconciled" fire.

- **Quarantine poison events in a dead-letter queue** — FEATURE — value 4 — effort M — risk low — category: event handling
  Why: the pack's circuit breaker works per trigger. One malformed issue or CI payload that crashes the handler would retry forever or trip the whole trigger. Isolating the event keeps the trigger alive.
  Done when: a planted crashing payload fires its handler at most 3 times, lands in the DLQ with a minimal reproducer file, and later healthy events on the same trigger still fire.

- **Reap stale locks by owner identity** — FIX — value 3 — effort S — risk low — category: concurrency
  Why: `fm night` uses flock and `fm run` inhibits. A hung process holding a lock, or a recycled PID, can block every future night without any error.
  Done when: a scenario holds the lock with a SIGSTOPped process, and the next trigger fire reports "lock held by hung pid X for N min", reclaims it only after owner pid plus start-time verification, and logs the reclaim.

- **Add a hung-versus-dead watchdog to resident watchers** — FEATURE — value 3 — effort M — risk low — category: liveness
  Why: the pack's dead-man switch catches missed fires. A watcher that is alive but wedged, say on a blocked `gh` call, passes a pid check. `fm serve` and the planned live watcher need a heartbeat the process itself must keep up.
  Done when: a fake-clock test wedges a watcher's poll loop, and the supervisor restarts it within the watchdog interval with a "wedged, not dead" label. A healthy watcher is never restarted.

- **Poll GitHub with ETags, jitter and token-expiry forecast** — FEATURE — value 4 — effort M — risk low — category: CI/issue watcher
  Why: the missing "unattended issue/CI polling" is the gap. Naive polling hits rate limits and 401s and returns empty, which looks the same as "nothing happened".
  Done when: against a recorded `gh` cassette, a 304 costs no quota, a 429 produces backoff with jitter, and a 401 raises "can't read" rather than "no events". A token expiring within 7 days appears in the morning card.

- **Run a pairwise fault-injection matrix against every trigger kind** — FEATURE — value 4 — effort M — risk low — category: exam
  Why: the exam spec wants trigger scenarios, but one fault at a time misses interactions. The matrix crosses faults (net down, disk full, git index.lock, clock jump, 502) with trigger kinds (schedule, file, watcher, install) using a pairwise covering array, which keeps the count small.
  Done when: the generated matrix has fewer than 60 cells covering every fault pair. Each cell asserts "fired once, or refused loudly", with no silent skip. Cells that can't be simulated are labelled unproven.

- **Ack unattended results with an escalating notification** — FEATURE — value 4 — effort M — risk low — category: delivery
  Why: a trigger that fired correctly but whose result the user never saw is a reliability failure from the user's side. The pack covers morning cards but not delivery acknowledgement.
  Done when: a result with a failed or unproven outcome stays flagged "unacked" and re-surfaces on the next session start and `fm status`, until it is acked or aged out. The exam shows an unread item reappearing across 3 simulated sessions.

- **Derive timeouts from each trigger's measured latency** — PERFORMANCE — value 3 — effort S — risk low — category: timeouts
  Why: fixed timeouts either kill slow-but-healthy runs or let hung runs eat the night budget. assumption: current timeouts are constants.
  Done when: each trigger stores a rolling p99 runtime, and its kill timeout is set to p99 times a margin, with a graceful TERM before KILL. A planted 10x-slow run is killed while a 1.5x-slow run completes.

- **wild — Run a 30-line witness scheduler beside the real one** — FEATURE — value 3 — effort S — risk low — category: redundancy
  Why: assumption: nothing independent cross-checks the main trigger layer. A deliberately dumb second implementation (bash plus `date`) records "I think these should have fired", and disagreements with the real fire log become findings. It catches shared-bug failures that a fake-clock test written by the same author cannot.
  Done when: a planted missed fire in the main layer is flagged by the witness within one cycle, and a clean week shows zero disagreements.

- **wild — Fire a chaos reboot at random mid-run in a scratch lane** — FEATURE — value 3 — effort M — risk low — category: crash safety
  Why: assumption: crash safety is argued, not exercised. A scratch lane SIGKILLs a triggered task at a random step. The check is that the retry resumes or restarts cleanly, with no double commit and no orphan worktree.
  Done when: 200 random-kill runs end with zero duplicate side effects and zero leaked lock files. Any failure saves its kill step as a reproducer.

- **wild — Keep a trigger-reliability ledger the user can scrub like a flight recorder** — FEATURE — value 2 — effort L — risk low — category: observability
  Why: the Board can already show state. A timeline of every fire, skip, retry and reconcile, with the reason attached, lets the user answer "why did nothing happen Tuesday?" by scrubbing instead of reading logs.
  Done when: picking any date shows each configured trigger with its fired, skipped (with reason) or missed status. A planted missed fire is visibly red.

Next question: What is the user's tolerance for a missed trigger versus a duplicate one? Duplicates cost tokens, misses cost trust, and the right exactly-once-versus-at-least-once default depends on that.
Next question: Which trigger sources run on a machine that is often asleep or offline, and what does catch-up have to promise there?
