---
id: T-8060
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-29T15:54:16Z
updated: 2026-11-29T23:25:34Z
asked: derived
batched_in: T-8303
---
# Headless push refusal is a prefix deny list only: the guard's git check (fmguard…
## Raw request
> headless push refusal is a prefix deny list only: the guard's git check (fmguard _check_git) refuses tag, force and default-branch pushes, not a plain lane-branch push, so a headless run can push a non-default branch through a spelling the deny list misses (/usr/bin/git, env, git --no-pager, git -c k=v)
> (a follow-up captured on T-5860)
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
- 2026-11-29T15:54:16Z created
- 2026-11-29T23:25:34Z batched into T-8303
## Follow-ups captured
