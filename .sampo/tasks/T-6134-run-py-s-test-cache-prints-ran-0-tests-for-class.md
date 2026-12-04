---
id: T-6134
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T03:33:57Z
updated: 2026-12-02T19:12:28Z
asked: derived
done_in: T-6761
---
# run.py's test cache prints 'Ran 0 tests' for classes it served from cache, so a cached…
## Raw request
> run.py's test cache prints 'Ran 0 tests' for classes it served from cache, so a cached green hides the real count in builder reports and evidence; print the cached classes' recorded test counts beside the ran count. DONE-WHEN: a run with two cached classes prints their recorded counts and a total :: python3 plugin/tests/run.py test_run_cache -k CachedCounts
> (a follow-up captured on T-5093)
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
- 2026-11-23T03:33:57Z created
- 2026-11-26T01:51:03Z batched into T-6761
- 2026-12-02T19:12:28Z done in T-6761 (batch)
## Follow-ups captured
