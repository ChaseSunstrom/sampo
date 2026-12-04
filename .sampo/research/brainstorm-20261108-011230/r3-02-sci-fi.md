# Brainstorm — lens: sci-fi

- **Test whether a clause is necessary by convergence across seeds** — FEATURE — value 4 — effort M — risk low — category: gen-0 integrity
  Why: The coverage diff checks a self-written gen-0 against the hand-written one, but nothing says which clauses are necessary and which are just style. Assumption: three independently seeded gen-0 writes with no shared context converge on the same MUST IDs when a clause is necessary. Converged clauses are kept as necessary; the rest are tagged taste and sent for review.
  Done when: on a fixture, each hand-written MUST carries a convergence count out of 3, and the defaults file lists only the clauses that converged.

- **Mine new obligations from the residual of each user correction** — FEATURE — value 4 — effort M — risk low — category: obligation discovery
  Why: Eight asks in the pack were predicted by no earlier idea, and each one had a correction behind it. Subtract what the current gen-0 would have predicted from the correction; the residual becomes a candidate MUST with the correction as its evidence.
  Done when: a correction the gen-0 already covers produces no candidate, and one it doesn't produces a candidate clause that cites the steer.

- **Attack every self-written gen-0 with a clause-lawyer** — FEATURE — value 4 — effort M — risk low — category: gen-0 integrity
  Why: Coverage by heading can be gamed: a gen-0 can name every section and still defeat its purpose. Assumption: a tool-less child can find a literal reading that passes each clause while failing its intent. The attack is run before the coverage diff, not after.
  Done when: a loophole-stuffed gen-0 that passes the heading-level coverage diff is rejected by the lawyer's report.

- **Gate the writing of gen-0 on reading spread** — FEATURE — value 4 — effort S — risk low — category: ambiguity
  Why: "Make this great" supports many readings, and gen-0 should only be written when they agree on what done looks like. Assumption: five cheap readings of the same request can be compared by their done-when lines. If they agree, write gen-0. If they split, ask the single question that separates them.
  Done when: "make this great" on a fixture returns a split verdict with one question, and "add a README section for X" returns proceed.

- **Compile gen-0 down to an axiom kernel and regenerate it** — CLEAN — value 3 — effort M — risk med — category: bootstrap
  Why: A long hand-written gen-0 hides which sections carry weight. Assumption: most sections follow from about seven axioms. Regenerating from the kernel and diffing against the original shows which axiom is missing when an obligation is lost.
  Done when: the regenerated gen-0 reaches every obligation ID of the hand one, or the diff names the missing axiom.

- **Score each clause's universality by transplanting it** — FEATURE — value 3 — effort M — risk low — category: transfer
  Why: "It carries over" needs to know which defaults hold in any project. Each gen-0 clause is transplanted into three unrelated fixture projects. A clause that is non-vacuous and passes in all three is universal. The rest stay project-local.
  Done when: each clause carries a universality count, and only clauses with a count of three or more go into the defaults file.

- **Keep the tower navigating by dead reckoning when the exam is unreachable** — FEATURE — value 3 — effort S — risk low — category: degraded operation
  Why: No GPU, no network or a stale exam should not stop the tower. Assumption: the last verified Seed plus the gap map is enough to keep working. Every output is labelled "estimated, last fixed at gen N" until the exam runs again.
  Done when: with the exam file removed, a run completes and every verdict it prints carries the estimate label and the generation it was fixed at.

- **Ask for one NEVER at launch and make it binding** — FEATURE — value 4 — effort S — risk low — category: user authority
  Why: The drift check undoes clauses that wander from gen-0, but the user has no way to put their own veto at the front. Assumption: one question at launch is cheap enough to be asked every time. The answer becomes a NEVER with the user's wording as its evidence and cannot be rewritten by any generation.
  Done when: a launch that receives an answer produces a NEVER tagged user-authored, and a later Seed that conflicts with it fails the drift check.

- **Wild: stamp each generation with the count of closed tasks, not the date** — FEATURE — value 2 — effort S — risk low — category: lineage clock
  Why: Calendar dates drift across pauses, time zones and reboots, while closed tasks only move forward. Assumption: a generation's age is better read as work done than as elapsed time. Each lineage entry records a "stardate" made of closed-task counts.
  Done when: `lineage.md` lists each generation with its closed-task stardate, and two runs with the same closes produce the same stardates.

- **Wild: stop a self-replicating probe at a fixed footprint** — FEATURE — value 2 — effort S — risk low — category: scope cap
  Why: An empty repo with a one-line brief should not make the tower grow without limit. Assumption: a probe that writes only its gen-0 and a test harness, then halts and reports why, is more useful than one that keeps going. The footprint cap is set in gen-0 and cannot be raised by any Seed.
  Done when: an empty repo with a one-line brief ends with exactly two files and a recorded stop reason, and a Seed that tries to add a third file is refused.

Next question: Which of these ideas would still hold if the hand-written gen-0 were deleted, and what would the tower prove about its own obligations then?
Next question: Does the user want the launch NEVER to be asked on every run, or only on the first run of a new project?
