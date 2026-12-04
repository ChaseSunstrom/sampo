---
id: T-6395
type: SECURITY
tier: L
status: captured
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-25T12:52:11Z
updated: 2026-11-26T01:50:42Z
asked: derived
inferred_deps: [T-6161]
inferred_why: T-6161: named in its request
group: agent guard refusals and bypasses
batched_in: T-6719
---
# T-6161's agent git guard finds the repo by its own test (fmguard._agent_git_is_dir: a…
## Raw request
> SECURITY!: T-6161's agent git guard finds the repo by its own test (fmguard._agent_git_is_dir: a HEAD file plus objects/ and refs/), not the way git does: a worktree .git file, a commondir or gitdir indirection, or a planted .git folder makes the guard read another repo's config than the one git show will use, so a diff.external or textconv program can run from a reviewer's read-only git show (automated security review of T-6161's commit, MEDIUM). Fail closed: refuse plain show/diff when any .git entry between the cwd and the repo is not clearly a repo or clearly absent, or holds a commondir or gitdir indirection; adversary tests for each form. T-6161's lane does not land before this.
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
- 2026-11-25T12:52:11Z created
- 2026-11-26T01:50:42Z batched into T-6719
## Follow-ups captured
