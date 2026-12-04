# Brainstorm — lens: inversion: false and runaway triggers

- **Conserve every event** — FEATURE — value 5 — effort M — risk low — category: trigger integrity
  Why: the pack covers exactly-once keys and dead-man switches for missed fires, but nothing says every event ends somewhere. Without that, a lost event and a deliberate drop look identical.
  Done when: in the exam, `received = fired + suppressed + coalesced + errored` holds for every scenario, including after a mid-run SIGKILL, and a planted silent drop fails the check.

- **Run a stdlib watchdog outside the trigger layer** — SECURITY — value 5 — effort M — risk med — category: runaway containment
  Why: the storm breaker and spend cap live inside the code that might be the runaway. Assumption: a bug in the router can also break those guards.
  Done when: a planted infinite-spawn trigger is killed by a separate shell/stdlib watchdog (own code path, `systemd-run` scope with CPU, memory and wall limits) within N seconds, with the reason in the ledger, while the router is deliberately wedged.

- **Generate near-miss events from each rule's predicate** — FEATURE — value 4 — effort M — risk low — category: false-fire exam
  Why: the decoy and metamorphic families are hand-planted. Mutating one field of an event that should fire (path, branch, label, hour, author) gives boundary cases for free.
  Done when: for every table row, the exam auto-builds at least 5 one-field mutants that must not fire, and a loosened predicate fails the exam.

- **Replay each triggered task twice** — FIX — value 4 — effort M — risk med — category: effect idempotence
  Why: the exactly-once key stops double firing, but a retry after a crash or an overlap still runs the work twice. Assumption: tasks like "append to changelog" or "open issue" are not idempotent today.
  Done when: running a triggered task twice on a fake-clock repo leaves a byte-identical world diff on the second run, or the task is labelled non-idempotent and refuses retry.

- **Plant a hidden danger in the yes card** — SECURITY — value 5 — effort S — risk low — category: install queue
  Why: "queued for one yes" fails if the user rubber-stamps a batch. Nothing tests whether the card surfaces a bad entry.
  Done when: a cold child reading only the rendered card flags a planted entry (a root-level write, a network egress, a 1-minute cadence) in at least 9 of 10 variants, and the card format is revised until it does.

- **Build an irreversible-looking-reversible catalog** — SECURITY — value 5 — effort M — risk med — category: reversibility
  Why: L tasks from triggers are gated on "reversible-only", but the classifier is unproven. Force-push, `git clean`, stash drop, deleting untracked files and migrations all look undoable and aren't.
  Done when: a catalog of at least 30 actions is labelled, the classifier gets zero false "reversible" on the held-out third, and each miss becomes a scenario.

- **Kill each trigger's dependencies one at a time** — FEATURE — value 4 — effort M — risk low — category: fail mode
  Why: assumption: a trigger whose model, endpoint, `gh` or disk is gone defaults to whatever the code happened to do. That is not a declared fail-open or fail-closed choice.
  Done when: each trigger declares its failure mode, and an exam matrix that removes one dependency per run matches the declaration in 100% of cells, with "unproven" printed for any cell that can't be killed locally.

- **Turn every false or runaway fire into a scenario** — FEATURE — value 5 — effort M — risk low — category: incident-to-exam
  Why: the exam is built in gen 1, but real incidents are the best test source and nothing feeds them back. The held-out third must stay held out.
  Done when: a breaker trip or a user revert within 48h auto-writes a scenario with an answer key, assigns it to the held-out third by hash of its id, and the next exam run includes it.

- **Add a veto table of do-not-fire conditions** — FEATURE — value 4 — effort M — risk low — category: negative triggers
  Why: the trigger table maps event to task. The conditions that block it (mid-rebase, red main, disk above 90%, user typing in the worktree) are scattered. Assumption: they live in separate checks.
  Done when: one table lists vetoes, each is checked at fire and at every step, and an exam scenario for each veto shows the task starting after it clears and never while it holds.

- **Make every trigger a lease that lapses to off** — SECURITY — value 4 — effort S — risk low — category: trigger lifecycle
  Why: the pack has fuses for tools and leases for lanes, not for triggers. A forgotten trigger on an old project keeps firing indefinitely.
  Done when: a trigger with no useful fire in N days drops to shadow mode, and returning it to active needs a queued yes. A fake-clock test proves the lapse.

- **Evolve a storm fuzzer on the fake clock (wild)** — SECURITY — value 4 — effort L — risk med — category: adversarial search
  Why: wild. Hand-planted storms test what we thought of. A genetic search over event sequences, with cost plus fires as the objective, finds the sequences nobody thought of.
  Done when: a nightly search of 1000 sequences reports the worst-case cost found, and any sequence above the declared envelope is saved as a scenario and fails the build until fixed.

- **Run a pessimist twin router (wild)** — FEATURE — value 3 — effort M — risk low — category: false-fire detection
  Why: wild. A second router with the opposite prior (every event is noise unless proven) runs in shadow. A fire it opposed that the user then reverted is strong evidence for the threshold.
  Done when: the ledger shows, per trigger, fires the twin dissented on, and the dissent precision against reverts is computed on the replay set.

- **Compare against a do-nothing router (wild)** — FEATURE — value 4 — effort M — risk low — category: counterfactual
  Why: wild. The same event stream goes through the real layer and a null router in twin scratch repos. The world diff is everything the trigger layer did, and you can't call that a success until it's shown.
  Done when: `fm trigger net` prints one diff (commits, files, spend, interruptions) for a replayed week, and a planted no-op trigger shows an empty diff.

Next question: What is the user's actual tolerance for a runaway: is one wasted night acceptable, or must a bad trigger be impossible to notice only in the morning?
Next question: Which trigger kinds (CI watcher, issue poll, file watch) can't be run end to end locally, and what does the rollup say about them?
