---
id: T-3763
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T23:20:36Z
updated: 2026-11-30T03:17:36Z
done_in: T-8275
---
# A task whose fix lives in a sibling repo the project vendors can't use sampo edit there.…
## Raw request
> FIX: a task whose fix lives in a sibling repo the project vendors can't use sampo edit there. yeerr's T-0018 (self-healing yt-dlp) needs app.py changes in /home/…/projects/music-fndr, which yeerr copies in with scripts/vendor-music.sh; sampo edit --file refused '../music-fndr/app.py: outside the project' (2026-11-07 23:19), and sampo edit without a focused task refused first. Let a task name an extra root in its scope (scope += ../music-fndr, recorded with why), so edit, sub --apply and the guard treat that repo's files as the task's; the finish commits each repo's own files in its own repo; or route the edit to that repo's own Sampo project when it has one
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
- 2026-11-07T23:20:36Z created
- 2026-11-29T23:25:02Z batched into T-8275
- 2026-11-30T03:17:36Z done in T-8275 (batch)
## Follow-ups captured
