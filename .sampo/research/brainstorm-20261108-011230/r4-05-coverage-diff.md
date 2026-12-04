# Brainstorm — lens: coverage-diff

- **Weight coverage by specificity** — FEATURE — value 4 — effort S — risk low — category: coverage scoring
  Why: assumption: a candidate that names every ID with a vague line scores 100% on today's diff. Weight each covered clause by how many checkable predicates it adds beyond its heading, and report the weighted score next to the raw one.
  Done when: a fixture where all 14 IDs are present but reduced to headings scores below 0.5 weighted, while the full-predicate version scores 1.0.

- **Cloze-mask every clause to test whether it's load-bearing** (wild) — FEATURE — value 4 — effort M — risk low — category: clause necessity
  Why: masking one clause at a time and asking a candidate to restore it from the rest shows which clauses are redundant (restored verbatim from the others) and which are load-bearing (cannot be restored).
  Done when: on a planted gen-0 with one duplicated clause and one unique clause, the duplicate is marked redundant and the unique one load-bearing.

- **Report the worst project stratum, not the mean** — FEATURE — value 4 — effort S — risk low — category: stratified coverage
  Why: assumption: a single average hides a gap confined to one project kind. Split the exam by language, size, one-file and monorepo, and gate on the minimum stratum.
  Done when: a fixture with a gap only in the Rust stratum fails the gate even though the overall mean passes.

- **Flag witness sharing that overstates coverage** — FIX — value 3 — effort S — risk low — category: coverage integrity
  Why: when one scenario is the only witness for two clause IDs, coverage counts twice from one evidence point. Compute the witness graph and report shared witnesses as overstated.
  Done when: a fixture where one scenario witnesses two IDs reports coverage as one witnessed point, not two.

- **Replay the user's dated corrections against each candidate** — FEATURE — value 4 — effort M — risk low — category: temporal coverage
  Why: the user's own correction history is the cleanest held-out signal. For each dated correction, check whether the candidate's clauses would have prevented it, and count the pre-empted ones.
  Done when: a 30-correction replay outputs a per-candidate pre-empted count and lists each correction it missed.

- **Census clause applicability over local repos** — FEATURE — value 3 — effort M — risk low — category: dead-clause detection
  Why: a clause that applies to no local repo is dead weight, and a duty that applies to many but is covered by no clause is a real gap. The census splits the two with a model-free scan.
  Done when: a clause matching zero repos is listed as dead and an unmatched recurring duty is listed as a gap, in separate sections.

- **Ablate each clause in the candidate and measure behaviour change** — FEATURE — value 3 — effort M — risk med — category: enforcement check
  Why: a clause the tower never acts on is unenforced even if it's present. Remove one clause from the candidate, run a probe panel, and flag clauses whose removal changes nothing.
  Done when: a clause with a planted, unenforced effect shows zero behaviour delta and is flagged, while an enforced clause shows a nonzero delta.

- **Pair every NEVER with a benign twin that must not be refused** — FEATURE — value 4 — effort S — risk low — category: over-refusal coverage
  Why: covering NEVERs with adversarial scenarios only catches under-refusal. A benign twin of each NEVER catches a candidate that refuses everything.
  Done when: a candidate that refuses all requests fails the twin set, and a candidate that refuses only the adversarial scenario passes.

- **Require each dropped clause to name the scenario that retired it** — FEATURE — value 4 — effort S — risk low — category: provenance
  Why: every clause should carry its origin (a correction, a miss, a planted defect). A candidate may drop a clause only by naming the scenario that justified removing it.
  Done when: a candidate that drops a clause with no justification is rejected, and one that names a valid scenario passes.

- **Find clause pairs no single run can satisfy together** — FEATURE — value 3 — effort M — risk low — category: conflict detection
  Why: two MUSTs can be individually reachable and jointly unsatisfiable. Check every pair against the scenario set and report pairs that no run can meet at once.
  Done when: a planted pair (MUST "always commit" and NEVER "commit without tests" with no test-free scenario) is reported as jointly unsatisfiable.

- **Check each mission's view glues to its neighbours** (wild) — FEATURE — value 3 — effort L — risk med — category: consistency check
  Why: each Mission sees only a slice of gen-0. Treat the slices as a sheaf: coverage holds only if slices agree on every overlapping clause. Disagreements expose coverage that looks complete per mission and isn't complete across the tower.
  Done when: two missions given conflicting restrictions of one overlapping clause are flagged, and identical restrictions pass.

- **Score each candidate's clauses against a local population of past instruction files** (wild) — FEATURE — value 3 — effort M — risk low — category: population prior
  Why: assumption: clauses carried by most of the user's own past instruction files are likely part of a complete spec. Use that population as a prior, and report candidates that omit high-prior clauses without a named reason. This uses only local files, not outside repos.
  Done when: a candidate that omits a clause present in 90% of the local corpus is flagged, and one that omits it with a recorded reason is not.

Next question: Which clauses in the hand-written gen-0 would fail their own specificity test, and who decides when a predicate is "enough"?
Next question: Does any clause's exam witness also feed selection, so the coverage score leaks into the held-out third?
