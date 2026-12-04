# Brainstorm — lens: huge batch tasks: one brief sweeping a whole subsystem or class, built in parallel lanes, landed in one train within hours

- **Shard a class brief into footprint-disjoint lanes** — FEATURE — value 5 — effort M — risk med — category: batch sweep
  Why: a sweep's lanes collide on shared files. The ledger shows 1,360 forced lease drops and 1,060 lease blocks, so parallel lanes fight over the same paths. Assumption: sharding by the import graph's connected components can keep most sweeps disjoint.
  Done when: a 40-file sweep splits into lanes with zero shared paths, and the run records zero lease drops.

- **Canary one site, then fan out the class** — PERFORMANCE — value 5 — effort M — risk low — category: batch sweep
  Why: 723 of 955 fix rounds were followed by another changes_asked, and one-shot is 34.6%. A canary lane on one representative site can fix the template before the other lanes start.
  Done when: fan-out starts only after the canary lands, and fan-out lanes' first-pass rate is at least the canary's.

- **Dispatch a whole sweep in one lead turn** — PERFORMANCE — value 5 — effort S — risk low — category: lead turns
  Why: the lead is 71% of priced spend, and each tool result costs a full re-read of about 130k of context. A 40-lane sweep should cost the lead a few turns, not one per lane per round.
  Done when: a 40-lane sweep uses 10 or fewer lead turns in total, against about 20 per lane today.

- **Run the whole-tree gates once per train, not once per lane** — PERFORMANCE — value 5 — effort M — risk med — category: verify pooling
  Why: 95 lane_train_red and 100 postmerge_inherited escapes come from whole-tree classes running after merge, and SHAPE_WALL_S=900 defers them. Land trains total 290.
  Done when: a 30-lane sweep runs each whole-tree gate once, and its total verify wall time is under twice one lane's.

- **Define a sweep as a predicate that must reach zero** — FEATURE — value 4 — effort S — risk low — category: done criteria
  Why: 913 of 941 fix rounds ran no test, and "unswept siblings/callers" produced 921 round-2 findings. A grep or AST predicate in the brief makes "done" measurable on trunk.
  Done when: a sweep whose predicate still matches after landing reopens itself with the surviving sites listed.

- **Land a sweep as one train with an offender named on failure** — RELIABILITY — value 4 — effort M — risk med — category: land train
  Why: partial trunk red after a batch leaves the whole class half-migrated. Land trains already carry every ready lane, but nothing pins a red result to one lane.
  Done when: one bad lane out of 30 holds the train, lands the other 29 in a sub-train, and the Board names the offender.

- **Share a sweep rule card instead of a full brief per lane** — PERFORMANCE — value 4 — effort M — risk low — category: context cost
  Why: subagents re-read about 55k each, and thinking re-reads cost 451M. Most of each lane's context repeats the same rule text.
  Done when: a 40-lane sweep's median input tokens per lane fall by at least half against per-lane full briefs, measured in the usage rows (T-8635).

- **Review the canary, then sample the fan-out** — PERFORMANCE — value 4 — effort M — risk med — category: review cost
  Why: 381 paid re-reviews ran all five lenses (USD 322.82), though most deltas were small. Reviewing every lane in a repeated pattern repeats the same verdict.
  Done when: in a 40-lane sweep, review spend per lane is at most a fifth of the baseline, and sampled lanes match the full-review verdict.

- **Write a one-line sweep receipt for the morning** — DELIGHT — value 3 — effort S — risk low — category: observability
  Why: builder-to-trunk median is 42.6 h, and users have no single view of a class moving. A receipt shows the class, the predicate count, and the train.
  Done when: each finished sweep writes one line on the Board with its class, starting and ending predicate counts, and train id.

- **Wild: Tide-sweeps that pick the class from the escape ledger** — FEATURE — value 5 — effort L — risk med — category: autonomous sweeps
  Why: 163 escapes were found late by review lenses, not tests. Assumption: the escape ledger's most common class makes the best nightly target.
  Done when: a nightly run selects one class from the ledger, lands it in one train, and leaves a receipt before the user's next session.

- **Wild: Infer a sweep rule from a canary diff and check it against labelled sites** — FEATURE — value 4 — effort L — risk high — category: codemod synthesis
  Why: builders hand-write each site, and the same change is repeated across lanes. Assumption: one worked example generalises to most sites in the same class.
  Done when: a rule inferred from one canary matches at least 90% of human-labelled sites in a held-out set, and every mismatch is listed.

- **Wild: Sweep a guard's spellings by generating its mutants** — RELIABILITY — value 4 — effort M — risk low — category: test generation
  Why: tests scan only literal guard spellings, and the parser-made spellings escaped 7 times. Mutating the spellings in one batch covers the whole class.
  Done when: the guard-spelling escape count in the ledger drops to zero over the next 30 days.

Next question: What share of the 4,730 gate refusals falls on the 64 repeat tasks, and how many of those refusals belong to a class one sweep brief could have covered?
