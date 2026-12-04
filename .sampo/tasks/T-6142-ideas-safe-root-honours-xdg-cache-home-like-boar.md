---
id: T-6142
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T03:33:58Z
updated: 2026-11-26T01:49:48Z
asked: derived
inferred_deps: [T-5107]
inferred_why: T-5107: named in its request
batched_in: T-6630
---
# ideas.safe_root honours XDG_CACHE_HOME like board.py:274 and run.py:1237, and…
## Raw request
> ideas.safe_root honours XDG_CACHE_HOME like board.py:274 and run.py:1237, and test_audit_run patches HOME around its in-process safe_root call so the suite never creates the real cache folder; after T-5706 lands (both edit ideas.py) (T-5997 review)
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
- 2026-11-26T01:49:48Z batched into T-6630
## Follow-ups captured
