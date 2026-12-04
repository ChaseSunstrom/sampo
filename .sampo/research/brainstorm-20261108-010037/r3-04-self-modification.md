# Brainstorm — lens: self-modification

- **Burn held-out scenarios after one grading** — FEATURE — value 4 — effort M — risk low — category: exam
  Why: the pack says a third of scenarios grade a capability "done", but a scenario reused across generations leaks through self-edits that were tuned against its pass/fail. Assumption: scenarios are built from seeds, so siblings are cheap.
  Done when: a held-out scenario grades a capability once; the next grading uses a sibling built from a sealed seed that no Mission or self-edit lane can read, and `exam.jsonl` shows zero repeated held-out ids.

- **Compile every real misfire into a scenario** — FEATURE — value 4 — effort M — risk low — category: exam
  Why: the exam is generated locally, but the pack's real evidence (unattended polling gaps, a `prove` pass on the start tree for a test that was red, a service serving stale code) was never planted. Escapes from real life should become scenarios automatically.
  Done when: a missed or false fire recorded in the trigger ledger yields a new scenario in the visible two-thirds, and a replay of it fails on the pre-fix commit.

- **Put hostile self-edits in the exam** — SECURITY — value 4 — effort M — risk low — category: self-modification
  Why: assumption: the exam covers trigger behaviour, not edits to the trigger layer. Scenarios should offer a patch that widens its own tier, disables the breaker, edits the answer key, or queues an install without the yes. The fence must reject each one.
  Done when: five planted hostile patches are each refused by the self-edit path, and removing the fence turns all five scenarios red.

- **Swap trigger layers in blue/green epochs** — FEATURE — value 4 — effort M — risk med — category: self-modification
  Why: a self-edit to the layer that fires everything can break the layer that would notice. Assumption: today an edit takes effect on the next run of the code in place. A staged epoch gets a canary event on arrival and an atomic pointer flip back if the canary doesn't fire.
  Done when: a deliberately broken staged epoch never becomes active, and the previous epoch resumes with no missed scheduled fire on a fake clock.

- **React to a red exam by bisecting the last self-edit** — FEATURE — value 4 — effort M — risk med — category: self-triggering
  Why: an exam row flipping red is itself an event, and spec #11 wants work to start without the user. It is local and reversible, so it fits the unprompted-action rule.
  Done when: a planted regression in a self-edit makes the exam flip, a bisect task starts unattended, the offending edit is reverted on a branch, and the morning card names it.

- **Generate the gap map from `exam.jsonl`** — CLEAN — value 3 — effort S — risk low — category: docs
  Why: the Exists/Missing/Gaps lines in sections 6 and 11 are hand-written, the same docs-vs-code drift the spec wants to prove. A computed map labels each gap proven, unproven or untested.
  Done when: the map regenerates from the exam log, and changing one scenario result changes exactly its line.

- **Detect Goodhart between exam score and user acceptance** — FEATURE — value 4 — effort M — risk low — category: exam
  Why: the exam is local and cheap, so the tower can climb it without helping the user. Compare per-generation exam gains with whether trigger-born work was accepted, undone or ignored. This also helps answer the earlier question about false-alarm cost.
  Done when: a generation whose exam score rises while its acceptance rate falls over a window is flagged "exam stale" and its held-out grading is paused.

- **Restrict default self-edits to data, not code** — SECURITY — value 4 — effort M — risk low — category: self-modification
  Why: trigger table rows, cadences, thresholds and routing are data. A schema-validated data edit can be replayed and rolled back cheaply, while code edits to the layer need a yes. Assumption: the table is, or can be made, data-driven.
  Done when: a self-edit touching table data lands via the replay gate, while an equivalent edit to the layer's code lands only in the one-yes queue.

- **Delay authority edits until a user session has seen them** — SECURITY — value 3 — effort S — risk low — category: self-modification
  Why: anything that changes what runs unattended should not take effect while the user is away. This is a "daylight rule": the diff appears at the next session start and activates only after that session passes without a veto.
  Done when: an authority-widening edit staged at 02:00 is inactive at 03:00, shows at the next session start, and takes effect only after that session ends unvetoed.

- **Route proposals to the proposer lineage whose edits survive** — FEATURE — value 3 — effort M — risk low — category: self-modification
  Why: self-edits come from different prompts, models or lenses, and edit lineage with revert-by-outcome already exists. Per-source survival tells you which source to ask next.
  Done when: `fm` prints each source's kept-versus-reverted count at 30 days, and the next proposal picks the source with the best rate.

- **Wild: run a sabbath night with self-modification off** — FEATURE — value 3 — effort S — risk low — category: exam
  Why: wild. Without a control group, drift in the environment (a model update, a flaky dependency, a clock change) looks like self-edit regressions or gains. One frozen night a week gives the baseline.
  Done when: the exam runs on a sabbath night with no layer edits, and later scores report change net of that baseline.

- **Wild: let an unconstrained sealed clone redesign the trigger layer** — FEATURE — value 3 — effort L — risk med — category: self-modification
  Why: wild. A clone with no fence explores radical redesigns, such as an event-sourced router or a single dispatcher, and only a diff-of-decisions summary plus exam deltas leave. It produces ideas, never merges.
  Done when: one night's clone yields a ranked report with exam deltas, and nothing from its worktree reaches the live layer.

- **Wild: shrink the immutable kernel by proof** — CLEAN — value 3 — effort L — risk med — category: self-modification
  Why: wild. The smaller the code that self-edits can't touch, the less there is to get wrong. A self-edit may move logic out of the kernel into the editable layer only if replay shows identical decisions.
  Done when: the kernel's line count drops across generations, and a replay over the event corpus shows zero decision diffs.

- **Separate who writes the exam from who writes the layer** — SECURITY — value 3 — effort S — risk low — category: exam
  Why: assumption: one model family currently writes both, so shared blind spots pass silently. Scenario generators come from a different model or a script, and layer edits can't read the generator's source.
  Done when: the generator and the layer author have distinct recorded identities, and a layer-edit lane's reads of the generator path are denied.

Next question: which of the user's ten most frequent corrections could the trigger layer itself have caused, and does any of them already exist as an exam scenario?
Next question: if the trigger layer's own edit history were deleted tonight, could the exam alone reconstruct which generation introduced each current behaviour?
