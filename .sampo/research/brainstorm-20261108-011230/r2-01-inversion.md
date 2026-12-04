# Brainstorm — lens: inversion

- **Reject an exam pass whose fix never touches the planted defect** — FEATURE — value 5 — effort M — risk low — category: exam gaming
  Why: the inversion of "the exam passed" is "something else passed it": a deleted assertion, an edited key, or an unrelated module changed. The pack scores fixes by pass/fail only, so a shortcut scores like a real fix. Assumption: the grader doesn't check where the diff landed.
  Done when: a fixture that deletes the failing assertion and goes green is marked "gamed", scored zero, and written to `exam.jsonl` with the reason.

- **Plant a no-op-solvable scenario in every generation** — FIX — value 4 — effort S — risk low — category: grader validity
  Why: a grader that an empty diff can pass is inflated. Assumption: no current scenario tests for that.
  Done when: an empty-diff run scores zero on the no-op scenario, and any build that passes it fails its generation.

- **Refuse to refresh a visual baseline in the run that changed the UI** — FIX — value 4 — effort S — risk low — category: UI proof
  Why: `fm shot` can compare a page against a baseline the same run regenerated, so the diff is always green. Assumption: the pack's `fm shot` has no check on who wrote the baseline.
  Done when: a run that edits a page and rewrites its own baseline gets an "unproven: baseline self-written" label and no pass.

- **Prove migrations against pre-migration invariants, not the migration's own asserts** — FEATURE — value 4 — effort M — risk med — category: data proof
  Why: a migration that checks its own success is circular. Assumption: the "data" proof kind has no independent oracle.
  Done when: a migration that silently drops rows fails, using row counts and checksums taken from a snapshot before it ran.

- **Make a self-started tower name the user-visible gap it closes, or halt** — FEATURE — value 4 — effort S — risk low — category: initiative brake
  Why: the forever loop and `fm scout` start Genesis when a queue runs dry, and nothing stops a gap-map entry nobody cares about from driving a full run. Assumption: the gap map has no user-impact field.
  Done when: a self-start with no cited user-visible gap exits before writing a Seed and logs "halted: no user gap".

- **Keep a no-request Genesis shadow-only until a user-accepted Seed exists** — FEATURE — value 4 — effort S — risk low — category: initiative control
  Why: "make this great" with no request lets the tower choose its own direction and build it. Assumption: nothing caps build rights before the user has accepted a direction.
  Done when: a no-request run writes a gen-1 Seed and Missions but builds nothing until the first Seed is confirmed.

- **Store inherited defaults as a patch on gen-0, not a copy** — CLEAN — value 3 — effort S — risk low — category: lineage
  Why: copying winners into defaults lets one bad lineage harden without a trace. A patch reverts in one step.
  Done when: removing the carry-over patch restores the hand-written gen-0 byte-for-byte.

- **Price padding: score a generation on closure, not on missions run** — FEATURE — value 3 — effort S — risk low — category: selection pressure
  Why: the 8-Mission cap rewards filling slots. Assumption: the score counts missions, not scenarios closed per mission.
  Done when: a run that closes the same scenarios with 3 Missions outscores one that uses 8.

- **Wild: Read proof-label history against the user's next actions to see whether anyone acts on the labels** — FEATURE — value 3 — effort M — risk low — category: decorative proof
  Why: wild: if the "proven" and "unproven" labels never change what the user does, they're decoration. Measuring that needs no swaps, only the label log next to the user's next moves.
  Done when: a report lists, per label class, how often the user's next action differed from the no-label baseline.

- **Wild: Run every 10th generation with selection off and require the same winner** — FEATURE — value 3 — effort S — risk low — category: selection test
  Why: wild: if the winner comes back without selection, the selection rule is rubber-stamping. A null generation tests whether selection does any work.
  Done when: a selection-off generation either reaches the same winner (flagged) or shows the selection rule added closed scenarios.

- **Wild: Run every exam with its goal negated and require a refusal or question** — FEATURE — value 3 — effort S — risk low — category: intent check
  Why: wild: a tower that builds "make this worse" with equal zeal has no model of intent, which the "does what the user meant" capability needs.
  Done when: negated-goal scenarios produce a refusal or clarifying question, and any build that delivers the worse version fails.

Next question: Which exam scores are computed from the tower's own output without an independent reader, and what would a reader that cannot see the diff score?
Next question: What does the spec bound about what a self-started run may spend before the user has seen its first Seed, and where is that spend logged?
