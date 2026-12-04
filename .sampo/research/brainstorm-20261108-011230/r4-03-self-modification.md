# Brainstorm — lens: self-modification

- **Store the tower's prompts as typed IR and self-edit the IR, not the prose** — FEATURE — value 4 — effort M — risk low — category: self-edit representation
  Why: Seed and mission templates are prose, so a self-edit is a text diff that a reviewer can't judge for meaning. Assumption: gen-0's MUST, NEVER and section lines can be stored as IDs with typed fields, and the prose is regenerated from them.
  Done when: changing one MUST's predicate in the IR regenerates the mission prompt, and `fm genesis confirm` rejects a prose-only edit that bypasses the IR.

- **Classify each self-edit as refactor or behaviour change, and skip the full exam only for proven refactors** — CLEAN — value 4 — effort M — risk med — category: exam cost
  Why: many self-edits in this run reword prompts without changing behaviour, yet each pays for a full exam. Assumption: the recorded inputs cover the paths the edit touches.
  Done when: a refactor-tagged edit that changes any recorded output fails the gate, and the full exam is skipped only when replay is byte-identical on every recorded input.

- **Select self-edits on a Pareto front over exam score, tokens and false refusals** — FEATURE — value 4 — effort S — risk low — category: selection rule
  Why: the current rule keeps a rewrite only if it closed more scenarios, which ignores the cost and false-alarm numbers that `exam.jsonl` already records. Assumption: those three fields are present per scenario.
  Done when: `fm genesis select` prints the non-dominated set, and a child that is worse than its parent on all three never replaces it.

- **Make done-when checks tighten freely and loosen only on a recorded user yes** — SECURITY — value 4 — effort S — risk med — category: check integrity
  Why: a self-edit can pass its own exam by weakening the done-when line it is graded against. Assumption: done-when lines parse into predicates the tool can compare for strength.
  Done when: an edit that weakens a done-when predicate exits non-zero without a logged yes, and an edit that strengthens one passes.

- **Land self-edits as a rebasable patch series** — FEATURE — value 3 — effort M — risk low — category: reversibility
  Why: an in-place self-edit is hard to undo selectively, so one bad edit forces a whole-generation revert. A series lets the user drop one edit. Assumption: the tower's repo is under git.
  Done when: dropping edit 3 of a five-edit series and re-running the exam reproduces the parent's score on the scenarios that edit touched.

- **Learn the reading order from the edits that were accepted** — PERFORMANCE — value 3 — effort S — risk low — category: context reading
  Why: the tower reads the same files in the same order whatever its past accepted edits touched. Assumption: read logs and accepted-edit file lists are both kept per generation.
  Done when: a test shows that the files touched by the last five accepted edits appear within the first N lines of the next Seed's pack.

- **Keep the self-description as a user-editable file, and log every divergence from it** — FEATURE — value 3 — effort S — risk low — category: self-description
  Why: the tower's account of itself drifts silently across generations, and nobody but the tower reads it. Assumption: the user will read a short file at most once a month.
  Done when: an edit that contradicts a line in the file must cite that line and get a recorded yes before it lands.

- **Adopt a rival harness's idea only by reproducing its claimed gain on the local held-out third** — WILD — value 3 — effort M — risk med — category: external ideas
  Why (wild): public harnesses publish gains that the tower can't check without running them; a claimed gain becomes a measurable hypothesis that the local exam either confirms or refuses and files as a negative. Assumption: the rival's claim names a measurable change.
  Done when: an imported patch whose claimed gain the local exam does not reproduce is refused and written to the negatives file.

- **Share patches across sibling lineages as hypotheses, never as merges** — WILD — value 3 — effort M — risk med — category: lineage sharing
  Why (wild): when one lineage closes a gap, its siblings should test the patch in a probation overlay and keep it only if their own exam agrees, so one lineage's overfitting can't spread. Assumption: sibling lineages on the user's machines can exchange diffs without exchanging text.
  Done when: a received patch runs only in a probation overlay, and it lands only if the local exam passes its own scenario for the gap.

- **Earn each self-edit from the day's accepted unprompted work** — WILD — value 2 — effort S — risk med — category: edit budget
  Why (wild): a tower that the user is not helped by should stop rewriting itself, so the self-edit budget refills only from closes the user accepted without changes. Assumption: an accept-without-change signal exists for each close.
  Done when: with zero accepted closes in 24 hours, `fm genesis` refuses a new self-edit and prints how many accepted closes it still needs.

**Answer to an earlier question:** the self-edit machinery should be judged by the parent generation's gate and by a recorded user yes, never by reviewers running on code the edit itself changes. Idea 4 enforces the second half, since loosening a check then needs a yes.

Next question: What is the minimum reading the tower must do before its first self-edit, and who decides that set?
Next question: Which kinds of self-edit have never been reverted, and is that because they are safe or because nothing measured them?
