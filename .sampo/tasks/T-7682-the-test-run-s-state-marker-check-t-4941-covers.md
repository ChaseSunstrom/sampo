---
id: T-7682
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-28T11:42:29Z
updated: 2026-11-29T23:25:06Z
asked: derived
inferred_deps: [T-6736]
inferred_why: T-6736: named in its request
batched_in: T-8278
---
# The test run's state-marker check (T-4941) covers only the XDG and ~/.local/state names;…
## Raw request
> the test run's state-marker check (T-4941) covers only the XDG and ~/.local/state names; the temp-dir fallbacks (core.py ~558, fastbuild.py ~267) and an os._exit path (run.py ~3351) skip it
> (a follow-up captured on T-6736)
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
- 2026-11-28T11:42:29Z created
- 2026-11-29T23:25:06Z batched into T-8278
## Follow-ups captured
