---
id: T-3695
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-07T18:49:23Z
updated: 2026-11-08T01:40:11Z
group: run cache and test-class coverage
done_in: T-3593
---
# The run cache is per checkout path (run.py cache_path hashes the repo path), so every…
## Raw request
> The run cache is per checkout path (run.py cache_path hashes the repo path), so every builder worktree starts cold and reruns every class the main checkout and the other builders already ran green on identical files: share one cache across a repo's worktrees (keyed by the git common dir; entries by relative path and content hash), so a class whose read files match a green run anywhere is skipped. Measured 2026-11-07 12:50: builders' own test runs were ~77% of the machine's CPU, the merge train 11%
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
- 2026-11-07T18:49:23Z created
- 2026-11-08T01:40:11Z done in T-3593: built: run.py's cache_path takes the repo's git common dir (tree()[2]), so every worktree shares one run cache
## Follow-ups captured
