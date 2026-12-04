---
id: T-6140
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T03:33:58Z
updated: 2026-12-02T19:12:28Z
asked: derived
inferred_deps: [T-5107]
inferred_why: T-5107: named in its request
done_in: T-6761
---
# Guard false positive: the test runner (python3 plugin/tests/run.py …) run with cwd in a…
## Raw request
> Guard false positive: the test runner (python3 plugin/tests/run.py …) run with cwd in a lane worktree is refused as 'sets TMPDIR and runs Sampo's code' (state_env_run Rule B reads run.py's own TMPDIR set), even as a bare 'cd LANE && python3 plugin/tests/run.py test_x -k y'; from the main checkout the same shape passes. Costs a lead turn per lane check; the runner from any checkout of this repo should pass.
> (a follow-up captured on T-5107)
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
- 2026-11-23T03:33:58Z created
- 2026-11-26T01:51:03Z batched into T-6761
- 2026-12-02T19:12:28Z done in T-6761 (batch)
## Follow-ups captured
