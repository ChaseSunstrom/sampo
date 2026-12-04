---
id: T-10032
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T12:41:09Z
updated: 2026-12-02T12:41:09Z
asked: derived
---
# Fix-session .fm-scratch drop runs on every exit (T-8412 review): lanepilot.py drops…
## Raw request
> FIX: fix-session .fm-scratch drop runs on every exit (T-8412 review): lanepilot.py drops session-new scratch only on _commit_fix's success path, so a refused round (_clear_junk, _links_problem, _hardlinked, _config_problem, GUARD_WHY skip) leaves planted files that the next round's ign0 baseline then hides from review and checks; drop them in the finally/_hand_back on every exit, open O_NOFOLLOW + fstat + dir-fd unlink like _open_sub, drop ?? rows under .fm-scratch/ before add -A (a session that edits .gitignore), and test _drop_scratch directly with a hard link, a non-regular file, SCAN_LIMIT and BRIEF_LIMIT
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
- 2026-12-02T12:41:09Z created
## Follow-ups captured
