# Brainstorm — lens: self-modification

- **Log a depth ledger per task** — FEATURE — value 5 — effort S — risk low — category: self-tuning data
  Why: The knobs for depth (readings, approaches, probes) have no per-task record, so nothing can be tuned. Earlier ideas mention a ledger but not its schema. Fields: tier, readings count, approaches count, kill probes run, stop reason, first-instinct choice vs final choice, later reopen or FIX linkage.
  Done when: closing any M/L task appends one ledger row with all those fields, and a test fails if a field is missing.

- **Fit depth knobs to the ledger behind a replay gate** — FEATURE — value 5 — effort M — risk med — category: self-tuning
  Why: Depth thresholds per tier (S/M/L) are hand-set constants. Assumption: the 27 exam scenarios plus closed-task history give enough signal. The tuner proposes new constants only from train data, then replays closed tasks at old versus new depth, and adopts the new constants only if the changed-answer rate and reopen rate don't worsen.
  Done when: `sampo depth tune` prints a proposed constants diff with replay numbers, and refuses to write it if the held-out exam score drops.

- **Freeze the exam and answer key from the tuner** — SECURITY — value 5 — effort S — risk low — category: Goodhart fence
  Why: The standing rule says weakness-finding must use signals Sampo didn't author. A tuner that can write the depth prompt and the exam key can game its own score. Hash-pin the 27 scenarios and the key; the tuner process gets a read-only mount and a write attempt fails loudly.
  Done when: a test where the tuner tries to edit a scenario file fails, and `sampo doctor` reports the pin hash.

- **Treat depth rules as a versioned overlay with probation** — FEATURE — value 4 — effort M — risk med — category: safe rollout
  Why: Self-edits to depth rules should not touch the base prompt directly. Put them in an overlay file with a version, a probation period (N closed tasks), and one-command revert. The overlay is dropped if first-time-pass rate falls over probation.
  Done when: an overlay edit appears in `sampo depth log` with a version id, and `sampo depth revert <id>` restores the prior behaviour byte-for-byte.

- **Track a per-tier depth-regret rate in both directions** — FEATURE — value 4 — effort M — risk low — category: measurement
  Why: The user's rule says an S task must not pay an L task's cost. Regret has two sides: under-thinking (a later FIX traces to a missed angle) and over-thinking (tokens spent with no changed answer). Tuning only on one side drifts to extremes.
  Done when: the scorecard shows under- and over-thinking rates per tier, and a planted trap scenario moves each one.

- **Add a fake-alternative exam family to feed the tuner** — FEATURE — value 4 — effort M — risk low — category: exam
  Why: Self-modification toward more approaches tends to reward padded lists. Scenarios where one approach is a rename of another punish a tuner that inflates counts. Assumption: a text-overlap check plus a cold read can label them.
  Done when: a depth policy that pads its list scores worse than one that doesn't on those scenarios, held-out share included.

- **Cap edit pace and revert on regret** — FEATURE — value 3 — effort S — risk low — category: churn control
  Why: Without a cap, the tuner oscillates between depths. One depth-rule edit per N closed tasks, and two reverts in a row freezes the tuner until the user looks.
  Done when: a simulated oscillating tuner is stopped after two reverts and a note is filed.

- **Backtest depth policies on closed FIX tasks** — FEATURE — value 5 — effort L — risk med — category: replay
  Why: The strongest evidence of a missed angle is a later FIX that reopened a task. Replay the brief of each closed task under candidate policies and score whether the missed angle shows up in the readings, using a different-model cold judge.
  Done when: `sampo depth backtest` reports recall of the known missed angle per policy across at least 20 closed FIX-linked tasks.

- **Wild: Run a placebo depth arm to price the ritual** — FEATURE — value 4 — effort M — risk low — category: honest measurement — wild
  Why: assumption: some of the gain from exhaustive thinking is just writing more. A placebo arm pads the same length of irrelevant-but-plausible structure. If the real arm doesn't beat it, the tuner drops that step.
  Done when: the exam reports real vs placebo vs zero-depth and a step that doesn't beat placebo is flagged.

- **Wild: Breed depth prompts as a population on idle hardware** — FEATURE — value 3 — effort L — risk med — category: evolution — wild
  Why: A handful of prompt variants crossed and mutated, scored on train scenarios only, with the winner re-scored once on held-out. Assumption: idle GPU or cheap model hours exist (the pack suggests they do).
  Done when: a nightly run produces a ranked variant table and promotes none unless held-out improves by a stated margin.

- **Wild: A falsifier twin that attacks the tuner's own edit** — SECURITY — value 4 — effort M — risk low — category: self-review — wild
  Why: The open question of who judges edits to the self-edit machinery. A tool-less child on a different model reads only the diff of a proposed depth edit and must produce a concrete scenario where it makes things worse; a survived counterexample blocks the edit.
  Done when: a seeded harmful edit gets blocked by a counterexample in a test, and the counterexample is saved as a new train scenario.

- **Wild: A graveyard of rejected depth edits with resurrection conditions** — FEATURE — value 3 — effort S — risk low — category: memory — wild
  Why: Reverted edits get proposed again after a few weeks. Store each with its failure evidence and a condition (e.g. "model changed", "tier S tasks > X%") under which it may return; near-duplicates are refused until then.
  Done when: re-proposing a reverted edit is rejected with a link to its entry, unless its condition is now met.

- **Show the stop reason and knob version in the close receipt** — FEATURE — value 3 — effort S — risk low — category: legibility
  Why: A self-tuned depth is only trustworthy if the user can see which version thought about their task and why it stopped. One line at close.
  Done when: every M/L close receipt includes the overlay version and stop reason.

Next question: Do enough closed tasks carry a traceable "missed angle" label today to train or even validate a depth tuner, or must the labelling be built first?
Next question: Does a tuner that only ever sees its own model's outputs inherit that model's blind spots, and what independent signal would catch it?
