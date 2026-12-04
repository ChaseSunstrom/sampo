---
id: T-7663
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-28T10:27:55Z
updated: 2026-11-29T23:27:37Z
asked: derived
inferred_deps: [T-6846]
inferred_why: T-6846: named in its request
group: lane pilot tip reads
batched_in: T-8405
---
# FIX: Two lane pilots can review one lane worktree at once; the tip moves under the…
## Raw request
> FIX: Two lane pilots can review one lane worktree at once; the tip moves under the other's reviewers, so the pilot refuses ('tip moved during review', 25 refusals since 2026-11-25). Needs a per-lane lock with a busy outcome, a path-safe lock file (hard links, a replaced .lock inode), and its own tests. Split out of T-6846.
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
- 2026-11-28T10:27:55Z created
- 2026-11-29T23:27:37Z batched into T-8405
## Follow-ups captured
