# Brainstorm — lens: self-modification

- **Make detectors data, not code** — FEATURE — value 5 — effort M — risk low — category: self-modification
  Why: the steer says detection is "never hand-written per language", and self-edits to Python are costly to review. Each finder becomes a declarative record (tree-sitter query or regex, proof recipe, retire-when, origin finding) in an overlay file. Self-modification then edits data, not code, and `git revert` undoes it.
  Done when: adding one overlay record makes `fm scout` find a planted defect in a language with no hand-written finder, and deleting the record removes the finding. No Python file changes.

- **Run self-edits in a probation overlay** — SECURITY — value 5 — effort M — risk low — category: safety
  Why: assumption: the only safe way for scout to change itself is to stay reversible until proven. A self-written rule or threshold applies to scans in shadow mode (findings logged, not surfaced) for N scans or one planted-defect run. It then promotes only if recall holds and false alarms don't rise, otherwise it auto-reverts with a one-line reason.
  Done when: a deliberately noisy self-written rule never reaches the surfaced findings, and a good rule promotes after the probation count. Both outcomes are testable in a fixture.

- **Tier self-modification by blast radius** — SECURITY — value 4 — effort S — risk low — category: governance
  Why: the standing rules protect the core and require a gate on every ship, but "what scout may edit about itself" is only a one-line idea so far. Define four rungs: data, thresholds, detector rules, code. Each rung gets its own gate: data needs the exam, rules need a cold read, code needs a lane plus the full suite. Scout can't climb a rung without that rung's gate passing.
  Done when: a scout-authored change to a code path outside its rung is refused with the rung named, and `fm doctor` lists the rungs.

- **Aim the mutation guard at the finders** — FEATURE — value 4 — effort S — risk low — category: self-testing
  Why: `bench guard --mutate --module X --flip --func F` and `sampo hotfn` already exist (T-3273, T-3271). Run them nightly on scout's own finder functions, rank by churn × size, and have scout write the missing tests for surviving mutants on a lane. This is scout fixing scout with a failing-test-first proof.
  Done when: the survivor list for one finder module shrinks after the lane merges, and the new tests fail on the mutant.

- **Retire detectors by unique-catch count** — CLEAN — value 4 — effort M — risk low — category: simplicity
  Why: every finder added grows noise and cost. Replay the last N scans with each detector disabled in a clone. Any detector whose findings are never unique and never acted on gets a retirement task, with the numbers recorded in the task.
  Done when: a planted redundant detector is flagged for retirement, and a detector that is the only one catching a planted bug is not.

- **Version the learned overlay with migrations** — FIX — value 4 — effort M — risk med — category: update safety
  Why: T-3874 adds `sampo update` with migrations, and the rename already moved homes once. A learned overlay (rules, per-repo noise memory, ranker weights) written by an older scout can silently break or be ignored after an update. Give it a schema version, a migration step in `sampo update`, and a loud refusal if it can't be read.
  Done when: an overlay written at schema N loads correctly after an update to N+1, and an unreadable overlay produces a named error, not an empty result.

- **Feed exam failures into the Kalevala seed** — FEATURE — value 4 — effort M — risk low — category: engine loop
  Why: the user steered that Genesis/Kalevala is the engine and everything improves recursively, including the framework. The Initiative exam's weakest language × bug-type cells become the first Mission briefs of the next Seed automatically. They are filed as tasks, not applied directly.
  Done when: an exam run with one empty cell produces a filed brief naming that cell, and the next Seed's first Mission cites it.

- **Log every self-edit with undo by id** — FEATURE — value 3 — effort S — risk low — category: observability
  Why: unprompted actions must stay local and reversible. `sampo self log` lists each self-modification with its tier, before/after exam numbers and origin finding, and `sampo self undo <id>` restores the prior state.
  Done when: after three self-edits, undoing the middle one restores its files byte-for-byte and leaves the other two intact.

- **Wild: Breed detectors on the planted-defect corpus** — FEATURE — value 3 — effort L — risk med — category: evolution
  Why: assumption: regexes and tree-sitter queries are small enough to search. Mutate and cross detector records, score them on planted-defect repos for recall minus false alarms, and keep survivors only after a cold read and probation. Wild, since no hand-written finder is involved.
  Done when: a bred detector beats the hand-written baseline on a held-out planted language, and a deliberately over-fit one is rejected by the held-out repo.

- **Wild: Let a repo's first scan write its own stack card errata** — FEATURE — value 3 — effort M — risk low — category: self-correction
  Why: stack cards (cargo, rust, python) drive gates and finders. When scout runs a card's command and it fails or is wrong on the real repo, scout drafts a correction to the card for that repo class. A cold read approves it, and it is stored as an overlay, not a shipped edit.
  Done when: a card with a wrong test command is corrected after one scan, and the next scan uses the corrected command.

- **Wild: Scout reviews its own pending self-edits adversarially** — SECURITY — value 4 — effort M — risk med — category: red team
  Why: a self-written rule could hide an exfiltration or a destructive command. A tool-less child that never saw the author's reasoning gets only the diff and the rung's charter, and tries to name how the edit could cause harm or game the exam. Any named plausible harm blocks promotion.
  Done when: a planted self-edit that reads a secrets file is blocked by the reviewer, and a benign edit passes.

- **Pin scout's own proof class before it changes itself** — FIX — value 4 — effort S — risk low — category: trust
  Why: `task prove` in a lane passed on the start tree for a red-first test (T-3841, T-3842). Any self-edit that touches the prover or proof ranking first runs a known-red fixture through the lane path. A proof that passes on the start tree refuses the self-edit.
  Done when: a self-edit made while the lane-prove bug is present is refused, and the same edit is accepted once the bug is fixed.

Next question: Which self-modification tier has produced the most reverts so far, and does the user trust a probation overlay enough to leave it unattended overnight?
Next question: What should happen to learned overlay data when the user installs Sampo on a second machine: copy, rebuild from history, or start cold?
