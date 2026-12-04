# Brainstorm — lens: deepen: escapes

- **Mutate the gates: seed known defects and score every lens and test** — FEATURE — value 5 — effort M — risk low — category: escapes
  Why: 163 escapes were caught by review lenses, not tests, and about 208 of 307 WHY-NOT-CAUGHT lines say no test covered the case. A fixed set of seeded mutants shows which gate actually catches what.
  Done when: a report gives the catch rate per lens and per test set on the same mutant set, and a change that lowers any catch rate fails the gate.

- **Bisect a red post-merge train down to its one lane** — FIX — value 5 — effort M — risk low — category: escapes
  Why: 95 lane_train_red escapes and 100 postmerge_inherited escapes come from one bad lane turning the whole train red. Bisection would name that lane and let the rest land.
  Done when: in a seeded six-lane train with one red lane, the bad lane is named in one bisect run and the other five land.

- **Dream escapes with a tool-less child (wild)** — FEATURE — value 4 — effort S — risk low — category: escapes
  Why: wild. The Genesis exam already uses a tool-less child that never sees the code. Give the same child each landed diff and ask for the three most plausible defects. Assumption: its guesses overlap enough with the 163 real escapes to be worth the spend.
  Done when: on the historical escapes, the dreamer's top ten defects for each diff include the real defect at a measured rate, and the run's cost is recorded.

- **Auto-revert a train whose post-merge red outlives the shape wall** — FIX — value 4 — effort M — risk med — category: escapes
  Why: SHAPE_WALL_S=900 defers the whole-tree scanners, so trunk can stay red while they wait. Whole-tree classes account for the post-merge escapes above.
  Done when: an injected post-merge failure reverts the train within the wall, and the next check on trunk is green.

- **Score each review lens by the escapes it would have caught** — FEATURE — value 4 — effort S — risk low — category: escapes
  Why: re-reviews ran all five lenses on 381 runs at USD 322.82, though most deltas are small. A lens that would catch no historical escape costs money for nothing.
  Done when: each lens has a catch count over the replayed escapes, and the re-review lens set is chosen from those counts.

- **Quarantine a file that escapes twice** — FIX — value 4 — effort S — risk low — category: escapes
  Why: 163 escapes are tracked, but nothing responds to the second escape in the same file. Assumption: escapes cluster by file; the pack does not show this.
  Done when: a second escape in one file routes that file's next lane through an extra lens round, and the routing is visible in the lane's record.

- **Collapse the code paths behind the recent escapes** — CLEAN — value 4 — effort M — risk med — category: escapes
  Why: the pack's open question asks how many of the seven recent FIX asks come from the same three code paths. The pack doesn't name those paths, so this idea starts by finding them. Assumption: one owner per path removes a class of asks instead of one ask at a time.
  Done when: the three paths each have one owning module, and the count of escapes traced to them drops over the next ledger window.

- **Run the gate suite in serial and pool mode in CI** — FIX — value 4 — effort S — risk low — category: escapes
  Why: the open question asks which gates only run on the pool path. The pack suggests the answer is the whole-tree scanners, which the wall defers. A serial pass covers that gap.
  Done when: a bug that appears only under serial execution fails the CI gate.

- **Fuzz restart and execv in the middle of queued closes** — CLEAN — value 3 — effort M — risk low — category: escapes
  Why: four escapes came from restart and execv with queued closes. Hand-written tests missed the orderings that produce them.
  Done when: a generated sequence of restarts during queued closes never loses or duplicates a close across 1,000 seeds.

- **Generate guard spellings from the parser grammar** — CLEAN — value 3 — effort S — risk low — category: escapes
  Why: the tests scan literal spellings only, and seven escapes came from parser-generated ones. The grammar already lists every accepted spelling.
  Done when: every spelling the parser accepts is in the generated test set, and a new grammar token with no test fails the build.

- **Ban tests whose only path to the behaviour is a mock** — CLEAN — value 3 — effort S — risk low — category: escapes
  Why: 28 tasks had tests that reached the behaviour only through a mock, and those tests passed while the real path broke.
  Done when: a lane that changes a module whose only test mocks it fails the lint and names the file.

- **Run a standing adversary against trunk and pay per confirmed escape (wild)** — FEATURE — value 3 — effort M — risk med — category: escapes
  Why: wild. A hunter lane reads landed trunk, tries to break it, and gets paid only when it lands a failing test that survives the next run. The spend is capped at a fixed share of the USD budget.
  Done when: a defect seeded into trunk is found by the hunter before the next train, and its failing test lands.

- **Rewind trunk to each escape's parent and run today's gates there (wild)** — FEATURE — value 3 — effort M — risk low — category: escapes
  Why: wild. Each historical escape already names a commit. Checking out its parent and running the current gate stack shows whether today's gates would have caught it without waiting for a new escape.
  Done when: each of the 163 historical escapes is replayed and the report lists which ones the current gates still miss.

Next question: Do escapes cluster by file or by lane lifecycle, and for how many of the 163 did a lens see the defect and dismiss it?
Next question: Which whole-tree scanner's catch count over the last 30 days would justify moving it into the lane, and what does moving it cost in lane time?
