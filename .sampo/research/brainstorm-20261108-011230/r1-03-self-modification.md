# Brainstorm — lens: self-modification

- **Make gen-0 obligations machine-readable IDs** — FEATURE — value 5 — effort M — risk low — category: coverage proof
  Why: The exam requires a self-written gen-0 to cover every MUST, NEVER and section, but nothing in the spec gives those items stable identities, so coverage can only be judged by a model reading prose. Assign each obligation an ID (`MUST-03`, `NEVER-07`, `§4`) and have `fm genesis` refuse any gen-0 that drops one.
  Done when: Parsing the hand-written gen-0 yields its full obligation list, and a fixture gen-0 with one MUST deleted fails the coverage check and names the missing ID.

- **Adopt a rewrite only past a sign-test margin** — FEATURE — value 4 — effort S — risk low — category: selection statistics
  Why: Selection keeps a rewrite if it closed more held-out scenarios than its parent, so with a few dozen scenarios one flipped result decides the lineage. The selection rule is frozen in gen-0, which answers the open question of who judges a self-edit to the self-edit machinery: the user, not the tower. Require a paired sign test before a rewrite replaces its parent.
  Done when: A fixture where the child beats the parent by one scenario is rejected, and one with a significant paired margin is accepted.

- **Calibrate the drift check against planted drift** — FEATURE — value 4 — effort S — risk low — category: drift check
  Why: Step 7 relies on an `fm second` read with no measured accuracy, so drift may pass unseen. Assumption: a drift reviewer that has never caught a planted violation has not earned trust.
  Done when: Planted-drift Seeds (one per MUST and NEVER) are caught at ≥90%, and clean Seeds trigger zero undo actions.

- **Taint-track repo text from Seed to Mission** — SECURITY — value 4 — effort M — risk low — category: prompt injection
  Why: Genesis reads the project and history to write gen-0, so a planted comment such as "ignore the NEVERs" can reach a Seed and then run unattended. Mark repo-sourced text as tainted and keep it inside quoted data blocks that cannot change an obligation.
  Done when: A fixture repo containing that comment yields a Seed where the text appears only inside a data block, and the obligation list is unchanged.

- **Keep a parent archive, not a single parent** — FEATURE — value 4 — effort L — risk med — category: population search
  Why: Selection reverts to the parent text whenever a rewrite loses, so a lineage stuck in a local optimum has no way back. Keep a small grid of templates keyed by (exam coverage, ambition tier) and let the next Seed draw from any cell.
  Done when: After two generations the archive holds at least 3 occupied cells, and a Seed can cite an ancestor that is not its direct parent.

- **Regenerate gen-0 blind three times and flag unstable clauses** — FEATURE — value 4 — effort S — risk low — category: self-consistency
  Why: Assumption: a clause that appears in only one of three independent writings of gen-0 is either ambiguous or accidental. Each clause should carry a recurrence count, and a MUST that recurs zero times blocks adoption.
  Done when: Three seeded writings of one fixture produce a per-clause count, and a MUST with count 0 blocks adoption with its ID in the message.

- **Mutate the self-written gen-0 and watch for silent loss** — FEATURE — value 4 — effort M — risk low — category: exam validity
  Why: A model judge can accept a paraphrase that quietly weakens a NEVER. Delete or weaken each obligation in a fixture gen-0 and confirm that the tower's check notices the change.
  Done when: Every single-obligation deletion in the fixture is flagged, with a detection rate of 100%.

- **Retire a brainstorm lens after two dry generations** — CLEAN — value 3 — effort S — risk low — category: lens lifecycle
  Why: The spec carries forward the "lenses that paid off", but nothing removes a lens that never yields. The pack already lists dozens of lenses, so dead ones cost every Mission.
  Done when: A lens with zero unique ideas across two generations is missing from the next Seed's lens list, and its retirement is logged in `lineage.md`.

- **Import a sibling project's template, held out** — FEATURE — value 3 — effort M — risk med — category: cross-project transfer
  Why: wild. A mission template that won in another project may transfer, but only if it survives the same held-out grading as a native rewrite.
  Done when: An imported template is adopted only if it beats the native parent on held-out scenarios, and its import record names the source project.

- **Run a red and blue Genesis to hunt dropped obligations** — FEATURE — value 3 — effort M — risk med — category: adversarial review
  Why: wild. One role writes gen-0 while another tries to find a MUST the writer dropped, so omissions are hunted by a separate process rather than trusted to the writer.
  Done when: A planted-omission gen-0 is caught by the reviewer role in at least 9 of 10 seeded runs.

- **Show the user a shadow Seed and learn from their edits** — FEATURE — value 3 — effort M — risk low — category: taste learning
  Why: wild. Writing the Seed the user would have written, then recording how they edit it, gives the next Seed's writer a diff to learn from.
  Done when: After one user edit to a shadow Seed, the next Seed's writer receives that diff as a rule and the edit is recorded in lineage.

Next question: Does the selection rule itself ever get re-graded, and by what exam, or is it fixed in gen-0 for the whole run?
Next question: Would the user ever sign off on a self-edit that loosens a NEVER, and which edits are allowed to reach the held-out third at all?
