# Brainstorm — lens: blind spots

Each idea below comes from a question I asked of the whole project after reading the asks the user had to make themselves.

- **Add a cold-start budget to every surface** — PERFORMANCE — value 4 — effort M — risk low — category: perf
  Why: T-5549 shows the Board waiting 10-60 s for its first snapshot, and the idle-cost idea only covers steady state. The question missed was "what is the first-paint time for each surface from cold?"
  Done when: `sampo doctor` times first paint for the live page, the terminal Board and the MCP server, and fails any that exceeds its budget on a cold cache.

- **Generate the MASTER.md file index and skill-listing caps instead of hand-keeping them** — CLEAN — value 4 — effort M — risk low — category: docs
  Why: the trunk went red on skill listing 2699/2600 chars, MASTER.md lines over 160 characters, and unlisted modules. The question missed was "which hand-maintained files must stay in step with the code?"
  Done when: adding a module and running the generator updates the index within caps, and test_docs passes with no hand edit.

- **Predict trunk red before a lane is accepted** — FEATURE — value 5 — effort M — risk med — category: gates
  Why: three separate "trunk red in N places" asks, and 11 lanes waited on a stale affected run. The question missed was "what does the land do that a lane's own check doesn't?"
  Done when: a lane's accept step runs the cheap trunk-only tests (docs, import-time, index) on the lane tip and reports the first red before it queues.

- **Route every status derivation through one function and lint for copies** — CLEAN — value 3 — effort S — risk low — category: correctness
  Why: run.py:3560 `ok` ignores `joined`, and the physical-bound CPU number has the same shape of bug. The question missed was "where is a verdict computed in more than one place?"
  Done when: a repo-shape check lists each verdict/aggregate computation outside the single derivation module, and the count is zero.

- **Validate task criteria at creation by dry-running their verify command** — FIX — value 4 — effort S — risk low — category: tasks
  Why: the dropped `typed:` task exited 127 under `sampo task finish`, and a throwaway task was opened just to pass a hook. The question missed was "what can a task hold that its finisher can't execute?"
  Done when: `sampo task add` refuses a criterion whose verify prefix isn't runnable and names the accepted prefixes.

- **Measure the guard's false-deny rate and give each denial an appeal path** — FEATURE — value 5 — effort M — risk med — category: guard
  Why: T-5379 hard-denies ordinary commands in unattended sessions because of HOME, TMPDIR and any argv word containing "sampo". The question missed was "what fraction of denials were wrong?"
  Done when: each denial is logged with the command and a later outcome, the Board shows the false-deny rate, and a one-time scoped unlock works unattended without weakening the rule.

- **Make "run X by hand" a lint error in any message Sampo prints** — FIX — value 3 — effort S — risk low — category: autonomy
  Why: a stale accepted lane waited on a hand-run `sampo ...`, and the product promise is "without you checking". The question missed was "where does the product ask a human to type a command?"
  Done when: a test scans output templates for "run `sampo`" instructions and fails unless each is an auto-filed task.

- **Prove each performance gain transfers to a foreign repo** — PERFORMANCE — value 4 — effort L — risk low — category: perf
  Why: the user wants every project to get Sampo's own performance. The question missed was "does this win hold on a repo that isn't Sampo?"
  Done when: a fixture repo in another stack runs the hook bench and the lane bench, and the report prints its numbers next to Sampo's own.

- **Route every subagent and model spawn through one policy chokepoint** — SECURITY — value 4 — effort M — risk med — category: budget
  Why: T-5562 had to add the usage-horizon rule to Agent and Workflow launches separately. The question missed was "which launch paths don't pass the budget policy?"
  Done when: one spawn function owns the budget, pace and model-downgrade rules, and a test fails if any launch bypasses it.

- **Type model output as untrusted at every writer** — SECURITY — value 4 — effort M — risk med — category: injection
  Why: outside.py:46 lets unescaped model text choose a claim's source URL. The question missed was "which writers take model text and store it as structure?"
  Done when: a tainted-string type is required by the claims, tasks and receipts writers, and a test shows a crafted ` — http` line stays inert.

- **Wild: Let Sampo ask which other session owns the shared budget before it starts heavy work** — FEATURE — value 3 — effort M — risk med — category: coordination
  Why: assumption: the lead says the kith session must finish first, and two sessions competing for weekly usage or CPU is invisible to both. The question missed was "who else is on this machine, and what are they doing?"
  Done when: a heavy start (bench, exam, full suite) checks a machine-wide lease and queues behind a running session instead of racing it.

- **Wild: Mine the user's asks for the question the earlier brainstorm should have asked, automatically** — FEATURE — value 4 — effort M — risk low — category: meta
  Why: eight asks in the missed list each map to a one-line question, and doing that by hand costs a round. The question missed was "which class does this ask belong to?"
  Done when: each filed ask gets a stored class and question, and the next brainstorm's pack lists the classes that have no idea yet.

- **Wild: Keep a "would a card have caught this" tag on every red-trunk and review finding** — FEATURE — value 4 — effort S — risk low — category: cards
  Why: the cards ask and the trunk-red asks come from the same blind spot, because the 92 card requests aren't tied to real failures. Assumption: the task and review records hold enough to tag them.
  Done when: each closed red-trunk task names a card or a card request, and the card scoreboard counts failures with no card.

- **Wild: Replay the user's last 30 days of asks against the current build as a regression exam** — FEATURE — value 4 — effort L — risk med — category: evaluation
  Why: assumption: the same needs return in new words, and a replay tells whether the build handles them without the user asking again.
  Done when: a nightly run feeds stored asks to a tool-less child and scores whether an existing path would have answered each one.

Next question: Which of the user's recurring asks have been filed as tasks more than once, and what did the second filing add that the first missed?
Next question: What does the product do when two of its own always-on mechanisms, such as the guard and the budget pace, disagree about the same command?
