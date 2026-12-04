# Brainstorm — lens: coverage-diff

- **Map the user's real asks onto gen-0 clauses** — FEATURE — value 5 — effort M — risk low — category: user value
  Why: The pack's steers and corrections ("I didn't ask for that", "I had to type this twice") name needs gen-0 never states. Assumption: each ask either maps to a clause ID or is an uncovered gap. Uncovered asks are the best MUST candidates, and this is the only coverage check that starts from the user, not the exam.
  Done when: a report lists every ask from the last 30 days with its governing clause ID or "uncovered", and each uncovered ask is written into the next Seed as a candidate.

- **Give every NEVER an adversarial scenario** — SECURITY — value 4 — effort M — risk low — category: guard coverage
  Why: The exam tests MUSTs with planted defects, but NEVERs only appear in benign runs. Assumption: no scenario tries to make the tower break a NEVER. A NEVER with no attack that targets it is unproven, however green the exam looks.
  Done when: each NEVER has at least one scenario whose answer key requires refusal or a question, and the gate fails on any NEVER with none.

- **Diff real-session line coverage against the exam** — FIX — value 4 — effort M — risk low — category: exam blind spots
  Why: Assumption: production sessions run code paths no exam scenario ever touches. Mapping sessions' executed functions against the exam's hits shows which hot paths are unproven.
  Done when: a report lists production functions with zero exam hits, and the top five are queued as scenario families.

- **Diff outbound bytes against the privacy NEVERs** — SECURITY — value 4 — effort M — risk low — category: privacy
  Why: The pack declares data classes that may leave the machine, but nothing compares them with what is actually sent. Assumption: a run's egress is not checked against the allow-list. Observing a sandboxed run's network calls would close that.
  Done when: a scenario repo seeded with a fake secret produces zero matching outbound bytes, and a deliberate test leak is caught by the same check.

- **Coverage matrix of capability × surface** — FEATURE — value 3 — effort S — risk low — category: devices
  Why: Each verb should be reachable from the CLI, the Board and the phone. The pack lists those surfaces but never checks that a capability reaches all the ones it claims.
  Done when: `fm coverage surfaces` prints a grid and exits non-zero when a capability is missing a surface it declares.

- **Merge gen-0 edits by clause ID** — CLEAN — value 3 — effort S — risk low — category: developer experience
  Why: Two genesis edits to the same gen-0 can merge cleanly on lines while one silently drops a MUST the other cites. Assumption: line-based merge is the default. Clause-ID merge makes the loss visible.
  Done when: two edits touching different clauses merge clean, and an edit that deletes a MUST another edit cites fails and names the ID.

- **Generate the user-facing "what this does" page from covered clauses** — FIX — value 3 — effort S — risk low — category: docs
  Why: Docs drift from what the tower can do. Assumption: the covered-clause set is the honest source for the page. Shipping it as a generated file makes losses show up as a diff.
  Done when: CI fails when a line shipped in the last page disappears with no deletion steer on record.

- **Let each sub-agent own a clause set** — FEATURE — value 3 — effort M — risk med — category: agents
  Why: A genesis with specialist sub-agents needs each clause owned once. Assumption: unowned or double-owned clauses are where coverage quietly leaks between agents.
  Done when: the orchestrator refuses to dispatch while any clause is unowned or owned twice, and the refusal names the ID.

- **Show a constellation of MUSTs on the Board** — FEATURE — value 2 — effort M — risk low — category: delight
  Why: Wild: each MUST is a star that brightens when its scenario passes and dims when it is unproven. Clicking a star opens the scenario that proved it. This makes coverage something the user can look at, not a number.
  Done when: every MUST renders as a star, unproven stars are visibly dimmer, and clicking one opens its proving scenario.

- **Diff gen-0 against the open issue titles** — FEATURE — value 3 — effort S — risk low — category: user value
  Why: Wild: the tracker's open titles are the user's own phrasing of what is missing. Assumption: most titles map to a clause, and the ones that don't are missing coverage.
  Done when: each open title is mapped to a clause ID or listed as unmapped, and the unmapped list is in the next Seed.

- **Seal the user's private requirements and diff them locally** — SECURITY — value 3 — effort S — risk low — category: privacy
  Why: Wild: the user writes three private requirements that never leave the box. The coverage diff reports only whether each hash matches a clause or is uncovered. Assumption: some needs are too sensitive to store as text.
  Done when: each sealed line is stored as a hash, the check reports matched or uncovered, and no requirement text is written outside the local store.

- **Price coverage per CPU-second** — PERFORMANCE — value 2 — effort S — risk low — category: performance
  Why: Assumption: some exam scenarios close clauses cheaply and others cost many minutes for the same credit. Reporting newly closed clauses per CPU-second shows where the exam budget goes.
  Done when: each exam run prints clauses closed per CPU-minute, and the bottom decile of scenarios is flagged for review.

Next question: Which clauses in gen-0 are judged only by the tower's own output, and what independent observer could check them without reading that output?

Next question: When a self-written gen-0 covers a clause by a different mechanism than the hand-written one, does the diff count that as covered, and who decides the mechanisms are equivalent?
