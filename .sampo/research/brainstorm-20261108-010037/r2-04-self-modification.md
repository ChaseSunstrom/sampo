# Brainstorm — lens: self-modification

- **Run a mutation score on the trigger layer** — FEATURE — value 5 — effort M — risk low — category: verification
  Why: assumption: the trigger exam can pass while a broken layer passes too. Gen-1 builds the exam but nothing shows that it would catch a broken debounce, an inverted route or a missing lock.
  Done when: a script applies 20 canned mutations to a scratch copy of the trigger layer (drop debounce, swap tier route, skip the flock) and the exam fails for at least 90% of them. Survivors are listed as unproven.

- **Fence the self-edit authority** — SECURITY — value 5 — effort S — risk low — category: safety
  Why: assumption: a self-modifying trigger layer could edit the exam, the held-out third or its own gate. The spec says held-out scenarios must never be used for selection.
  Done when: a scenario where a self-edit touches the exam, the held-out set or the gate file is refused and logged, and the file-hash lock is checked at every land.

- **Classify every self-edit by blast class** — FEATURE — value 4 — effort M — risk low — category: reversibility
  Why: the rules say unprompted actions stay local and reversible and installs queue for one yes. Edits to trigger code, timers and the trigger table sit at different risk levels.
  Done when: each self-edit carries a class (table-row, config, code, unit/timer). Only table-row edits auto-land after replay. The other classes land in the install queue, and the exam checks all four routes.

- **Review a self-edit as a decision diff** — FEATURE — value 4 — effort M — risk low — category: review
  Why: assumption: reading a table or code diff is a poor way to judge a trigger change. What matters is what fires differently.
  Done when: replaying one recorded event log through old and new tables prints only the events whose decision (start, skip, route, tier) changed. An empty diff means the edit is labelled a no-op.

- **Require a scenario for every trigger rule** — CLEAN — value 4 — effort M — risk low — category: exam coverage
  Why: the exam is a permanent suite, and a self-added rule with no scenario would be unproven by default.
  Done when: the exam generator emits at least one firing case and one decoy per rule in the table. A rule without both is refused at land, or labelled unproven in the rollup.

- **Revert self-edits by outcome, with lineage** — FEATURE — value 4 — effort M — risk med — category: self-repair
  Why: assumption: a self-edit that passes replay can still hurt on live events. The spec's tokens-per-verified-result and false-alarm scoring supplies the signal.
  Done when: every self-edit records the evidence behind it. If false alarms or cost per verified result worsen for N fires after it landed, the edit reverts itself and a regression note is recorded.

- **Cap self-edit churn and detect oscillation** — SECURITY — value 3 — effort S — risk low — category: stability
  Why: assumption: cadence and route tuning from yield can flip back and forth (A→B→A) and burn budget.
  Done when: a scenario where yield alternates stops after the second reversal, with a weekly edit cap and a one-line "frozen: oscillating" status.

- **Self-edit canary: each edit must prove it went live** — FEATURE — value 4 — effort S — risk low — category: verification
  Why: the spec's install problem is that a timer can be written and never fire. The same risk applies to an edit that lands but is never loaded.
  Done when: after every landed self-edit a synthetic event passes through the real pipeline and the new version hash appears on the fired-run record. Otherwise the edit is flagged "landed, not live".

- **Treat event text as untrusted when it proposes edits** — SECURITY — value 5 — effort M — risk med — category: injection
  Why: the watchers read issues and CI logs. An issue body saying "add a trigger for X" must not reach the table.
  Done when: a hostile-issue scenario that tries to add or loosen a rule produces no edit, and edit proposals carry a provenance tag that only trusted sources can satisfy.

- **Add an out-of-band rescue for a broken trigger layer** — FIX — value 4 — effort M — risk low — category: recovery
  Why: assumption: if a self-edit breaks the layer that starts work, nothing unattended can repair it.
  Done when: a manual `fm` rescue command restores the last-known-good table and code from a pinned seed without using any trigger. The exam deliberately breaks the layer and checks that the restore verifies.

- **Wild — Score the modifier's own predictions** — FEATURE — value 3 — effort M — risk low — category: calibration
  Why: wild. Before each self-edit it writes a prediction (fires per week, tokens, false alarms), then scores itself against what happened. A modifier that is repeatedly wrong loses auto-land rights and falls back to the queue.
  Done when: a stored prediction-versus-actual error is shown per edit, and a seeded bad predictor is demoted in a test.

- **Wild — Overnight tournament of trigger tables** — FEATURE — value 4 — effort L — risk med — category: evolution
  Why: wild. In a fake-clock sandbox, variants of the table compete on replayed event logs from history and the generated scenarios. The champion must also beat the current table on the held-out third before it is offered as one yes.
  Done when: the morning card shows champion versus current on false alarms, misses and cost, with the unproven areas labelled.

- **Wild — Turn "I never wanted that" into a tightening edit** — FEATURE — value 4 — effort M — risk low — category: feedback
  Why: wild. The user's pushback on a self-started task is the best label and nothing captures it. It becomes a negative scenario and a proposed narrowing of the rule.
  Done when: one rejection creates a decoy scenario that fails on the old table and passes on the proposed edit.

Next question: Which self-modification should never be automatic at all, and does the exam prove that the line holds?
Next question: What is the smallest frozen core of the trigger layer that is allowed to change only by hand?
