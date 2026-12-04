---
id: T-4313
type: FEATURE
tier: XL
status: planned
priority: normal
scope: []
depends_on: [T-5069, T-5070, T-5071, T-5072]
source: user
created: 2026-11-11T16:55:58Z
updated: 2026-11-26T01:50:47Z
parent: T-4233
big_branch: big/T-4313
big_cut: fdf50b3b0d21fdb1db6d19c8e42cf4a5f22654ba
batched_in: T-6730
---
# The reasoning layer is the default and it works
## Raw request
> Milestone m1 of T-4233 (PROGRAMME 2 Local minds: small local models finish real tasks alone (the AI architecture)): The reasoning layer is the default and it works. Outcome: local models finish 3 of the 5 measured tasks alone; the default arm comes from the A/B; the explore budget counts read-only runs and then forces 'run the test', then 'edit the source' (T-4206); one carry-on when turns run out; every stop reason seen has a fix
## Interpretation
local models finish 3 of the 5 measured tasks alone; the default arm comes from the A/B; the explore budget counts read-only runs and then forces 'run the test', then 'edit the source' (T-4206); one carry-on when turns run out; every stop reason seen has a fix
This milestone is part of T-4233's Design: its own full plan (Design, Breakdown, Integration) is written when it starts: sampo big plan T-4313.
## Assumptions (confidence)
## Acceptance criteria
- [ ] local models finish at least 3 of the 5 measured tasks with no Claude call — verify with `python3 ~/.cache/claude-ops/scripts/local_score.py`
- [ ] the default thinking arm of a local model comes from the local-runs A/B rows when the exam kept none — verify with `python3 plugin/tests/run.py test_armpick test_smith_armdefault`
- [ ] every loop-fault stop reason in the local-runs rows names a Sampo fix that has a regression test — verify with `python3 plugin/tests/run.py test_stop_fixes`
- [ ] a run stopped by its deadline or time limit with a green step keeps that step as a commit instead of losing it — verify with `python3 plugin/tests/run.py test_smith_deadline_keep`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the full plan: sampo big plan T-4313, then sampo big check T-4313  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-11T16:55:58Z created
- 2026-11-11T17:46:41Z big plan: skeleton written (Design, Breakdown, Integration)
- 2026-11-18T21:01:25Z slice: T-5017 sampo localruns: score per arm and stop-reason fixes; next slice (default arm kept from local-runs A/B rows in smith.think_arm) waits on it
- 2026-11-19T05:02:09Z big expand: c1=T-5069, c3=T-5070, c2=T-5071, c4=T-5072
- 2026-11-19T05:02:17Z expanded into T-5069..T-5072 (big check passed, 3 waves); T-5070 and T-5072 also wait on T-5017's lane (localruns.STOP_FIXES). The 3-of-5 integration criterion needs new measuring runs on local models, which nothing here schedules yet
- 2026-11-26T01:50:47Z batched into T-6730
## Follow-ups captured
## Design
decision: m1 of T-4233. Done means: the default thinking arm of a local model comes from measured local-runs rows (the A/B), the guided explore budget and the one carry-on hold (T-4206), every stop reason in the rows is sorted into a loop fault with a tested Sampo fix or a model fault with a route, and local models finish 3 of the 5 measured tasks alone.
interface: armpick.pick_arm(rows, model) -> "native" | "off" | "" in plugin/lib/sampo/armpick.py; pure, reads no file and calls no model; rows are local-runs dicts (task, model as name+arm, criteria, commits, calls, stop, passed, ts)
interface: pick_arm needs at least 2 measured tasks on each arm to choose; the arm with more finished tasks wins; a tie goes to the arm with more criteria passed, then "" (no pick, today's default off applies)
interface: smith.think_arm(name) keeps its meaning (the exam's kept arm) and falls back to armpick over the rows; the exam's kept arm always wins over the rows
interface: localruns.STOP_FIXES (T-5017, plugin/lib/sampo/localruns.py) maps each stop reason to a kind (loop or model), the Sampo fix named and, for a loop fault, the test module that guards it; children read it, none edits it
decision: rows are read from the sampo state dir local-runs.jsonl or a path argument, never a home path in code or tests; tests use stub rows in a temp dir and no model
decision: the measured result (3 of 5) is recorded by the claude-ops runners local_ab.sh and local_arm.sh (they write local-runs.jsonl) and read by local_score.py and by sampo localruns; no unit test stands in for it
decision: a loop fault is fixed in Sampo; a model fault is routed (a bigger local model, or Haiku for that step), never prompt-tuned
decision: no two children touch smith.py in one wave: c2 then c3 are ordered with after
decision: existing, relied on and not redone: T-4206 (done) the explore budget counts read-only runs, forces 'run the test' then 'edit the source', one carry-on (test_smith_budget, test_smith_carry); T-4297 (done) the exam-kept arm and the off default for a local profile (smith.think_arm, think_ran); T-4357 (done) the loop counter reads true repeats only; T-4295 (done) the end-state look; T-5017 (active, in a lane) sampo localruns: per-arm score and the stop-reason table; T-3005 (blocked) the older reasoning-layer plan, not used
## Breakdown
[c1] Pick the thinking arm from the local-runs A/B rows
type: FEATURE
tier: S
files: plugin/lib/sampo/armpick.py, plugin/tests/test_armpick.py
covers: 2
criterion: pick_arm chooses the arm with more finished tasks, needs 2 measured tasks per arm, and returns empty on a tie or too few rows :: python3 plugin/tests/run.py test_armpick
step: write test_armpick with stub rows (native wins, off wins, tie, too few, bad row), then armpick.pick_arm

[c2] A local model's default arm falls back to the A/B pick
type: FEATURE
tier: M
files: plugin/lib/sampo/smith.py, plugin/tests/test_smith_armdefault.py
after: c1
covers: 2
criterion: think_arm and think_ran use the picked arm when the exam kept none, and the exam's kept arm still wins :: python3 plugin/tests/run.py test_smith_armdefault
step: test first with stub rows, then make think_arm fall back to armpick.pick_arm over the state dir rows

[c3] Each loop-fault stop reason names a fix that has a test
type: FEATURE
tier: S
files: plugin/tests/test_stop_fixes.py
covers: 3
criterion: every loop entry in localruns.STOP_FIXES names a test module that exists and an unknown reason is listed unclassified :: python3 plugin/tests/run.py test_stop_fixes
step: write test_stop_fixes reading localruns.STOP_FIXES; add a failing case for the deadline stop that has no guard yet

[c4] A stop at the deadline keeps the green step
type: FIX
tier: M
files: plugin/tests/test_smith_deadline_keep.py, plugin/lib/sampo/smith.py
after: c2
covers: 4
criterion: a guided run whose step is green when the deadline or time limit stops it commits that step and says so in the stop reason :: python3 plugin/tests/run.py test_smith_deadline_keep
step: test first with the scripted fake model (green step, then deadline), then keep the step at the stop
## Integration
criterion: the latest recorded local runs show at least 3 of the 5 measured tasks finished by a local arm, with no Claude call :: python3 ~/.cache/claude-ops/scripts/local_score.py
covers: 1
criterion: local-runs rows exist for local_score.py to read :: test -s ~/.cache/claude-ops/local-runs.jsonl
criterion: the new and neighbouring suites stay green together :: python3 plugin/tests/run.py test_armpick test_smith_armdefault test_stop_fixes test_smith_deadline_keep test_smith_budget test_smith_carry test_smith_think
## Children
c1 → T-5069  Pick the thinking arm from the local-runs A/B rows  (block 5e160a14)
c3 → T-5070  Each loop-fault stop reason names a fix that has a test  (block 5d1a43f4)
c2 → T-5071  A local model's default arm falls back to the A/B pick  (block 3d4af954)
c4 → T-5072  A stop at the deadline keeps the green step  (block 8a61e5ac)
