---
id: T-10377
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T13:31:57Z
updated: 2026-12-03T18:00:34Z
asked: derived
---
# Unlanded work left in T-8848's lane after its merge: core.py _next_for builds by_id from…
## Raw request
> Unlanded work left in T-8848's lane after its merge: core.py _next_for builds by_id from every task (not the lane view) so a dependency another lane holds stays open; serve.py adds _deps_first (queued guessed base ahead of its dependent in _batch order, head-only 'ahead' check) so a refused base does not stall its dependent; test_relate.py adds two tests for these; kept at ~/.cache/claude-ops/handclose/T-8848/wip.patch
> (a follow-up captured on T-6658)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T13:31:57Z created
- 2026-12-03T18:00:34Z dropped: duplicate of T-10376: same unlanded work (_next_for by_id, serve._deps_first, two test_relate tests); the two kept wip.patch files are byte-identical
## Follow-ups captured
