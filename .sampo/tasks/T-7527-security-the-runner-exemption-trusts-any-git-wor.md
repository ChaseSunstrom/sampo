---
id: T-7527
type: SECURITY
tier: L
status: captured
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-28T00:16:50Z
updated: 2026-11-29T23:27:58Z
asked: derived
batched_in: T-8423
---
# SECURITY: the runner exemption trusts any git worktree of the repo at any path, so an…
## Raw request
> SECURITY: the runner exemption trusts any git worktree of the repo at any path, so an agent can git worktree add, write its own plugin/tests/run.py there and run it with FOREMAN_STATE set unasked (fmguard.py _plugin_runner; pinned by test_guard_sampo.py worktree test). Decide the worktree trust policy (lanes home and main checkout only, or a content check). Also: a relative gitdir (worktree.useRelativePaths) is realpath'd against the guard's cwd, fmguard.py _git_common, pre-existing.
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
- 2026-11-28T00:16:50Z created
- 2026-11-29T23:27:58Z batched into T-8423
## Follow-ups captured
