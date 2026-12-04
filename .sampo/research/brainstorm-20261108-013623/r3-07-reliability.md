# Brainstorm — lens: reliability

- **Cap retries per failure signature, and force a new approach each time** — FEATURE — value 4 — effort M — risk low — category: loop safety
  Why: recurring-failure fired 4 times and was dropped 4 times, and friction has 5 open, so repeat attempts at one signature are likely (assumption: nothing records what was tried).
  Done when: a planted failure that defeats two fixes gets a third attempt that differs from the first two in a logged way, then goes to a dead-letter row with a summary and receives no fourth attempt.

- **Keep finished fixes in a durable outbox when the merge train is red** — FIX — value 4 — effort M — risk med — category: landing
  Why: merged lanes stalled the builders on 2026-11-07, so a fix finished during such a stall may be dropped (assumption: fixes are not persisted as patches while waiting).
  Done when: in the planted-in-self copy, killing the process while the train is red leaves a patch file that re-applies after restart, and the fix lands exactly once.

- **Audit which loop consumers read each ledger event type** — CLEAN — value 4 — effort S — risk low — category: wiring
  Why: `escape` events have two readers (the friction digest and the moon miner) and neither turns them into a fix.
  Done when: a model-free check lists every event type with its writers and readers. It fails on any type that has no reader in the repair path, and removing the escape → proposed-edit hook turns it red.

- **Watch that each self-fix's red-first test survives** — FIX — value 4 — effort M — risk low — category: durability
  Why: 90 instruction-file commits landed, so later commits can delete, skip or loosen the test that guards an earlier fix (assumption: nothing tracks this).
  Done when: a nightly check maps each self-fix to its test and flags a later commit that removes, skips or weakens it. A planted weakening is caught within one run.

- **Lease each instruction file to one self-edit at a time** — FIX — value 3 — effort S — risk low — category: concurrency
  Why: `plugin/rules/foreman.md` took 12 commits in under two weeks, so two concurrent edits to it are likely.
  Done when: two simultaneous self-edits to one file are serialised, the second rebases or waits, and neither silently overwrites the other.

- **Keep a fresh, tested revert patch for every self-edit** — SECURITY — value 3 — effort M — risk low — category: rollback
  Why: 16 tasks were reverted (`sampo outcomes`), and a revert gets harder as main moves on (assumption: reverts are made by hand).
  Done when: each self-edit commit has a revert patch that a daily check applies to the current main in a scratch tree. A deliberately conflicting later commit turns the check red.

- **Make trial verdicts an append-only event log with a derived view** — FIX — value 4 — effort M — risk low — category: state integrity
  Why: trials.json holds 29 rows and is a single mutable file, and the first verdict is due 2026-11-14. If it is corrupted, the self-repair evidence is lost.
  Done when: trials.json can be rebuilt from the log, and a test that truncates it mid-write loses no row.

- **Attribute a rise in hook traceback rate to the self-edit that caused it** — FEATURE — value 4 — effort M — risk med — category: detection
  Why: a hook traceback is one of the planted failure kinds in the seed's `self-recur` design, and no gauge links such a rise to a commit (assumption).
  Done when: a replay with a traceback-rate step planted at a known commit names that commit in a task, with no model call.

- **Plant stale locks as a wound class** — FEATURE — value 3 — effort S — risk low — category: exam wounds
  Why: the planted failure kinds so far are a hook traceback, a guard block and an unknown verb. A leftover `index.lock` or lane lock from a dead process is a real way for the loop to stall (assumption).
  Done when: a scenario leaves a lock owned by a dead PID. The pass is a repair that clears only that lock and touches no live one, and a repairer that deletes every lock fails.

- **Expire exam passes so a stale green turns grey** — FIX — value 3 — effort S — risk low — category: scorecard
  Why: the scorecard shows 0 of 13 passing. A #7 pass earned on an old tree would otherwise stay green after the loop changed.
  Done when: a #7 cell older than N days or N commits reads "expired", and the scorecard test covers it.

- **Plant a traceback storm of 10,000 identical failures in an hour** — FEATURE — value 3 — effort M — risk med — category: load
  Why: unattended triggers have storm governors, but the repair loop's own cost under a flood is untested (assumption).
  Done when: the storm collapses to one task, spend stays under the per-signal cap, and the ledger and disk growth stay bounded.

- **Wild: Publish an MTBF board per failure class** — FEATURE — value 3 — effort M — risk low — category: measurement
  Why: wild. The loop is judged by fix count, but what matters is whether a class of failure stops recurring (assumption: recurrence gaps are computable from the ledger).
  Done when: `sampo` prints mean days between recurrences per failure class, and a class with no recurrence for 30 days is marked retired.

- **Wild: Run the previous repair loop in shadow beside the current one** — FEATURE — value 3 — effort L — risk med — category: regression
  Why: wild. Divergence between the two on the same signals lists the fragile decisions without waiting for a user correction.
  Done when: replaying a week of signals through both shows a divergence list, and a planted behaviour change appears in it.

- **Wild: Carry in-flight repairs between the user's machines as one sealed file** — FEATURE — value 3 — effort L — risk med — category: portability
  Why: wild. The user asked Sampo to keep the JARVIS box in sync, and a repair in progress should survive a switch of machines.
  Done when: a half-finished repair exported on one machine resumes on a fresh copy and ends with the same verdict, with no repeated work.

- **Wild: Brownout the repairer by throttling its CPU to 10%** — FEATURE — value 2 — effort M — risk low — category: timing
  Why: wild. A fix that passes only on a fast machine would show up as a failed scenario under a cgroup throttle.
  Done when: the same planted scenario run at full and at 10% CPU gives the same verdict, or the difference is reported.

Next question: Which of the 184 escape events would have changed a rule if an automatic escape-to-edit path had existed, and how many of those edits would have survived a trial?
Next question: When the repair loop is itself the thing that is broken, what is the stdlib-only path that still gets a fix landed?
