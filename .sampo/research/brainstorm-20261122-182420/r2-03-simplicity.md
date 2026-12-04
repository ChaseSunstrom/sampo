# Brainstorm — lens: simplicity

- **Ablate stages on 10% of lanes and sunset what catches nothing** — FEATURE — value 5 — effort M — risk med — category: simplicity
  Why: wild. Replaces the standing belief that every stage earns its cost. Each lane is randomly assigned to skip one stage (a lens, the rival read, one audit, the hook bench), and post-merge reds, reverts and escapes are compared with the control group. A stage whose catch rate per token is indistinguishable from zero after N lanes is deleted. Today's stages were added after incidents and none has ever been priced. Expected: 20-30% of the ~1.5M tokens per lane is stage overhead with no measurable catch (assumption).
  Done when: `sampo ablate report` prints catches, tokens and escapes per stage for at least 200 ablated lanes, and one stage is removed from the pipeline by that report alone.

- **Bounce conflicts to the author and delete the resolver** — FIX — value 4 — effort M — risk low — category: land
  Why: the resolver gave up 18 times today, so lanes waited on a person. It is a cold model reading a diff its author understood. Replace it with a "rebase needed" reply into the builder's own session, or a fresh builder given the same brief plus the new base (the lane is small, so a rerun is cheaper than a merge). The actor and its two-tries logic go away.
  Done when: a seeded conflicting lane lands with no resolver process and no person, and the resolver module is removed.

- **Retry fresh instead of repairing in the old context** — FEATURE — value 4 — effort M — risk med — category: review
  Why: assumption: a fix round resumes a builder carrying ~778k tokens of history and costs a lead relay. Replace it with a new builder given brief + findings + the failing diff, in a clean cache. It starts small, and the brief gets the findings. Review rounds average 1.64 per lane, so this path runs often.
  Done when: an A/B over 30 changes-needed lanes shows lower tokens per fix round and an equal or better second-review pass rate.

- **Make direct trunk commits impossible except through the gate** — SECURITY — value 5 — effort M — risk med — category: ship
  Why: the push hold re-judged the same 20 direct commits for ~66 min per ship, and no push has reached main in 2 days. Install a ref/pre-commit gate so a commit reaches trunk only with a recorded gate receipt for its sha. The ship then checks receipts and the self-gate re-judge stage is deleted.
  Done when: a hand commit without a receipt is refused, and a ship with 20 receipted commits spends under 1 minute in prepare and hold.

- **Return replies through a typed tool call and delete the text parsers** — FIX — value 4 — effort M — risk low — category: reliability
  Why: a parse bug lost every pilot verdict for hours. T-6028, T-6011 and the JSON-line mismatch are one bug class. Reviewers, builders and the pilot answer by calling `sampo reply --schema X` with validated arguments, so there is no prose format left to contradict.
  Done when: the auditrun, pilotsig and builder-report parsers are removed and a replay of 100 old runs yields 100 verdicts.

- **Derive docs from code and delete the docs-impact close gate** — CLEAN — value 4 — effort M — risk low — category: docs
  Why: close gates refused for docs-impact naming a bare file, and ~49 lanes waited for a hand close. If the CLI reference, hook list and card index are generated and diff-checked in CI, the gate has nothing left to judge by hand.
  Done when: a lane touching a documented command closes with no docs-impact field, and CI fails on stale generated docs.

- **Pick ceremony from the touched paths, not the plan's words** — FIX — value 4 — effort S — risk low — category: plan gate
  Why: plan gates refuse wording like "publish" and "merge", which triggers rival reads and re-planning turns in the lead. Delete the lexical triggers and derive one-way or risky status from the diff's paths (hook, guard, ship, state-write) after the build.
  Done when: no plan is refused for a word, and rival reads are triggered only by path class, with the same security-path coverage in a test.

- **Run the lifecycle as a Makefile of file targets** — FEATURE — value 4 — effort L — risk high — category: architecture
  Why: wild. The pipeline is a dependency graph (brief, diff, review verdicts, land receipt, verify receipt, push receipt) kept in ledgers and about a dozen locks. If each artifact is a file target, make-style rules give scheduling, skip-if-fresh, restart after reboot and parallelism with no new code. It replaces the restart-safe machinery proposed piecemeal elsewhere.
  Done when: killing the machine mid-train and running `sampo make` resumes with zero repeated work, shown by a test.

- **Reject pipeline changes that don't remove a stage when they tie** — CLEAN — value 3 — effort S — risk low — category: governance
  Why: wild. Dozens of cost fixes left tokens per lane flat (-5%, +2%, +3%), so complexity only grows. Any pipeline change must show a win on tokens per lane, or be neutral and net-delete code or a stage. The ratchet counts stages, locks and ledgers, not only lines.
  Done when: the merge gate reports a stage and lock count, and a seeded additive no-win change is refused.

- **Replace the five pipelines' separate locks and caps with one job queue** — CLEAN — value 4 — effort L — risk high — category: architecture
  Why: pilot, land, verify, ship and resolver each have their own lock, cap (3600 s, 7200 s, 2 tries) and failure handling. The ship-versus-verify priority inversion exists because they don't share a scheduler. Make each a job type in one queue with priority and one retry policy.
  Done when: the suite-slot and land-lock files are gone and a ship preempts a verify without special-case code.

- **Give the lead a task-file view and nothing else** — CLEAN — value 3 — effort M — risk med — category: lead context
  Why: assumption: the lead's 180k cache per turn includes tool and CLI descriptions it never uses in a lane. One task file replaces `task new` + PLANS.json + brief render + evidence ledger + report as the lead's whole surface (append-only sections).
  Done when: a median lead turn reads under 60k tokens of cache with no loss in landed lanes per day.

- **Land trivial lanes with no builder, brief or review** — FEATURE — value 3 — effort S — risk med — category: janitor path
  Why: wild. Typos, doc edits and version bumps cost ~1.5M tokens like any other lane. A janitor path runs a local model or a script, then the gate, and lands the result with the lead seeing only a digest line.
  Done when: 20 trivial changes land with zero Claude tokens and zero post-merge reds.

Next question: which of today's stages has the highest cost and zero logged catches, and can the ablation rig answer that from existing ledgers without running new lanes?
Next question: how many of the 123 cards, locks and ledger files are read by nothing at all, measured over a week of real runs?
