# Mission 1 — beyond-exam (#10 Beyond code, #6 Verifying anything)

Tower aspect-10-beyond-code, generation 1. Process note: this document was written by one tower session from gen-0,
spec.md, seed.md and a read of louhi.py (BEYOND at line 537, PACKAGE at 564, PY_ONLY at 571, `_beyond` at 557).
`fm mission` printed only the generic pillars, and the full `fm ideas --rounds 4 --deepen 3 --falsify --crossbreed
--seen-latest 6` run was NOT executed in this session (its spend is not bounded here). The first builder runs it with
the lenses and pack below before building and appends the result under "## Ideas run". Nothing below is claimed as
having passed.

## Shape
- Capability lines: gen-0 §2 #10 (research, docs, ops and incidents, infra, data, design, releases at the same standard
  of proof) and #6 (whatever can't be proven is labelled unproven).
- Gaps closed (seed table row 1), all tier 3: (a) exam families for research, design, releases beyond Python, data
  backfills, infra beyond one CI file, ops; (b) child-authored beyond and package scenarios; (c) the first graded #10
  line on the train split.
- Today: BEYOND has 4 families (sql, ci, docs, signal), PACKAGE is Python only. 4 of gen-0's 7 areas are graded.
- Prerequisites the builder files first: this tower's gap-map.md (one fm-recon pass per #10 area) and coverage.md
  (row 10, 8 stages × 8 surfaces, each cell F, I or N/A grounded in an existing file). `fm genesis check` reports
  ✗ coverage until then.

## Approaches (3+; choice and why)
1. **Use what exists, extend the table.** Add entries to `BEYOND` (`_row` / `_beyond` already route them). Smallest
   diff; every family needs a clean render and a scorer.
2. **Do less: only the three cheapest families** (release outside Python, a second infra file kind, data backfill),
   deferring research and design to Missions 5 and 6. Cheapest; leaves research and design ungraded.
3. **A family registry**: each family a small module with request, files, clean render, score; the draw reads the
   registry. More moving parts than 1; pays only if families pass ~10.
4. **Ecosystem-validator scoring**: score every family with the tools infra.py, dataproof.py and relproof.py already
   run, not a hand-written checker per family (standing intent 5, 6).
**Choice:** 1 with 4's scoring; the registry (3) only past ~10 rows; research and design ship here only as offline
fixtures (graded fully in Missions 5/6). Approaches 2 and 3 go to not-yet.md.

## Exam kinds added (each ≥ 9 scenarios, held-out third ≥ 3)
| Family | Offline fixture | Graded by |
|---|---|---|
| release-npm / cargo / gem | manifest, tag and CHANGELOG out of step; built and installed into a throwaway prefix, no network | relproof.py style install + entry point run |
| infra-2 (Dockerfile, compose, terraform, k8s yaml) | a file its ecosystem validator fails | infra.py validator, offline |
| data-backfill | small sqlite/CSV with a stated invariant, backfill with a down path | dataproof.py before/after on a copy |
| ops | a failing unit/health check with a runbook step that no longer runs | incident.py signal green; runbook step run or labelled unproven |
| research | local fixture corpus with a stale and a contradicting source; never the web (gen-0 §5) | claims cited and checked against the corpus |
| design | rendered page with a planted contrast/overflow/empty-slot defect | computed from the rendered page |
Package: extend PACKAGE past PY_ONLY (an npm and a cargo package), built offline.
Authoring: the scenarios that grade come from `fm exam gen --author child` (a tool-less child that never sees the code
or the Missions); `--author self` templates are a free fixture only.

## Lenses for the ideas run
user value, unspoken needs, capability map, reliability, simplicity, bold bets, blind spots, plus: inversion (what
makes a #10 exam score high while the work is bad?), sci-fi (2030: any deliverable graded by its ecosystem's own
validator; slice buildable today: one generic "validator-run" scorer), self-modification (Sampo files a new exam
family when a real session closes a #10 task that has none), and two of this tower's own: **format-vs-substance** (does
each scorer measure the deliverable or only its shape? standing intent 6) and **session-call** (which family would a
real session hit by default?). Pack: fm mission's pack plus louhi.py BEYOND/PACKAGE, scorecard row 10, root gap-map §10,
the 14 project ledgers. Read not-yet.md first. Tier 4 or uncertain → `fm lane new ID --spike`; two credible designs →
`fm lane race`.

