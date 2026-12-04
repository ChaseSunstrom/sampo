---
id: T-4649
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-14T13:20:29Z
updated: 2026-11-14T13:28:50Z
base: 7f4c19896646cf50fe641d31cff7a04674ad314b
base_tree: c27aca35e971e431a1806e1dc791f97dbb57d4a3
predict_minutes: 36
predict_attempts: 1
plan0_at: 2026-11-14T13:20:34Z
plan0_scope: []
verified: strong
---
# Map notes merge as both sides: docs/map/*.md use the union merge driver, so two lanes' added lines no longer conflict
## Raw request
> Map notes merge as both sides: docs/map/*.md use the union merge driver, so two lanes' added lines no longer conflict
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] two branches that each append a line to docs/map/files-lib-4.md merge without a conflict and keep both lines — verify with `grep -q 'docs/map/\*.md merge=union' .gitattributes`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] add the pattern to .gitattributes next to CHANGELOG.md's
## Resume here
## Docs impact
## Verification evidence
- (step 1) `grep -q 'docs/map/\*.md merge=union' .gitattributes` → exit 0 · (no output) [ran] [tree 6e84c416fbd3] [world c30dcdb9a4] (2026-11-14T13:21:05Z)
- (ac 1) `grep -q 'docs/map/\*.md merge=union' .gitattributes` → exit 0 · reused: the same command passed on this tree and world at 2026-11-14T13:21:05Z [ran] [tree 6e84c416fbd3] [world c30dcdb9a4] (2026-11-14T13:21:16Z)
- (audit edge) `one line in .gitattributes beside CHANGELOG.md's; probed in a scratch repo: merge exit 0, both appended lines kept` → union keeps both sides of an edit to the SAME line too, so a lane that rewrites an existing map line leaves the old and new line both present; map notes are appended, and the docs tests catch a duplicated heading [tree 6e84c416fbd3] (2026-11-14T13:21:16Z)
- (audit self) `one line in .gitattributes beside CHANGELOG.md's; probed in a scratch repo: merge exit 0, both appended lines kept` → no findings [tree 6e84c416fbd3] (2026-11-14T13:21:16Z)
## Log
- 2026-11-14T13:20:29Z created
- 2026-11-14T13:20:34Z focused
- 2026-11-14T13:20:34Z predicted from its closes: 36 min, 1 attempt(s)
- 2026-11-14T13:28:42Z done
- 2026-11-14T13:28:50Z committed 833707989 (1 file)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4375 [FEATURE M, done, 3 steps] FEATURE: a lane that conflicts with main only in docs/map/*.md is not parked by the… — lesson: A conflict gate has more than one door (…
- T-4349 [FEATURE M, planned, 4 steps] FEATURE: sampo lane sync ID [--onto BRANCH]: a finished lane that conflicts with main…
- T-1713 [CLEAN S, done, 2 steps] MASTER.md: one line per plugin/lib module instead of one 22,000-character table row — lesson: A shared single-line registry in a doc is a…
- decision 2026-11-13: T-4491 (two lane checks at once by default) is held out of the trains: on 2026-11-12 two concurrent checks under the 8-core cap each ran past their …
- similar finished tasks took 2–3 steps
## Regression test
none: a git attribute, not code; probed in a scratch repository with this .gitattributes: two branches that each append a line to docs/map/x.md merge with exit 0 and keep both lines (before: the same shape conflicted in four lanes today)
## Files touched
- .gitattributes
