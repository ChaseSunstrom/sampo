---
id: T-7662
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-28T10:23:20Z
updated: 2026-12-02T02:39:12Z
asked: derived
group: linked .fm-scratch handling
done_in: T-8325
---
# _scratch_folder lstat-checks .fm-scratch and plans, then write_atomic re-resolves the…
## Raw request
> _scratch_folder lstat-checks .fm-scratch and plans, then write_atomic re-resolves the path by name: a same-user process that swaps .fm-scratch for a link in between is not refused (the committed-link case is). Write through a dir fd with O_NOFOLLOW, or re-check at write (LOW, found in T-6321 review)
> (a follow-up captured on T-6321)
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
- 2026-11-28T10:23:20Z created
- 2026-11-29T23:26:00Z batched into T-8325
- 2026-12-02T02:39:12Z done in T-8325 (batch)
## Follow-ups captured
