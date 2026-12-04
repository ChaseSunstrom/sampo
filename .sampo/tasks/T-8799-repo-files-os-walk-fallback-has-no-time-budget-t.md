---
id: T-8799
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T11:16:17Z
updated: 2026-12-03T17:37:35Z
asked: derived
---
# repo_files' os.walk fallback has no time budget (the git ls-files call is capped at…
## Raw request
> FIX: repo_files' os.walk fallback has no time budget (the git ls-files call is capped at REPO_FILES_S)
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
- 2026-11-30T11:16:17Z created
- 2026-12-03T17:37:35Z dropped: done on trunk: callcards.py:593-620 _listing gives the os.walk fallback a deadline from the shared budget_s (plus a 100k cap), complete=False when cut; tests test_callcards.py:2764-2795
## Follow-ups captured