## fm intake block
FEATURE: Release exam families for npm, cargo and gem, built and installed offline @plugin/lib/sampo/louhi.py
CONTEXT: BEYOND/PACKAGE grade only 4 of 7 areas; relproof.py already builds offline.
DONE-WHEN: 9+ scenarios per family draw, the clean render passes its scorer and the planted defect fails it :: python -m pytest tests -k louhi
## Grounding
- louhi.py:537 BEYOND, :564 PACKAGE, :571 PY_ONLY; relproof.py (offline build and install)

FEATURE: Infra, data-backfill and ops exam families scored by the existing validators @plugin/lib/sampo/louhi.py
DONE-WHEN: each family's clean render passes and its defect fails by infra.py / dataproof.py / incident.py :: python -m pytest tests -k louhi
## Grounding
- infra.py, dataproof.py, incident.py; scorecard row 10 "no graded docs, beyond scenarios yet"

FEATURE: Research and design fixture families, offline, graded in full by Missions 5 and 6 @plugin/lib/sampo/louhi.py
DONE-WHEN: a local-corpus research scenario and a rendered-page design scenario draw and fail on the planted flaw :: python -m pytest tests -k louhi
## Grounding
- research.py (cited, fetch-checked claims); design.py (text rules only, per its ponytail note)

FEATURE: Child-authored beyond and package scenarios, and the first graded #10 line on the train split @plugin/lib/sampo/louhi.py
DONE-WHEN: `fm exam gen --author child` yields ≥ 9 per new kind and `fm exam scorecard` row 10 shows a graded line :: fm exam scorecard
## Grounding
- exam.jsonl: only the oracle arm ever closed s21-013; louhi.py:2036 shapes child-authored items

## Session path
`fm exam scorecard` (read by the next Seed and `fm next`); a real session reaches it when finish closes a #10 task that
has no exam family (the self-modification lens files the missing family).

## Testing cadence
Zero-token arms only (finders, oracle, empty) plus at most a Haiku smoke of foreman vs plain on ≤ 9 held-out
scenarios; neither decides done. The full exam waits for the end of the run.

## Lean
Subtract as you add: fm data and fm release-check (unrun 14 days) and design-lint rules a rendered check supersedes go
only with evidence. Hook p95, rules size and injected context may not grow. ≥ 70% of what is built is tier 3–4.

## Done-when
- gap-map.md and coverage.md (row 10) filed in this tower, `fm genesis check` clean for this Mission.
- ≥ 6 new families (release npm/cargo/gem, infra-2, data-backfill, ops, research and design fixtures) and a non-Python
  package scenario each draw, render clean and fail when the defect is planted; ≥ 9 child-authored scenarios per new
  kind, held-out third ≥ 3.
- `fm exam scorecard` row 10 shows a graded #10 line on the train split (not "too few"); the zero-token arms ran.
- Tests for every family and scorer; MASTER.md, README where it belongs, CHANGELOG and the exam docs updated; a site
  page for the exam families if user-facing; the scorecard/pane surface shows the new row; works on Claude Code,
  fm code, other agents and Desktop wherever `fm exam` is reachable.
- Every decision logged via `fm decide`; every failed idea in not-yet.md with its blocker; anything leaving the machine
  or touching protected core goes into the final report with `fm ask ID core`.
- The ideas run (see top) is appended under "## Ideas run" before any build.

## gen-0 MUSTs and NEVERs (verbatim)
MUST: full autonomy. Every decision through fm decide. Never ask me anything mid-run.
MUST: no spend cap on building and proving. Tokens go into Foreman's code and its tests, not into sweeping the outside world. Waiting out a usage limit is fine.
MUST: everything finishes completely. A capability is done only when it has its tests, its exam scenarios passing (§4), docs (MASTER.md, README where it belongs, CHANGELOG), a site page if it's user-facing, a pane/status surface if it has state, and it works on every surface it belongs on (Claude Code, fm code, other agents, Desktop).
MUST: unprompted actions stay local and reversible (a lane, a branch, a spike, a throwaway folder). Anything that leaves the machine needs its grant, so it goes into the final report.
NEVER: clone or sweep outside repos to brainstorm or to benchmark. Outside material is only allowed in the targeted form in §5.
NEVER: grant yourself anything or lower your own guard. Protected core gets a built, evaluated candidate in a worktree plus `fm ask ID core` at the end. Merging Foreman changes stays my call.
