# Brainstorm — lens: self-modification

Lens: self-modification, applied to capability #2 (exhaustive thinking). The pack's ask is that Sampo cover every angle, falsify and crossbreed instead of stopping at the first plausible answer. The ideas below concern how Sampo tunes its own depth rules from exam and trial data. The earlier list is already heavy on triggers, scout, lean and the decider, so none of these repeat it.

- **Log a depth ledger per task** — FEATURE — value 5 — effort M — risk low — category: observability
  Why: the exam scores readings and approaches against an answer key, but nothing records what depth each real task was given, what it cost, or whether it held. assumption: the Approach section and fm decide already leave a parseable trace.
  Done when: `sampo depth ledger` lists the last 50 closed tasks with tier, readings, approaches, tokens, and whether the close held 7 days later.

- **Fit depth knobs to the ledger, behind a replay gate** — FEATURE — value 5 — effort L — risk med — category: self-tuning
  Why: S/M/L tiering uses fixed thresholds, and the pack's "scale depth to risk" rule has no feedback loop. assumption: the thresholds are constants in code or templates.
  Done when: a proposed threshold change is replayed over the ledger, adopted only if the exam's held-out third does not drop, and it lands as a one-line diff with an undo id.

- **Stop on marginal yield** — FEATURE — value 4 — effort M — risk med — category: depth governor
  Why: the depth governor lens. The brainstorm stops after a fixed number of readings and approaches, not when the next one stops finding new failure modes.
  Done when: a run ends early after K consecutive candidates add no new failure mode, with the stop reason written to the ledger, and an exam kind verifies it.

- **Make each rejected approach carry a kill probe** — FEATURE — value 5 — effort M — risk low — category: straw-man ledger
  Why: the straw-man lens. The Approach section lists alternatives that read alike (the pack's "fake alternatives" failure mode).
  Done when: `sampo task finish` refuses an Approach section with a rejected option lacking a stated kill reason and a command that was actually run.

- **Add a fake-alternative exam family** — FEATURE — value 4 — effort M — risk low — category: exam
  Why: the current kinds (ambiguous, exists, race) only reward finding more options. They never punish padding. assumption: nothing scores option distinctness.
  Done when: scenarios where the planted second approach is the same fix with different wording score zero for it, and the family has a held-out third.

- **Track a per-tier depth-regret rate** — FEATURE — value 4 — effort M — risk low — category: calibration
  Why: this answers the earlier question of whether an S task pays an L task's cost. Regret means depth was too low (a later FIX hit the same area) or too high (tokens above the tier median with no new finding).
  Done when: the scorecard prints both regret rates per tier, and a tier above its bar for two ticks files a tuning task.

- **Treat the depth rules as a versioned overlay with probation** — CLEAN — value 4 — effort M — risk med — category: self-edit safety
  Why: standing rules say every steer gets an automatic check, and no self-edit machinery for depth rules is shown. assumption: depth text lives in templates and rules files.
  Done when: a depth-rule edit loads as an overlay, runs probation on N tasks, and auto-reverts if exam or yield drops.

- **Freeze the exam and its answer key from the tuner** — SECURITY — value 5 — effort S — risk low — category: Goodhart guard
  Why: if the depth tuner can write to the key, it can raise its own score. This extends the earlier hash-pin and separate-author ideas to this tuner specifically.
  Done when: a lane that edits the key or the tuner's metric files fails the gate, and a test attempts the edit.

- **Let the first-instinct baseline measure rigged races** — FEATURE — value 4 — effort M — risk low — category: race integrity
  Why: the inversion lens. A race can be a ritual if the first-instinct fix always wins.
  Done when: each race records whether the winner equals the initial guess, and a win-rate above a bar over 20 races files a task to diversify candidate generation.

- **Wild: breed the depth prompt like a population** — FEATURE — value 4 — effort L — risk med — category: evolution
  Why: wild. Crossbreed several versions of the depth prompt, and keep the lineage whose edits score best on the held-out exam per token. assumption: exam runs are cheap enough on Haiku.
  Done when: a nightly run produces a challenger prompt, runs it against the champion on the exam, and prints a verdict.

- **Wild: run a falsifier twin that attacks each chosen approach** — FEATURE — value 4 — effort L — risk med — category: adversarial
  Why: wild. A separate cold child gets only the chosen approach and tries to name the failure the author missed; its hit rate against later outcomes tunes how often it runs.
  Done when: the twin's objections are logged with a "was it right?" label at close, and its precision appears on the scorecard.

- **Wild: replay a past miss under a deeper policy** — FEATURE — value 3 — effort M — risk low — category: counterfactual
  Why: wild. For each closed FIX that came from a shallow first answer, re-run the original request under a proposed depth policy and check that it would have found the real cause.
  Done when: a proposed policy reports "would have caught N of M past misses" at a stated token cost.

- **Show the stop reason in the close receipt** — FEATURE — value 3 — effort S — risk low — category: legibility
  Why: the user sees "thought exhaustively" with no way to tell depth from ritual. assumption: the close receipt can take one more line.
  Done when: each close prints "stopped: no new failure mode after 3 candidates (4 readings, 3 approaches, 2.1k tokens)".

Next question: How often did a deeper pass, in past tasks, change the approach that was finally chosen, and is that record kept anywhere?
Next question: What is the smallest depth policy the exam cannot tell apart from the current one?
