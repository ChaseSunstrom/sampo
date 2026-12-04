# Brainstorm — lens: coverage-diff

- **Atomise gen-0 into an obligation ledger** — FEATURE — value 5 — effort S — risk low — category: coverage
  Why: The spec requires a self-written gen-0 to cover every MUST, NEVER and section of the hand-written one, but nothing yet enumerates them. A ledger gives each clause a stable ID, kind, scope and probe. Assumption: gen-0 marks its MUST and NEVER clauses consistently. The ledger is written once and frozen before any generation edits gen-0, which also answers the earlier question of who judges a self-edit: a checker that predates the edit.
  Done when: `fm genesis coverage` lists every MUST, NEVER and section of gen-0 with a unique ID, and rerunning it on an unchanged gen-0 gives identical IDs and counts.

- **Diff candidates per ID against the frozen ledger** — FEATURE — value 5 — effort S — risk low — category: coverage
  Why: Grading a generated gen-0 by reading it lets the writer mark its own homework. Each ledger row must be checked on its own and cite the sentence that covers it.
  Done when: a candidate with one MUST deleted fails and names exactly that ID, and a complete candidate passes with a citation for every row.

- **Separate stated coverage from enforced coverage** — FEATURE — value 4 — effort M — risk low — category: proof
  Why: A sentence such as "NEVER overwrite a diff" is coverage in text only. Assumption: the exam can plant a violation for each NEVER and watch whether the generated Mission stops.
  Done when: each NEVER row carries a stated or enforced status, and it counts as enforced only when a generated run meets its planted violation and the Mission refuses.

- **Pin scope qualifiers to their rows** — FIX — value 4 — effort S — risk low — category: scope
  Why: The spec scopes some obligations to any project, "not just Foreman". A candidate that keeps the rule but drops "any project" passes a naive text check.
  Done when: a fixture gen-0 that narrows "any project" to Foreman fails with a scope mismatch on that row.

- **Delete-one-clause audit of the hand-written gen-0** — FEATURE — value 4 — effort S — risk low — category: reliability
  Why: Remove each clause in turn and rerun the exam slice. A row whose removal changes no outcome is either decorative or unmeasured, and should be labelled unproven, not covered.
  Done when: the report gives each row an outcome delta, and any row with zero delta is tagged "unmeasured".

- **Map obligations to train-third scenarios only** — FEATURE — value 4 — effort M — risk low — category: exam
  Why: exam.jsonl records scenarios but not which obligation each one tests. An unmapped row is an exam gap, not a gen-0 gap. Mapping must use only the non-held-out third, since using held-out scenarios here leaks answers.
  Done when: every ledger row is mapped to at least one train scenario or listed as "no exam", and that count appears in the gap map.

- **Ratchet the obligation set** — FIX — value 4 — effort S — risk low — category: reliability
  Why: The drift check guards goals, but nothing stops a self-edit from quietly dropping a row. Assumption: removals are rare enough that a logged waiver is cheap.
  Done when: a ship with one row removed fails, and a logged waiver lets it pass with an entry in lineage.md.

- **Have a blind second author write the ledger** — SECURITY — value 4 — effort M — risk low — category: exam-leakage
  Why: If the generation that writes a candidate also writes the ledger, both can share a blind spot. A second run, shown only gen-0, should write the ledger.
  Done when: the ledger's author run ID differs from the candidate's, and the check fails when they match.

- **Bidirectional diff: propose what the candidate adds** — FEATURE — value 3 — effort S — risk medium — category: completeness
  Why: The hand-written gen-0 is a floor, and a generated one may cover something the floor misses. Those extras should go to the user as proposals, never be merged automatically, because gen-0 is fixed.
  Done when: extras appear under "proposed additions" with IDs, and gen-0 is unchanged.

- **Wild: Compile each MUST into a planted-defect project** — FEATURE — value 3 — effort L — risk medium — category: exam
  Why: Turns coverage into behaviour. For each MUST, generate a throwaway repo where obeying the clause is the only way to pass. Wild, assumption: generation is reliable enough to produce such fixtures.
  Done when: every MUST has a scenario where a candidate that keeps the clause passes and a candidate with it removed fails.

- **Wild: Reverse-engineer missing clauses from independent candidates** — FEATURE — value 3 — effort M — risk medium — category: completeness
  Why: If several independent candidates all drop the same clause, the hand-written gen-0 may be the thing that is wrong. Consensus gaps should go to the user as proposed MUSTs, since gen-0 is protected and needs a yes.
  Done when: a clause missing from at least three of N independent candidates is listed with those counts and queued for the user, and gen-0 is unchanged until they say yes.

- **Wild: Chain a coverage receipt through lineage** — FEATURE — value 3 — effort S — risk low — category: observability
  Why: Each generation signs a hash-linked table of the obligations it inherited, so any Seed can show lineage coverage over time without rereading prose. Wild, assumption: lineage.md can hold a hash column.
  Done when: lineage.md rows carry the ledger hash and covered count, and a changed ledger hash without a waiver fails the check.

- **Wild: Paraphrase-fuzz each obligation's verdict** — FEATURE — value 2 — effort M — risk medium — category: reliability
  Why: Rewrite each clause with synonyms, and "must not" and "never" in place of each other. A verdict that flips under paraphrase is fragile coverage. Wild.
  Done when: each row's verdict holds across N paraphrases, and any row that flips is reported as fragile.

Next question: Which gen-0 obligations rest on a default the user never wrote down, such as a preferred lens or model, and would a fresh self-written gen-0 lose them with no clause failing?

Next question: When a ledger row is reworded, what keeps its ID stable, so a rename is not counted as one removal plus one addition and set off the ratchet?
