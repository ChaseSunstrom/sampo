# Brainstorm — lens: simplicity: delete, merge and automate chores

- **Key audit freshness on the tree hash, not the tip's commit time** — FIX — value 5 — effort S — risk low — category: close audits
  Why: "audits predate the lane tip" refuses 876 closes and costs 896 h. Freshness uses the tip's commit time, so a no-op commit voids a valid audit of an unchanged tree.
  Done when: an audit recorded on tree T still passes close after an empty commit that leaves T unchanged.

- **Generate the whole-tree scanner lists from the code instead of hand-keeping them** — CLEAN — value 4 — effort S — risk low — category: gates
  Why: REPO_SHAPE and LIVE_SCANS are hand lists that miss 73 whole-tree scanners. The 95 lane_train_red and 100 postmerge_inherited escapes trace back to them.
  Done when: a fixture test file with a whole-tree scan runs before merge with no edit to any list.

- **Merge the fixer into the builder with one tool set** — CLEAN — value 4 — effort M — risk med — category: roles
  Why: FIX_TOOLS gives fixers no shell. 913 of 941 fix rounds ran no test, and 723 of 955 were followed by another changes_asked.
  Done when: in a sample of 50 fix rounds, at least 80% run the affected tests before reporting.

- **Replace the ship-to-main playbook with one `fm ship` command** — CLEAN — value 4 — effort M — risk low — category: shipping
  Why: only 83 of 304 playbook steps were followed. The steps that get skipped are the ones that protect trunk.
  Done when: the playbook document is deleted, and a ship from clean trunk runs the suite gate and publish-grant check in one command.

- **Turn a class fix into one codemod plus one reviewed diff** — FEATURE — value 5 — effort M — risk med — category: batch work
  Why: the user asked for huge batch tasks. Most round-2+ findings are sibling and caller sweeps (unswept siblings 921, docs 2,964). Assumption: many classes are mechanical enough for a deterministic rewrite.
  Done when: a batch brief renaming one identifier across 200 files lands in one train in under 2 h, with one builder session and at most one review round.

- **Compute the write set once from the brief's footprint** — CLEAN — value 4 — effort S — risk low — category: guards
  Why: 1,186 Write-confine guard refusals in 285 sessions. The lane's footprint is known when it starts, but the guard checks each write without it.
  Done when: a write outside the footprint is refused against the same path list the brief shows, and a replayed session has zero guard refusals on in-footprint paths.

- **Retire any close gate that never blocks a real defect** — CLEAN — value 4 — effort S — risk med — category: close gates
  Why: the speed gate on child processes costs 212 h. Close-field gates cost 409 h. The trunk-red check refuses 791 h of closes whose diff touches no red path. Assumption: most of these catch nothing.
  Done when: a 30-day ledger lists each close gate's catches and refusals, and every gate with zero catches is removed or moved to land time.

- **Turn lesson injection off by default** — CLEAN — value 3 — effort S — risk low — category: lessons
  Why: one-shot is 33.7% with a shown lesson and 36.3% without, so the injection adds prompt size and no measurable gain.
  Done when: a two-week A/B on lane tasks shows one-shot is not lower with injection off, and the lesson block is gone from the builder prompt.

- **Build the lead's command list from the role table** — CLEAN — value 4 — effort S — risk low — category: lead ergonomics
  Why: 1,868 refused commands in 323 sessions, the top ones "T-5731 is a builder's task". The lead keeps trying commands its role may not run.
  Done when: the lead's prompt lists only commands its role may run, and a replayed session shows zero refusals of that kind.

- **Mutation-prune the test suite** (wild) — CLEAN — value 3 — effort L — risk high — category: test speed
  Why: whole-tree tests are deferred past merge by SHAPE_WALL_S=900, and that deferral causes escapes. Assumption: many tests never fail under any mutation, so they cost time and add nothing.
  Done when: a mutation run on the pilot tree flags at least one test that never fails, its removal keeps the kill rate unchanged, and suite time drops.

- **Make user reverts into deny rules for the next round** (wild) — FEATURE — value 3 — effort M — risk med — category: scope memory
  Why: the user repeatedly narrows scope ("scope widened to cli.py", "take that back"), yet the next round can re-propose the same work. Assumption: a reverted feature should not come back unprompted.
  Done when: after one reverted feature, the next round's brief carries a deny entry for its files, and a replay does not re-propose it.

- **Derive the lead's decisions from lane state and call a model only on unknowns** (wild) — CLEAN — value 5 — effort L — risk high — category: lead economy
  Why: the lead is 71% of priced spend, and 19,273 of 20,934 lead turns were started by a tool result, each re-reading about 130k of context. Most decisions are mechanical given the state file.
  Done when: on a replayed day, at least 60% of lead decisions come from the pure function with no model turn, and each one matches what the lead chose.

Next question: Which gate or role is kept only because nobody measured its catches, and what does a 30-day catch ledger per gate show?
Next question: Does each builder's declared footprint match the files it finally touches, measured across landed lanes?
