# Brainstorm — lens: reliability

- **Supervise each long-lived part with a restart strategy** — FEATURE — value 4 — effort M — risk med — category: process supervision
  Why: the drive, watchers, lanes and Board run as separate long-lived processes, and recovery is a one-off `sampo recover`. A crashing child can restart-loop the drive or die silently. Assumption: each process can be restarted independently. Give each child an intensity limit (N restarts per window) that escalates to a named degraded mode.
  Done when: killing the Board 5 times in 60 s leaves the drive running and `sampo healthz` marks the Board degraded.

- **Compare-and-swap every merge-train ref move** — FIX — value 4 — effort S — risk low — category: concurrency
  Why: lanes and the train both advance shared refs. A plain update can silently overwrite a concurrent advance. `git update-ref <new> <old>` fails loudly when the expected old value is stale.
  Done when: a test with two writers advancing the train yields one success and one clean retry, and no commit is lost.

- **Gate new session launches on kernel pressure stall** — FEATURE — value 3 — effort S — risk low — category: admission control
  Why: fixed SESSION_K and wave caps can't see memory or IO stall. Assumption: the box is Linux, where `/proc/pressure/{cpu,memory,io}` reports stall directly.
  Done when: with a synthetic memory hog, no session starts while memory `some avg10` is above 20, and one starts within 30 s after it drops.

- **Flap-damp every dependency breaker with hysteresis** — FIX — value 3 — effort S — risk low — category: circuit breaking
  Why: breakers around providers, GitHub and Ollama can toggle on each failed probe. The global-outage pause would then start and stop the drive repeatedly. Require 3 failures to open and 3 successes to close.
  Done when: a replayed flapping trace (fail, ok, fail, ok, …) keeps the breaker open and the drive's start/stop count stays at one.

- **Make every entry point crash-only, and lint for shutdown-only cleanup** — CLEAN — value 4 — effort M — risk med — category: crash safety
  Why: several pack ideas assume graceful stops, but anything cleaned only on SIGTERM is lost on kill, OOM or power cut. Startup should reap stale locks, refs and half-written files itself, so SIGKILL is the normal path.
  Done when: CI SIGKILLs each entry point mid-task, the next start completes with no manual step, and a lint fails any cleanup that exists only in the exit path.

- **Restart in dependency order after a reboot** — FEATURE — value 3 — effort S — risk low — category: recovery order
  Why: `sampo recover` starts everything at once. The ledger must be readable before watchers start, and watchers before the drive. Assumption: the dependency order is small and fixed, so a short DAG with one readiness probe per node is enough.
  Done when: after a simulated reboot the ledger probe passes before any watcher starts, and a failing probe stops only its dependents.

- **Give the Board a read-your-writes token** — FEATURE — value 3 — effort S — risk low — category: consistency
  Why: the Board projects the ledger, so it can show pre-action state right after a user action lands. Each command returns a ledger sequence, and the Board waits for the projection to reach it or shows "catching up".
  Done when: with a deliberately slowed projector, an action followed by an immediate Board read never shows the pre-action state.

- **Build a wait-for graph across lanes, locks and the train** — FEATURE — value 3 — effort M — risk med — category: deadlock detection
  Why: lanes wait on locks, and the train waits on lanes. Today a cycle shows only as a stall. Build the edges from lock owners and lane dependencies, and break a cycle by aborting the youngest waiter.
  Done when: a scripted two-lane cycle resolves within 60 s, with one lane restarted and one event naming both lanes.

- **Replicate the ledger as an append-only CRDT across the user's machines** — FEATURE — value 2 — effort L — risk med — category: replication
  Why: the pack has a git-ref heartbeat and quorum reads, but writes still depend on one machine's copy. Assumption: the user runs more than one machine (the JARVIS box is one). An append-only set of op-ids merges without conflicts.
  Done when: two machines append concurrently while offline, reconnect, and converge to identical ledger hashes.

- **Attribute every caught fault to the safety net that caught it** — FEATURE — value 3 — effort S — risk low — category: safety-net accounting
  Why: many guards exist, but nothing says which one actually stopped a failure, so dead weight can't be found. Log the catching mechanism on every caught fault and report catches per guard per month.
  Done when: each guard shows a catch count on the scorecard, and a guard with zero catches over 30 days is listed as a retirement candidate.

- **Wild: Antibodies — a recurring failure earns a precondition check** — FEATURE — value 3 — effort M — risk med — category: learned immunity
  Why: when the same failure signature is auto-remediated twice, Sampo writes a narrow precondition that runs before the step and blocks it before it can fail again. Unlike a hand-written rule table, the immunity comes from exposure. Assumption: failure signatures repeat often enough to be worth learning.
  Done when: a replayed repeat of a known signature is stopped by its precondition before the step launches, and the stop cites the earlier incident.

- **Wild: Duty-cycle the drive by error rate, not only by budget** — FEATURE — value 3 — effort S — risk low — category: graceful degradation
  Why: failures come in bursts, and a hard stop forfeits learning. Above a rolling failure threshold the drive drops to a duty cycle (say one tick in four) instead of halting, and it returns to full rate after a run of clean ticks.
  Done when: at an injected 50% failure rate the duty cycle falls to 25% in the log, and it returns to 100% after 20 clean ticks.

- **Wild: Dead-reckon the Board through a dropped feed** — FEATURE — value 2 — effort S — risk low — category: UI resilience
  Why: when the live feed drops, the Board freezes and looks healthy. Extrapolate state from the last events, and mark every extrapolated value as estimated and its age.
  Done when: with the feed cut for 60 s, the Board shows estimated values with an age label, and none appear as live.

Next question: Which fixed caps (SESSION_K, wave size, breaker thresholds) were measured and which were guessed, and what would the box's own pressure and latency data say if the guesses were replaced?
Next question: Which failure classes would the user actually notice in the morning card, and do the reliability mechanisms above report those first?
