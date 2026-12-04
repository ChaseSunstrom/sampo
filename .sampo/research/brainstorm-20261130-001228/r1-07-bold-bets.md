# Brainstorm — lens: bold bets

- **Turn LOW findings into codemods, not fix rounds** — FEATURE — value 5 — effort M — risk low — category: review economy
  Why: LOW findings are 65% of all findings, and 17,344 round-2+ findings include docs/CHANGELOG 2,964 and unswept siblings 921. Each is a mechanical edit that currently costs a fixer turn. Assumption: most of these match a small set of repeatable rules.
  Done when: replaying the last 30 days of findings, at least 60% of LOW findings are resolved by a rule or codemod with zero model tokens, and the suite stays green.

- **Sweep a whole class with one codemod, then send only the residue to lanes** — FEATURE — value 5 — effort L — risk med — category: batch work
  Why: the steer asks for huge batch tasks. One brief can name a class (a renamed helper, a guard spelling, a changed signature). A deterministic transform applies it across files in one pass, and only files the transform can't handle go to parallel Haiku lanes that land in one train.
  Done when: a class change across at least 200 files lands in one train within 2 hours, with at most 10% of files needing a model turn.

- **Require a machine-checkable behavior certificate with every patch** — FEATURE — value 5 — effort L — risk med — category: quality gate
  Why: the one-shot rate is 34.6%, 2,417 lens runs were paid, and 163 escapes were mostly cases no test covered. The builder must ship a generated property or differential test derived from the brief's Done-when. The gate runs it mechanically, and reviewers read only the exceptions. This also gives the cold reviewer a check: seed known-bad diffs and see whether its verdict flips.
  Done when: on ten recent lanes the certificate gate catches every defect the review lenses caught, past escapes reproduce as failing certificates, and median review rounds fall on the replayed set.

- **Review only what changed in behavior, using a differential oracle against trunk** — FEATURE — value 4 — effort M — risk low — category: review economy
  Why: 381 paid re-reviews ran all 5 lenses for USD 322.82, though most deltas are small. Record inputs from existing tests and traces, run old and new code on them, and send only observed behavior changes to reviewers.
  Done when: a delta re-review skips lenses whose differential set is empty, and its verdict matches a full review on the replayed set.

- **Schedule lanes by predicted file collision, not by queue order** — PERFORMANCE — value 3 — effort M — risk low — category: scheduling
  Why: ready wait is 36.8% of task hours with a median of 19.8 h, and 4+ tasks were executing during 213 of 226 long waits. Assumption: footprints from the brief predict merge conflicts well enough to order lanes so they don't block each other.
  Done when: predicted overlap matches actual conflicts with at least 80% precision on history, and median ready wait falls on a replayed backlog.

- **Onboard any repo to a measured baseline in one hour** — FEATURE — value 4 — effort M — risk low — category: generality
  Why: the standing intent asks for any repo and language, and gates are still set up by hand. A fresh clone should produce a green baseline, an inferred verify command, and one landed sweep with its cost recorded.
  Done when: on a fixture set of unfamiliar repos, each reaches a green baseline with a non-empty verify selection and one landed sweep, all within 60 minutes.

- **Optimize the builder brief like a compiler against replayed past tasks** — FEATURE — value 4 — effort L — risk med — category: prompt economy
  Why: showing a lesson makes no measurable difference (33.7% vs 36.3%), so intuition-written briefs aren't paying off. Score candidate briefs on past tasks with cost and one-shot rate as the objective, and keep the winner per task class.
  Done when: the optimized brief beats the current one on held-out past tasks for one-shot rate, at equal or lower token cost.

- **Wild: Breed the bugs before they happen** — FEATURE — value 4 — effort M — risk med — category: escape prevention
  Why: about 208 of 307 WHY-NOT-CAUGHT lines say no test covered the case, and tests only scan literal guard spellings. Overnight, a cheap local model mutates landed code (flip a condition, drop a guard, swap a sibling call). Each surviving mutant becomes a filed test task.
  Done when: mutation survival on the top 10 modules drops, and every survivor is either tested or recorded as n/a with a reason.

- **Wild: Synthesize the fix from ten past fixes of the same class** — FEATURE — value 3 — effort L — risk high — category: class-level repair
  Why: the steer asks for class-level fixes. Mine the ledger for repeated fix shapes (re-implemented helpers 443, untested claims 740), infer a rewrite template from the examples, and check it with the test suite before proposing it.
  Done when: a synthesized template reproduces at least 5 of 10 held-out past fixes of that class, and every reproduced fix passes its tests unchanged.

- **Wild: Sell each lane a cost-and-risk quote before it starts** — FEATURE — value 3 — effort M — risk low — category: planning
  Why: builders can't see cost until after they spend it, and per-lane cost ranges from USD 3.48 at p50 to USD 64 at p99. A quote built from the brief's footprint, class history and predicted rounds lets the lead refuse, shrink or sweep-batch a lane before any model turn.
  Done when: quoted cost falls within 2× of actual cost for at least 70% of landed lanes in a replay, and the lead acts on any quote over the per-lane cap.

- **Wild: Keep a fleet-wide ledger of fixes that never regressed** — FEATURE — value 3 — effort M — risk med — category: learning
  Why: a fix shape that has landed and survived for weeks is a safer template than one that landed yesterday. Track survival per fix shape across repos so trusted shapes get fast-path review.
  Done when: fast-path review is used only for shapes with a recorded survival period above a set threshold, and the escape rate on fast-path lanes stays at or below the baseline.

Next question: Which fix shapes already land on trunk with no review round at all, and does the codemod or certificate route cover them before the model turns are spent?
Next question: For the sweep and codemod routes, does any class of file need human judgment the transform can't check, and how would the factory know to stop before it lands the wrong edit?
