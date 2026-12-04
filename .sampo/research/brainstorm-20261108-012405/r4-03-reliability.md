# Brainstorm — lens: reliability

- **Probe the model id and limit before launching a wave** — FIX — value 4 — effort S — risk low — category: session runner
  Why: Kalevala launches waves of K=4 headless sessions, and a retired model id or an active usage limit makes all four fail identically. Two failures put the tower on hold, and the tower is blamed for an infrastructure fault. Recent commits already "hold after two failures" and "book timeouts at the cap". Nothing in the pack shows a one-token canary before a wave, or a successor-model mapping.
  Done when: with a fake `claude` that rejects the configured model id, the round launches zero full sessions, records `hold-reason: model-gone`, falls back to the mapped successor, and the tower's failure count stays at 0.

- **Resume after a limit with one probe, then a jittered fan-out** — FIX — value 4 — effort S — risk low — category: session runner
  Why: the user steered "wait out real usage limits and resume where stopped". When the limit lifts, K sessions and the lanes all wake in the same second and can re-trip it. Assumption: the limit counts burst rate as well as total spend.
  Done when: a fake clock test shows one probe session first, then the remaining launches spread over a configurable window, and a re-trip after the probe does not charge any tower a hold strike.

- **Key flake verdicts by tree hash in the merge-train gate** — FEATURE — value 5 — effort M — risk med — category: merge train
  Why: the pack shows "load-time flake" dropped tasks (`test_check_paths`, T-3436) and a lane held out of the train by a red that was green on HEAD. A red on the same tree hash that was green once is a flake, not a bug. The gate could rerun on an identical hash, quarantine the test, and file one owner task with the divergence evidence.
  Done when: the same tree hash giving pass and fail in a fixture auto-classifies the test as flaky, the train proceeds on a confirmed rerun pass, and exactly one task is filed.

- **Score recovery with RTO and RPO measures** — FEATURE — value 4 — effort M — risk low — category: scorecard
  Why: the pack talks about crashes, compactions and the hourly tick but has no number for how long a tower takes to resume or how much spend is lost per crash. `sampo scorecard` already computes model-free measures.
  Done when: killing a fixture drive mid-step makes the scorecard print minutes to first useful action (RTO) and dollars spent without a durable filing (RPO), and a regression past its bar raises a task after two ticks.

- **Run every mutating verb twice in a fixture** — CLEAN — value 4 — effort M — risk low — category: idempotence
  Why: the hand-close left 22 "unmerged" lanes, and the late-landing skills and shims suggest verbs that half-apply on re-entry. A generic double-run test exercises every verb's re-entry path, instead of fixing one verb per incident.
  Done when: a test enumerates all mutating verbs from the CLI table, runs each twice on a copy of state, and fails if the second run changes state or errors. Verbs that cannot be run twice are listed in an explicit allowlist with a reason.

- **Define named degraded modes as one state machine** — FEATURE — value 4 — effort M — risk med — category: graceful degradation
  Why: the pack holds pieces for no `claude`, no Ollama, a starved box, a slow Ward and a usage limit. Each degrades on its own, and the user can't ask which mode they're in. A single machine (full → no children → Ward only → read-only) with logged transitions would make each mode testable.
  Done when: `sampo mode` prints the current mode and the fault that caused it, the fault-injection suite drives each transition, and the Ward still refuses in every mode.

- **Verify memory and steer references against the live tree** — FIX — value 3 — effort S — risk low — category: memory
  Why: the memory contract says recalled memories can name files or flags that no longer exist. The rename (Foreman to Sampo) and the folder moves make this likely. Assumption: the memory store has no existence check today.
  Done when: a nightly pass finds each path, verb or flag named in memory files and steers, marks the dead ones stale, and `sampo doctor` lists them. A renamed-then-deleted fixture is flagged.

- **Escalate a failing step through different inputs before holding** — FEATURE — value 4 — effort M — risk med — category: session runner
  Why: today a tower is held after two failures of the same step. A ladder (retry as-is, then a trimmed input, then another model, then diagnose-only with no edits) uses the "no idea is killed" steer, and each rung records what changed.
  Done when: a fixture step that always fails on the full input and succeeds on the trimmed one finishes without a hold, and the log shows which rung worked.

- **Wild: run N-modular redundancy on the Seed writer** — FEATURE — value 3 — effort M — risk med — category: planning
  Why: assumption: a wrong gen-1 Seed is the costliest single step, because every Mission inherits it. Two cheap sessions on different models write the Seed. The tower proceeds only on the agreed clauses and files the disagreements as questions.
  Done when: two divergent fixture Seeds produce a diff list of disagreements and the tower proceeds only on the shared clauses.

- **Wild: show an unattended streak as a flame that can go out** — FEATURE — value 3 — effort S — risk low — category: delight
  Why: the user's asks are mostly "I had to do X by hand" (restart the server, close lanes, push). The streak counts days since the last hand intervention, and each reset names its cause. It turns the hand-intervention data into something the user wants to keep alive.
  Done when: the Board and the statusline show the streak, a logged hand close resets it with a cause, and the cause counts feed the toil ranking.

- **Wild: let a tower file the post-mortem of its own held state** — FEATURE — value 3 — effort M — risk low — category: recovery
  Why: held towers currently wait on a person. A tool-less child reads the hold record and the last step's input, and writes the likeliest cause and a ranked list of three unblocking actions into the hold file.
  Done when: a held fixture tower gets a post-mortem file naming a cause and three actions, with no tools used and cost below a set cap.

- **Wild: freeze a rollback point when nobody is watching** — FEATURE — value 4 — effort M — risk med — category: recovery
  Why: the user asked for auto-update and unattended climbs together. Before either runs while the user has been idle for a set period, Sampo snapshots the install and tower state under a label. If the next three ticks fail, the snapshot is restored and a "what happened" card is queued.
  Done when: a failing fixture update restores the prior snapshot without input and the card is present on the next session start.

Next question: which of the failures in the last month were infrastructure faults wrongly charged to a tower or task, and does any ledger tell them apart?
Next question: what is the longest stretch the drive has run with no hand intervention, and which cause ended it?
