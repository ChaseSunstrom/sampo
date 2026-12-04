# Brainstorm — lens: sci-fi

- **Scope each mission with a capability token** — SECURITY — value 4 — effort M — risk low — category: least privilege
  Why: Each Mission runs as a fresh `fm run` session with the repo open, and the Seed's own text could widen what a session may touch. Assumption: nothing in the spec grants a Mission fewer rights than the repo owner has.
  Done when: a Mission that writes outside its declared paths or opens a network socket is refused at the tool layer, and the attempt is recorded in its critique.

- **Plant decoy credentials in every generated scenario repo** — SECURITY — value 3 — effort S — risk low — category: exam integrity
  Why: Held-out leakage is policed today by naming and path rules. Assumption: a planted fake key gives a tripwire that does not depend on those rules.
  Done when: a Mission that reads or transmits the decoy token raises a leak alarm and its selection score is zeroed.

- **Pass typed contracts between missions and briefs** — FEATURE — value 3 — effort M — risk med — category: agent handoffs
  Why: Missions hand off to intake in separate sessions. Assumption: a brief can assume inputs that no upstream Mission produced, and nothing checks that before intake runs.
  Done when: a brief whose declared inputs do not match an upstream Mission's outputs is refused before intake, with the mismatch named.

- **Put the tower in a pocket** — FEATURE — value 3 — effort M — risk low — category: mobile approval
  Why: The forever loop parks at each step that waits on the user's yes, and the user is often away. Assumption: most parked gates need only a yes, a no, or a question.
  Done when: a queued Seed or drift flag renders as a one-screen card on the phone, and a yes from the phone is written to the ledger and applied within one tick.

- **Show the tower's whole state in one page** — CLEAN — value 3 — effort S — risk low — category: legibility
  Why: The tower has many levels, gates and verbs (13 capabilities, eight Missions per generation, a drift check and a sweep). Assumption: a user who asks "where are we?" needs six lines, not the directory.
  Done when: `fm genesis status` prints the generation, the gap being closed, the exam delta and the next gate in six lines or fewer, and a snapshot test pins that output.

- **Make an orchestrator with disjoint grader sub-agents** — FEATURE — value 3 — effort L — risk med — category: agent orchestration
  Why: Grading is done by one reader that also sees the answer key's neighbours. Assumption: three graders, each with access to a different slice of the key, plus a referee, would catch overfit that one grader misses.
  Done when: on a planted-leak fixture, the referee flags the leaking grader's verdict and the flagged verdict is excluded from the exam score.

- **Hold a constitutional convention for clauses** (wild) — FEATURE — value 3 — effort M — risk med — category: clause governance
  Why: Selection keeps a rewrite only when it closes more scenarios, so a MUST that no scenario touches can never be defended. Assumption: each lens can argue for a clause it would lose, and a recorded vote gives unexercised clauses a standing.
  Done when: a clause with zero exam hits survives a Seed only when at least two of the three lens delegates argue for it in the recorded transcript.

- **Excavate the implicit gen-0 of a legacy repo** (wild) — FEATURE — value 4 — effort L — risk med — category: legacy repos
  Why: Many repos have no written spec, but their history encodes one: every FIX that reverted a change states a rule. Assumption: commit messages and reverts are enough to infer most of a repo's MUSTs and NEVERs.
  Done when: on a planted repo with ten hidden rules, the inferred clause list recovers at least seven, and each clause cites the commits it came from.

- **Open a bounty board for scenarios the exam cannot grade** (wild) — FEATURE — value 2 — effort M — risk high — category: exam growth
  Why: The exam is fixed by hand, so its blind spots stay hidden until a user hits them. Assumption: missions that fail a capability can post a token-priced bounty for a new scenario that would expose the gap.
  Done when: a posted bounty becomes a held-out-eligible scenario only after a separate grader confirms it has a hidden answer key and a planted defect.

- **Refuse a tower for a project with nothing to close** — SIMPLICITY — value 3 — effort S — risk low — category: scope discipline
  Why: Genesis is asked to run on any project, including trivial ones where a full tower wastes tokens. Assumption: a short gap-map check decides whether a tower is warranted before any Seed is written.
  Done when: a one-file project with no gaps gets a one-line gen-0 and no Seed, and the decision is logged with its reason.

- **Print the tower as a checksummed paper card** — DEVICE — value 2 — effort S — risk low — category: offline review
  Why: A review of the tower's state often happens away from any screen, and the phone card needs a network. Assumption: a signed one-page text card is enough for an offline review.
  Done when: the card's checksum verifies after printing, scanning and retyping the first line.

**Next question:** Does any clause get deleted by a generation, and who measures what breaks for users who relied on it?
