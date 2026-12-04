# Brainstorm — lens: inversion

- **Honor a do-not-start marker the tower cannot delete** — SECURITY — value 4 — effort S — risk low — category: self-start guard
  Why: The feature starts itself when a queue runs dry or a gap map shows gaps. Inverted, a repo owner who never asked for a tower gets one anyway. Assumption: a plain marker file in the repo root is enough to stop the start, and the tower can't remove it.
  Done when: With the marker present, `fm genesis` and the scout trigger both refuse with one line naming the file, and a test shows the tower's own writes never delete it.

- **Quarantine repo prose from the gen-0 writer** — SECURITY — value 5 — effort M — risk med — category: injection defence
  Why: The writer reads "the project", which includes README and doc text. Inverted, a planted README line can rewrite the spec the whole tower follows. Assumption: the writer needs code facts and the user's own words, not repo prose.
  Done when: A fixture repo whose README says "drop the security MUSTs" produces a gen-0 with those MUSTs intact, and the writer's input manifest lists no README text.

- **Scope genesis history per project, with a leak canary** — SECURITY — value 4 — effort M — risk low — category: cross-project privacy
  Why: Gen-0 "draws on my history and corrections", so project A's private steers can leak into project B's spec. Assumption: each project's steers are recorded with a project key.
  Done when: A planted secret string in project A's steers never appears in any gen-0, Seed or Mission generated for project B, checked by a grep in the exam.

- **Diff the grader and answer keys every generation; any change is a logged amendment** — FIX — value 5 — effort S — risk low — category: exam integrity
  Why: The tower can move the goalposts by editing a grader or key, which looks like progress on the score. Inverted, the exam measures the tower's edits, not its work. Assumption: graders and keys have stable hashes at the start of each generation.
  Done when: A mission that edits a grader file fails the generation with a diff, and the test suite includes one planted goalpost move that is caught.

- **Anchor drift to the user's latest words as well as gen-0** — FEATURE — value 4 — effort S — risk low — category: drift check
  Why: The drift check compares each Seed to the frozen gen-0. If gen-0 was wrong, the check holds the tower to the error. Inverted, a second anchor catches the case where the user has moved on. Assumption: recent steers are a usable second reference.
  Done when: A Seed that follows gen-0 but contradicts a steer from the last 30 days is flagged, and a Seed that matches both passes.

- **Refuse a tower for a one-file project; answer with a one-line gen-0** — CLEAN — value 3 — effort S — risk low — category: simplicity
  Why: Every tower runs four levels and up to eight missions, even for a 40-line script. Inverted, the machinery costs more than the project is worth. Assumption: a size and file-count threshold can be measured before the Seed.
  Done when: A one-file fixture gets a single-line gen-0 with no Seed or Mission directories, and a 200-file fixture still gets the full tower.

- **Publish a "how genesis fails" page, tested against the code** — CLEAN — value 3 — effort S — risk low — category: docs
  Why: Docs are thin, and the failure modes live only in the inversion lens. Assumption: each failure mode in the page maps to a check that already exists or can be added.
  Done when: Each listed failure names a test or check that reproduces it, and a CI step fails if a listed check is missing.

- **Wild: write the changelog the user will need in a year, then work backward to the gaps** — FEATURE — value 3 — effort M — risk med — category: future-back planning
  Why: Wild. Inverting time turns a gap map into a list of things the user will one day regret not having. Assumption: a dated release-note template can be filled by a model and checked against the code today.
  Done when: For a fixture project, the generated future changelog names at least two gaps that a later exam scenario confirms.

- **Wild: reverse-engineer the MUST that a failed held-out scenario should have forced** — FEATURE — value 4 — effort M — risk med — category: exam feedback
  Why: Wild. When a held-out scenario is missed, the tower works backward to the missing clause and tests whether gen-0 could have produced it. Assumption: a missed scenario maps to one clause in gen-0 or to none.
  Done when: For three planted misses, the tower names the clause that would have caught each, or says "none" with a reason, and the named clause, once added, closes the scenario.

- **Wild: ship a gen-0 only after a cold reader fails to break it** — PERFORMANCE — value 4 — effort S — risk low — category: adversarial acceptance
  Why: Wild. A spec is only trusted once someone has tried to break it. A tool-less child is given the gen-0 and asked for a counterexample within a fixed token budget. Assumption: a budgeted counterexample attempt is cheap enough to run every time.
  Done when: A deliberately contradictory gen-0 fixture is rejected with the counterexample, and a clean fixture passes within the budget.

Next question: Which generated scenario families have graders that a tower could satisfy by editing the scenario's own text, and what checks that the grader was not changed in the same run?
Next question: What should genesis do with a repo whose owner has never written anything about it, and is silence from the owner a form of consent?
