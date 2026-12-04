# Brainstorm — lens: huge batch tasks: one brief sweeping a whole subsystem or class, built in parallel lanes, landed in one train within hours

- **Cap a sweep at two review rounds in total** — PERFORMANCE — value 5 — effort M — risk med — category: review rounds
  Why: The standing intent allows at most 2 review rounds, but 723 of 955 changes-asked rounds were followed by another, and 381 paid re-reviews ran all five lenses (USD 322.82). Assumption: a sweep's residue can go to a named list for a person after round 2.
  Done when: A 40-site fixture sweep reaches a terminal state with at most 2 review rounds summed across all its lanes, and any leftover sites appear as one named list.

- **Review a sweep by file group, not by lane** — PERFORMANCE — value 4 — effort M — risk low — category: review cost
  Why: 310 new-tip reviews cost USD 171.12, and each lane pays for its own five lenses even when 30 lanes touch the same mechanical edit. Assumption: sites in one directory share enough context for one reviewer session to judge them together.
  Done when: A 30-lane sweep runs at most one reviewer session per file group and at most five lens runs in total, and every site still gets a per-site verdict.

- **Share one verify cache across a sweep, keyed by base tree plus lane diff** — PERFORMANCE — value 5 — effort M — risk low — category: verify cost
  Why: Whole-tree classes such as test_docs and test_map_room run again for each lane, and the 100 postmerge_inherited escapes show they are slow and split. Assumption: most of a sweep's lanes share one base tree, so the untouched suites can be paid once.
  Done when: A 20-lane fixture runs each whole-tree gate once per train, counted in the gate log, and the verdicts match the unshared run.

- **Generate the docs and CHANGELOG sites from the rule** — FEATURE — value 4 — effort S — risk low — category: docs sweep
  Why: docs/CHANGELOG is 2,964 of the 17,344 round-2+ findings, and these sites are mechanical once the symbol is known. Assumption: a grep of the renamed symbol finds nearly every doc reference.
  Done when: A rename sweep on the fixture repo lands with zero docs or CHANGELOG findings in review.

- **Close the sweep footprint over callers before any lane is cut** — FIX — value 5 — effort M — risk low — category: footprint
  Why: 921 round-2 findings were unswept siblings or callers, and the import graph already drives the affected-test set (T-8455). Assumption: static imports cover most call sites in the user's languages; dynamic dispatch will still escape.
  Done when: Renaming a symbol with three external callers puts all three call sites into the planned lanes before any lane starts.

- **Give a sweep's residue to one fixer pass with a scratch test run** — FEATURE — value 4 — effort M — risk med — category: fix rounds
  Why: 913 of 941 fix rounds ran no test, and 64 tasks hold 72% of gate refusals, each one repeated on every retry. Assumption: one fixer session that sees all residue sites can reuse context across them.
  Done when: A sweep with ten residue sites gets one fixer session, and its report gives a test result for each site.

- **Ship each sweep's rule as a permanent lint** — FEATURE — value 5 — effort S — risk low — category: class prevention
  Why: The wanted outcome is a class that cannot come back, not an instance fix, and a landed sweep's rule is already a checkable predicate. Assumption: most sweep rules can be written as a lint without a model.
  Done when: After a sweep lands, a fresh copy of an old pattern in a fixture file fails the lint with the rule's name.

- **Land a sweep in halves and price the tail as a choice** — FEATURE — value 3 — effort M — risk low — category: sweep planning — wild
  Why: A sweep quotes its cost before it starts, but the user never sees the cost of finishing the last 40% once the first 60% has landed. Assumption: the user will stop a sweep early if the tail's odds are poor.
  Done when: After the first train lands, the Board shows the tail's sites, estimated cost and one-shot odds, and the tail waits for an explicit go.

- **Walk a sweep outward from the escapes** — FEATURE — value 3 — effort L — risk med — category: escape search — wild
  Why: 163 escapes were caught late by review rather than tests, and the escape ledger already names real defects. Assumption: the defect's call graph predicts where the same class is still hiding.
  Done when: For a past escape in the fixture, the sweep's first set of sites contains the known defect site and every later site has a path back to an escape.

- **Prove each site in a sweep is necessary by reverting it alone** — SECURITY — value 3 — effort M — risk low — category: churn control — wild
  Why: A broad sweep can land sites that change nothing observable, and each one costs review and risk. Assumption: a site that changes no test or behaviour when reverted alone is churn.
  Done when: A fixture sweep with one deliberately redundant site flags that site as unnecessary, and the sweep lands without it.

- **Dry-census a sweep rule across the user's other repos before the first lane** — FEATURE — value 3 — effort M — risk low — category: cross-repo — wild
  Why: The pack asks whether cross-repo landing would ever have been wanted, and a read-only census answers the cheaper question first. Assumption: the user has other repos with the same idioms.
  Done when: The sweep quote lists per-repo site counts from a read-only census before any lane starts.

Next question: Of the 17,344 round-2+ findings, how many sit on sites a rule could have named before fan-out, and would a rule-first pass have caught them?
Next question: Which sweeps in the ledger ran on repos where the import graph misses edges (dynamic dispatch, generated code), and what did their residue look like?
