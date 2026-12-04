# Brainstorm — lens: bold bets

**Bold bets: lens brainstorm**

- **Coalesce small disjoint lanes into one builder session** — FEATURE — value 5 — effort M — risk med — category: cost
  Why: 136 lanes over USD 10 hold 79% of spend, and p50 is USD 3.48. Each small lane pays its own lead turns and close paperwork. Assumption: most queued S lanes have disjoint footprints.
  Done when: five S lanes with disjoint footprints land in one train, and the bench shows total lead turns below the sum of five solo runs.

- **Route small asks to one plain session with the gates as hooks** — FEATURE — value 5 — effort M — risk med — category: cost
  Why: a sampo lane costs 3.75x plain Claude Code (goal 0.1x). Assumption: most lanes are S-class and don't need the full lane machinery.
  Done when: a 20-task S-class bench costs at most 1.2x plain Claude Code per task, with the same gates passing and landed outcomes matching.

- **Simulate the factory from the ledger before any policy ships** — FEATURE — value 5 — effort L — risk low — category: safety
  Why: T-6966's fix raised waiting spend (778 runs, USD 192 after vs 223 runs, USD 125 before), and it shipped unmeasured. Replaying the last 8 days through a candidate policy would have shown that.
  Done when: `fm replay <policy>` prints a cost and landed-count delta over the ledger, and a policy that raises replayed spend is refused by the gate.

- **Bisect cost regressions across Sampo's own commits** — PERFORMANCE — value 4 — effort M — risk low — category: cost
  Why: denied reads spiked to USD 104.62 on 2026-11-28, and the cause was not found. Cost per lane is a number the runner already records.
  Done when: a seeded commit that doubles per-lane cost is named by the bisect within four replay runs.

- **Price each landed change by its survival on trunk at day 7** — FEATURE — value 4 — effort S — risk low — category: quality
  Why: 163 escapes were found later by a FIX. Spend per lane tells the user nothing about whether the lane held.
  Done when: every landed lane gets a day-7 survival record, and the Board shows cost per surviving lane.

- **Make the builder delete before it adds** — CLEAN — value 4 — effort M — risk med — category: escapes
  Why: 4,730 gate refusals over 417 tasks, with guard spellings repeating. Assumption: many fixes add a guard where removing the failing path would do.
  Done when: on a 30-task replay of guard-heavy briefs, at least 70% of fixes have net-negative or zero diff lines, and the escape count does not rise.

- **Degrade an S lane to the plain-session path when it blows its class hour budget** — FEATURE — value 4 — effort M — risk med — category: speed
  Why: median builder-to-trunk is 42.6 h, and 20 lanes sat parked past 2 h. The user asked for work landing within the hour.
  Done when: an S lane that exceeds its class budget is re-routed to the plain path in the next runner pass, and the event is logged with the budget it broke.

- **Wild: Ship sweep rules as editor and CI lint** — FEATURE — value 4 — effort M — risk med — category: distribution
  Why: a class sweep fixes a failure class once, but nothing stops a human diff from re-creating it. Assumption: sweep rules can be exported as lint without the lead. Wild.
  Done when: `sampo lint export` installs a sweep rule in a fresh clone's CI, and a planted reintroduction fails that CI run.

- **Wild: Give each brief a decline verb with a regret score** — FEATURE — value 3 — effort S — risk low — category: intake
  Why: a builder that never starts costs nothing, but a brief that should never have been built still shows as work. Declines have no record today. Wild.
  Done when: a declined brief stores its reason, and a 30-day check reports whether the user reversed the decline.

- **Wild: Give each file a standing reviewer that has read its history** — FEATURE — value 3 — effort L — risk high — category: review
  Why: 17,344 round-2+ findings across 280 tasks, many on edge and docs. Reviewers start cold on each lane. Assumption: per-file history carries across lanes. Wild.
  Done when: a second lane touching the same file reuses that file's standing reviewer notes, and round-2+ findings on that file drop on the bench.

Next question: What share of queued lanes are S-class by footprint, and does any recorded data give a cutoff for the plain-session route?
Next question: Does the ledger hold a trusted USD ground truth for builders and fixers, given that only reviews and pilot fixes record cost today?
