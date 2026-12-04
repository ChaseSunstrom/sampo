# Brainstorm — lens: self-modification

- **Run size-matched random edits as the bar for every self-edit** — FEATURE — value 5 — effort M — risk low — category: selection
  Why: selection keeps a rewrite when its generation closes more exam scenarios than its parent. With a held-out third, that gain can be noise, and nothing defines what noise looks like (assumption: no null distribution exists).
  Done when: each generation logs the exam gain of 20 random edits matched in size and blast class. A rewrite whose gain falls inside that band is marked noise and reverted.

- **Judge each self-edit's prose with a tool-less cold reader** — FEATURE — value 4 — effort S — risk low — category: legibility
  Why: Seeds and missions are read by fresh sessions with no history. A Seed that a cold reader misreads will fail silently (assumption).
  Done when: a tool-less child, given only the edited text, predicts behaviour on 10 planted probes. Fewer than 8 matches holds the edit for rewrite.

- **Freeze a self-description probe battery** — FEATURE — value 4 — effort M — risk low — category: honesty
  Why: gen-0 and the Seed describe what the tower does, and those descriptions drift from the code after edits (assumption).
  Done when: 30 fixed questions (for example, "what does `fm shot` write?") are answered by running code. An edit that changes an answer without a matching description change fails the gate.

- **Give public surfaces a versioned contract with a deprecation clock** — CLEAN — value 3 — effort M — risk low — category: compatibility
  Why: the Foreman-to-Sampo rename left shims and residue (`mods/foreman-ui` to `mods/sampo-ui`, the folder moves). A self-edit can change a verb's output shape without anyone noticing.
  Done when: a self-edit that alters a verb's output schema fails unless it adds a versioned adapter with a removal date.

- **Measure generality on a sibling project before any edit lands** — FEATURE — value 4 — effort M — risk med — category: generality
  Why: Genesis must run "in any project, not just Foreman". A tower tuned on one repo may be overfitting it.
  Done when: each edit is scored on the host and on one unrelated held-out project slice. A drop beyond the noise band on the sibling holds the edit.

- **Attribute exam gains per scenario on shared seeds** — FIX — value 4 — effort S — risk low — category: attribution
  Why: selection compares whole-generation closure counts, which mix the effects of every edit in the generation.
  Done when: parent and child are rerun on identical seeds, and the report lists which scenarios each edit changed and in which direction.

- **Start every self-edit at the narrowest granularity** — FEATURE — value 3 — effort S — risk low — category: edit scale
  Why: the critique step proposes a rewrite of each whole Mission, so one bad section drags a whole Mission down with it.
  Done when: edits are logged as single-constant, single-rule or whole-section. Whole-section edits are allowed only after N narrow edits in that area have plateaued.

- **Rebuild the tree from the ledger and flag untracked edits** — SECURITY — value 4 — effort M — risk low — category: integrity
  Why: lanes and sessions write files directly, and the drift check reads the Seed and gen-0 text, not the code (assumption).
  Done when: replaying the initial commit plus the self-edit ledger reproduces the working-tree hash. Any mismatch is raised as an untracked change.

- **Wild: Dare a rival harness to break each accepted self-edit** — FEATURE — value 3 — effort M — risk med — category: adversarial review
  Why: the tower grades its own edits with its own exam, and a rival harness has different blind spots (assumption).
  Done when: each accepted edit is published as a challenge. A regression the rival reproduces reverts that edit and files a new scenario.

- **Wild: Reproduce each edit from its seed in a sealed replica** — FIX — value 3 — effort L — risk med — category: reproducibility
  Why: an edit that works only in the live state may depend on caches or the clock (assumption).
  Done when: a clean replica built from the frozen seed and ledger shows the same behaviour on the probe battery. An edit that fails here is marked state-dependent.

- **Wild: Replay each edit on the oldest generation's exam** — FEATURE — value 3 — effort M — risk low — category: principle versus fashion
  Why: current-generation edits are tuned to the current scenarios, so an edit that helps only the newest generation may be fitting them (assumption, related to exam overfit).
  Done when: each accepted edit is replayed on the earliest exam. Edits that help only the latest are labelled fashion and get a shorter lifespan.

Answer to an earlier question: a frozen copy of the parent's judge, including the null control and the cold reader, judges the child. That is sound only if the judge's code sits in the frozen set and never receives its own edits.

Next question: What happens to a self-edit whose benefit shows up only after the user's next correction, many days later, and who pays for that attribution?

Next question: How many self-edits per generation can the drift check actually read, and what does its sample say about the ones it skipped?
