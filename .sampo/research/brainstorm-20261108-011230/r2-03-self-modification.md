# Brainstorm — lens: self-modification

**Earlier questions, through this lens**

- *Who judges self-edits to the self-edit machinery?* Reviewers should run from a hash-pinned snapshot of the parent generation, outside every writable path. Then an edit cannot grade itself.
- *What fraction of self-edits would change a hook's output on real prompts?* The pack keeps no record. Each self-edit should store before and after hook output on the user's last 500 prompts, so the answer can be read off.
- *Which agent-reachable files can an unattended session write?* The pack doesn't list them. The self-edit fence should enumerate them as a generated table, so the question has a current answer.

- **Gate self-edits on pairwise composition** — FEATURE — value 4 — effort M — risk med — category: self-modification
  Why: assumption: edits are judged one at a time, but two green edits can interact (one lowers a threshold, another adds a rule that depends on it).
  Done when: any two edits touching overlapping files or scenarios are merged in one lane, and a pair that regresses a scenario either passes alone is refused.

- **Reconstruct the affected set on every revert** — FIX — value 4 — effort S — risk low — category: reversibility
  Why: the pack shows reverts restore code, not the decisions taken during the edit's live window (assumption: no record of those decisions is kept).
  Done when: reverting an edit lists each unattended action taken in its live window that would differ under the old code, each with a one-line user-facing note.

- **Price the revert before an edit lands** — FEATURE — value 4 — effort M — risk low — category: reversibility
  Why: assumption: edits are admitted on exam gain alone, so an edit whose revert would strand five overnight closes looks as safe as a comment change.
  Done when: each edit carries a revert-cost number (unattended actions it would strand), and any edit above the cap waits for a present user.

- **Ship scenarios to new installs, not edits** — FEATURE — value 3 — effort M — risk med — category: distribution — wild
  Why: assumption: a fresh install that copies surviving edits inherits their code and their bugs. A fresh install that receives only their scenarios must re-derive the behaviour itself.
  Done when: a cold install reproduces at least the scenarios passed by the parent's surviving edits, using the scenario set alone.

- **Commit-reveal for held-out grading** — FEATURE — value 4 — effort M — risk med — category: exam integrity — wild
  Why: the proposer can tune to held-out scenarios it has seen. Commit-reveal stops that: the edit is hashed before the held-out third is opened.
  Done when: an edit whose hash was recorded after the reveal is rejected, and a test confirms the held-out third is opened only after the commit is logged.

- **Edit-kind survival bandit with a capped exploration floor** — FEATURE — value 3 — effort M — risk med — category: search policy
  Why: assumption: the modifier proposes edits in a fixed mix, while the lineage ledger already records which kinds survived.
  Done when: after N generations the proposal mix shifts toward surviving kinds, and exploration never falls below a fixed floor.

- **Minimise every accepted edit before merge** — CLEAN — value 3 — effort S — risk low — category: self-modification
  Why: assumption: accepted diffs carry lines and rules that fixed nothing. Current rule deletion happens later, not at admission.
  Done when: a delta-debug pass reduces each accepted diff to the smallest subset that still passes every scenario it fixed, and the merged diff is never larger.

- **Sunset self-added code paths nothing exercises** — CLEAN — value 3 — effort S — risk low — category: dead code
  Why: assumption: branches added by edits can sit unreached, adding review and risk surface.
  Done when: a path added by an edit with zero hits in 14 real sessions is listed as dormant, and a path added with no hits and no scenario is refused at admission.

- **Stop recursive self-edit rounds at a fixed point** — FEATURE — value 3 — effort S — risk low — category: loop control
  Why: assumption: recursive rounds stop only on budget, so a round that changes nothing still costs.
  Done when: an empty diff ends the loop, and two rounds with oscillating diffs file one non-convergence finding instead of continuing.

- **Detect lineage forks across the user's machines** — FIX — value 3 — effort M — risk med — category: federation
  Why: assumption: each machine self-edits independently, so divergent lineages can disagree on a guard without anyone noticing.
  Done when: `sampo lineage` compares lineage hashes across installs, and any guard-adjacent difference is raised before either side edits again.

- **Make the rejected edits the proposer's negatives** — FEATURE — value 3 — effort S — risk med — category: learning — wild
  Why: assumption: rejected proposals are stored but never used as negative examples for the next proposal.
  Done when: the next proposal round is scored against the rejected set, and a test shows a repeated rejected idea is down-ranked.

- **Force every edit to name its strongest counter-case** — FEATURE — value 3 — effort S — risk low — category: review
  Why: assumption: the modifier argues only for its own edit, so counter-cases surface after merge, not before.
  Done when: each edit states one counter-case, and that case is minted as a held-out scenario before the edit is admitted.

Next question: How many of the tower's self-edits are reachable from an unattended session at all, and does that count change if the modifier proposes scenarios instead of code?

Next question: Who decides when a rejection was correct? If the exam is the only judge, the negative set grows only from failures it already knows how to see.
