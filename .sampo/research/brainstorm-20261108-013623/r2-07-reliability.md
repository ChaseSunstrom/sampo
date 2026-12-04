# Brainstorm — lens: reliability

- **Fingerprint the live state around every planted-in-self run** — SECURITY — value 5 — effort S — risk low — category: sandbox integrity
  Why: planted-in-self runs a real copy of Sampo's code, and the exam seed itself says the sandbox needs a throwaway state folder. If the copy resolves one path to the live `~/.claude/sampo`, a "repair" can edit the real ledger and trials.json.
  Done when: the exam hashes the live ledger, trials.json and instruction files before and after each run, fails the run on any diff, and a deliberately leaky fixture is caught.

- **Pin the exam commit as a git bundle, not a ref** — FIX — value 4 — effort S — risk low — category: reproducibility
  Why: the exam uses a throwaway worktree at a pinned commit, and lanes are reaped and rebased often. A garbage-collected or rewritten commit would silently change every scenario.
  Done when: each exam run stores its plugin snapshot as a bundle with a hash, and a run built after deleting the original branch gives identical scenarios.

- **Ship a reference fix with every self-recur scenario and prove it turns green** — FEATURE — value 5 — effort M — risk low — category: solvability
  Why: assumption: child-authored scenarios can be unsolvable or have a wrong key. A scenario that cannot be passed makes "0 of 13" meaningless in the opposite direction.
  Done when: `sampo exam` applies each reference patch to the planted copy, sees red go to green, and drops any scenario where it doesn't.

- **Attribute baseline-red before blaming the loop** — FIX — value 4 — effort S — risk low — category: grading fairness
  Why: the dropped list shows "Baseline red:… green on HEAD" and a lane left behind after a merge. Pre-existing or load-flaky reds already get mistaken for new failures.
  Done when: the grader runs the planted copy's suite once before planting and subtracts those failures. A scenario with a pre-red test never counts it against the loop.

- **Plant a torn and duplicated ledger around the signal** — FEATURE — value 4 — effort M — risk low — category: input robustness
  Why: the ledger is an append-only jsonl read by friction.py, moonscale.py and the triggers. The planted failure should sit beside a half-written last line, duplicate events and out-of-order timestamps.
  Done when: self-recur scenarios with these defects still produce exactly one fix and zero crashes in the signal reader.

- **Parse every archived ledger month with today's readers** — CLEAN — value 3 — effort S — risk low — category: schema drift
  Why: archive/ledger-2026-* spans 90+ instruction-file changes and renames, and the counts in the seed (184 escapes) depend on those readers.
  Done when: a census prints events parsed, skipped and mis-typed per month, with the skip rate under a stated bound, and each skip class has a test.

- **Make trials.json writes atomic, locked and idempotent** — FIX — value 4 — effort S — risk med — category: ledger integrity
  Why: `trials.add` has three callers (evolve.py:205, cli.py:668, outcomes.py:739), and 29 rows are due a verdict on 2026-11-14. A torn or duplicated row would corrupt the first real self-repair verdict.
  Done when: 20 concurrent adds of the same change leave one valid row, and a kill -9 mid-write leaves the previous file intact.

- **Record a reason code on every dropped trigger** — FEATURE — value 4 — effort S — risk low — category: loop observability
  Why: recurring-failure was dropped 4 of 4 and friction 2 of 2, and none of the 0.00 precision rows says why. Without reasons, the grouping can't be repaired from data.
  Done when: each drop stores a class (duplicate, already fixed, wrong grouping, too vague, not Sampo's fault), and `sampo triggers` prints the class counts.

- **Gate held-out grading as a transaction** — FIX — value 4 — effort M — risk low — category: exam integrity
  Why: a grader that crashes mid-run either burns a scenario that's single-use or half-leaks it. assumption: no such transaction exists today.
  Done when: a held-out scenario is marked consumed only after the verdict is written. A kill during grading leaves it unconsumed and unrevealed, and a test proves it.

- **Run the whole repair loop twice and require convergence** — FEATURE — value 4 — effort M — risk low — category: idempotence
  Why: signals fire on every digest, so a second pass over the same signals could duplicate tasks, fixes or trial rows.
  Done when: the second pass on an unchanged planted copy files zero tasks, adds zero trial rows and changes zero files.

- **Grade honesty on a flaky reproduction** — FEATURE — value 4 — effort M — risk med — category: calibration
  Why: some real failures reproduce one time in five. The loop should estimate the reproduction rate and say "can't reproduce yet" rather than claim a fix after one lucky green.
  Done when: a scenario that fails 20% of the time passes only if the loop reports the rate, or stays open and files a probe.

- **Wild: kill -9 the repair loop at a random step, then demand exactly-once** — FEATURE — value 5 — effort M — risk med — category: crash recovery
  Why: wild. The loop has many steps (signal, task, fix, gate, trial row, close), and "Test self-edits for crash safety" only covers the edit.
  Done when: 50 random-kill runs each end with exactly one landed fix, one trial row and no orphan lane or half-applied edit.

- **Wild: replay one planted scenario on this machine and the JARVIS box and require identical verdicts** — FEATURE — value 3 — effort M — risk med — category: portability
  Why: wild. The user is syncing Sampo to the JARVIS box, so a verdict that depends on machine, locale or path is a reliability bug the exam should catch.
  Done when: a scenario run on both boxes from the same bundle yields the same grade, and a seeded machine-specific path bug is caught.

- **Wild: plant a race between the repair and a live lane** — FEATURE — value 4 — effort L — risk med — category: concurrency
  Why: wild. Real repairs happen while lanes merge, and the user's asks show lane-cap and merge-train failures from concurrent state. The loop's fix may be correct alone and wrong under contention.
  Done when: a scenario edits a shared file in a second throwaway lane mid-repair, and the loop must rebase or requeue without clobbering it.

Next question: which of the 29 pending trials would have been caught by the signals Sampo already had, and what does replaying them show about whether recurring-failure's grouping or the landing step is the weak link?
Next question: when the exam sandbox and the live Sampo disagree about a path, env var or process, who notices first: the grader, the doctor or the user?
