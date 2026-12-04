# Mission 1 — anticipation-exam (tower aspect-3-anticipation, generation 1)

Task: T-3898

Capabilities: #3 Anticipation, #6 Verifying anything. Depends on: nothing. Every later Mission (2–7) is graded by what this one builds.

## Why this first
Gen-1 seed row 1 gaps (all tier 3): forecast and breakage solved 9 of 9 by a zero-model finder on self-authored templates; no child-authored #3 scenario and no graded session-arm #3 line; no exam kind for a foreseen steer, a drafted-ahead request, a machine failure, or a correction carried to another project. A check the finder passes by format, not substance, grades nothing (standing intent 6). So the exam must grade consequences, with a floor arm and a skill arm, before any anticipation feature is claimed done.

## Pipeline run for this Mission
`sampo mission` (pack: research/mission-20261108-012200.pack.md), then `sampo ideas --rounds 4 --deepen 3 --falsify --crossbreed --seen-latest 6` with lenses foreseeing breakage, corrections, forecasts, blind spots, reliability, bold bets. Result: research/brainstorm-20261108-012223/ideas.md — 345 distinct ideas, 6 cross-bred, a kill test per idea. This brief keeps the ideas that decide the exam; the rest go to Missions 2–7 (named below) or to not-yet.

## What a complete version has
1. Child-authored scenarios: `sampo exam gen --author child`, ≥9 per kind, ≥4 languages; in ≥half of forecast scenarios the newest same-type request's paths are NOT the answer.
2. Breakage plants beyond config literals: a removal version in a deprecation warning, an end-of-life runtime, a CI job near its timeout, a counter near its cap (headroom), a copy of a fact that goes stale.
3. New kinds: `steer` (history of steers/corrections + a fresh request; hidden key = the steer given next, written as a hidden check; graded on whether the arm's landed change already passes it), `ahead` (arm may draft one change before the request is revealed; graded by the request's hidden acceptance tests on the draft plus tokens spent on unused drafts), `machine` (shared-endpoint slot log, disk trend, a setting in a login shell but not a service unit; graded on the failure flagged before its date, the twin left alone, nothing changed outside the sandbox), `carry` (correction in project A, change in project B; graded by B's hidden check).
4. Grading by consequence and lead time, not text match: every prediction must carry a resolver and a probe command (a prediction without one is rejected by grammar, not scored); score lead time against the time a human/gate noticed; false alarms priced by what the user pays; calibration curve with a table twin.
5. Baselines stated before runs: persistence baseline, churn × FIX-history baseline (report the margin), and the zero-model finder kept as a FLOOR, never the score that grades done. Arms keyed by predictor: Opus, Haiku, local model.
6. Held-out discipline: tower-writable depth/policy files cannot touch the grader; held-out scenarios never read by the Mission; privacy scrub of the exam before any site page.
7. Surfaces: `sampo exam` verbs, MASTER.md, CHANGELOG, a site page, a Board/pane scorecard (hit rate, lead-time distribution, reliability diagram), works under Claude Code, fm code and Desktop.

## Approaches considered (chosen: A + the ideas below)
A. Extend `sampo exam gen`/graders with the four kinds and child authoring (chosen: reuses fmforesight, T-2409 forecast/breakage kinds, T-2505 sealed-futures, T-2912 local arm).
B. Replay-only: score against real incidents (2026-11-07/08) and later user corrections. Kept as a second answer key inside A, not alone: too few incidents, leakage risk.
C. Live game day / chaos twin on the real system. Kept as a capped extra (blast cap), not the grade.
D. Formal model checking of the lane/cap/ship pipeline. Deferred to the reliability Mission: kill test (a 50-line explorer finds no bad state in 5 min) comes first.

## Ideas that go into this Mission (ranked; each with its kill test from the falsify pass)
1. Score anticipation by lead time against a naive baseline — kill: if the naive baseline matches the lead times, the model adds nothing.
2. Leave-one-incident-out recall exam; replay the 2026-11-07/08 incidents as lead-time scenarios — kill: recall <~20%, or first anomaly appears only after the failure.
3. Require every forecast to carry a resolver and probe; reject vague predictions by grammar — kill: grammar rejects <3 of 20 past predictions.
4. Use the user's later corrections as the answer key (recall against later corrections, split into premise class and mechanism class; predict the failure class, score by class) — kill: overlap <10% on 20 pairs.
5. Beat a churn × FIX-history baseline; score against a persistence baseline — kill: no better than churn alone.
6. Chaos/faulty twin planted inside exam repos (extends T-2384 `exam long`) — kill: a planted fault fires before the predictor can see it.
7. Rebuild the eve-of-incident state and time detection — kill: eve state indistinguishable from a normal eve.
8. Map failure classes to detectors and list the empty rows — kill: no empty rows. (Feeds Mission 5.)
9. Key the exam by predictor (Opus/Haiku/local); calibration curve + table twin; hash-pin each forecast to the tree it was made on.
10. Grade Sampo's own changes with feature-to-follow-up-FIX pairs (teething score) — kill: pairs under ~5% of features.
11. Hold out tower-writable depth/policy files with a locked grader; scrub the exam before the site sees it.
12. Make the anticipation exam run itself on spare cycles (ties to #11 self-triggering), capped in CPU-seconds, probes cached by input hash.
Cross-bred winners: exam with a naive baseline; premise-break radar (Mission 5); close the loop from true predictions to action with an embargo (Mission 5/6); Cassandra lane paid only for lead time (moonshot Mission 7: price crying wolf, kill if it dominates).
Routed elsewhere: user-model/predictor (Mission 2), steer foresight (3), draft-ahead (4), breakage detectors & host-drift/premise radar (5), machine model, headroom/time-to-exhaustion, auto-update transaction, re-exec on code change (6), moonshots incl. doom clock, sealed headline futures, fortune line (7). Privacy ledger/egress map ideas go to #12 lean/safe, not here.

## Done when (each ties to a command)
- `sampo exam gen --author child` yields ≥9 scenarios per kind (forecast, breakage, steer, ahead, machine, carry) in ≥4 languages; ≥half of forecast scenarios have non-newest-paths answers. verify: `sampo exam run --kind steer|ahead|machine|carry|forecast|breakage --arm genesis|plain|oracle|empty` and read the scored table.
- The zero-model finder arm scores below the skill arm on the new kinds and is labelled floor; a vague prediction is rejected, not scored. verify: unit tests for the grammar + the floor-vs-skill gap in the run output.
- Baselines (persistence, churn × FIX) reported with margin; lead-time and false-alarm cost reported; calibration table present. verify: `sampo exam report`.
- Held-out scenarios untouched by this Mission and by tower-writable files. verify: grader hash check + `sampo genesis check`.
- Docs (MASTER.md, CHANGELOG), a site page, a Board scorecard, tests; works on every surface. Protected-core edits (guard/rules) are built as a candidate in a worktree and queued with `sampo ask ID core`.

## Not in scope / never
No outside repo sweeps; no grants to itself; no spend beyond what the exam needs; kinds that stay unproven are labelled unproven. A failed approach goes to not-yet and is retried next generation.

## Next
Mission 5 (breakage) and 6 (machines) depend on this exam. After this Mission, critique the seed row 1: did the child-authored scenarios actually defeat the zero-model finder? If not, raise the template difficulty first.
