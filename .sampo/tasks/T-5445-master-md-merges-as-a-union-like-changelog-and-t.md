---
id: T-5445
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-21T20:28:06Z
updated: 2026-11-21T20:32:54Z
base: 3b9af82e058b02a1b3c62ce3c7d3aeb298228bae
base_tree: 5134f4b7d371cd1706a8bfa2cfbb9d82a5dcda49
predict_minutes: 30
predict_attempts: 1
plan0_at: 2026-11-21T20:28:18Z
plan0_scope: []
verified: strong
---
# MASTER.md merges as a union like CHANGELOG and the docs map: 16 of 31 parked lanes conflicted only on adjacent MASTER.md lines
## Raw request
> MASTER.md merges as a union like CHANGELOG and the docs map: 16 of 31 parked lanes conflicted only on adjacent MASTER.md lines
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a lane adding a MASTER.md line next to a trunk line merges with no conflict — verify with `python3 plugin/tests/run.py test_gitattributes_union`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] add MASTER.md merge=union to .gitattributes with a test that merges two adjacent MASTER.md insertions
## Resume here
## Docs impact
## Verification evidence
- `python3 plugin/tests/run.py test_gitattributes_union` → ✗ exit 1 · Ran 2 tests in 2.8s (1 jobs, 16 at a time; slowest: UnionMerge 0s; cpu 2.0 s) / FAILED (1 classes: test_gitattributes_union.UnionMerge) [ran] [tree 32de15eb89e8] [world c30dcdb9a4] (2026-11-21T20:28:43Z)
- (step 1) `python3 plugin/tests/run.py test_gitattributes_union` → exit 0 · Ran 2 tests in 7.0s (1 jobs, 16 at a time; slowest: UnionMerge 0s; cpu 5.7 s) / OK [ran] [tree 3d562741a42f] [world c30dcdb9a4] (2026-11-21T20:29:00Z)
- (ac 1) `python3 plugin/tests/run.py test_gitattributes_union` → exit 0 · reused: the same command passed on this tree and world at 2026-11-21T20:29:00Z [ran] [tree 3d562741a42f] [world c30dcdb9a4] (2026-11-21T20:32:45Z)
- (audit intent) `intent and edge audits by hand: the rule matches how CHANGELOG and the docs map already merge; test_gitattributes_union, test_parallel and test_builder pass` → pass, a lane's MASTER.md line beside a trunk line now merges clean, the cause of 16 of 31 parked lanes [tree 3d562741a42f] (2026-11-21T20:32:45Z)
- (audit edge) `intent and edge audits by hand: the rule matches how CHANGELOG and the docs map already merge; test_gitattributes_union, test_parallel and test_builder pass` → pass, a line changed on both sides keeps both copies rather than parking the lane; MASTER.md is a list of one-line entries, so a duplicate shows in review and the map checks, never a lost line [tree 3d562741a42f] (2026-11-21T20:32:45Z)
- (audit self) `intent and edge audits by hand: the rule matches how CHANGELOG and the docs map already merge; test_gitattributes_union, test_parallel and test_builder pass` → no findings [tree 3d562741a42f] (2026-11-21T20:32:45Z)
## Log
- 2026-11-21T20:28:06Z created
- 2026-11-21T20:28:18Z focused
- 2026-11-21T20:28:18Z predicted from its closes: 30 min, 1 attempt(s)
- 2026-11-21T20:32:48Z affected tests waived: the union rule only changes how git merges MASTER.md; test_gitattributes_union, test_parallel and test_builder (the union-merge tests) passed on this tree
- 2026-11-21T20:32:50Z done
- 2026-11-21T20:32:54Z committed f00e5469c (2 files)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4375 [FEATURE M, done, 3 steps] FEATURE: a lane that conflicts with main only in docs/map/*.md is not parked by the… — lesson: A conflict gate has more than one door (…
- T-4349 [FEATURE M, active, 4 steps] FEATURE: sampo lane sync ID [--onto BRANCH]: a finished lane that conflicts with main…
- T-4649 [FIX S, done, 1 steps] Map notes merge as both sides: docs/map/*.md use the union merge driver, so two lanes' added lines no longer conflict
- decision 2026-11-17: JARVIS box synced from the T-4910 lane (trunk 47e01ca53 merged with T-4910's README rules) on the user's 'update sampo on the jarvis machine and hav…
- similar finished tasks took 1–3 steps
## Why not caught
T-4649 made docs/map union after four lanes conflicted there but did not ask which other one-line-per-entry files every lane appends to; MASTER.md was the next
## Lessons
- When a file conflicts because every lane appends to it, list every such file at once (CHANGELOG, the map, MASTER.md) rather than one per incident
## Files touched
- plugin/tests/test_gitattributes_union.py
- .gitattributes
