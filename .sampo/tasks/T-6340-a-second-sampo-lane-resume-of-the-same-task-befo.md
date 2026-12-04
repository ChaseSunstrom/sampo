---
id: T-6340
type: FIX
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-25T08:57:35Z
updated: 2026-11-26T01:49:35Z
asked: derived
inferred_deps: [T-5731]
inferred_why: T-5731: named in its request
batched_in: T-6613
---
# A second sampo lane resume of the same task before its builder starts drops the brief's Resume section: on 2026-11-25 T-5731 was resumed on Sonnet, then again with --model haiku; the second brief named no branch, so the builder started from main without the lane's code (its prior work sat on worktree-agent-a398… at 75777a7dd)
## Raw request
> A second sampo lane resume of the same task before its builder starts drops the brief's Resume section: on 2026-11-25 T-5731 was resumed on Sonnet, then again with --model haiku; the second brief named no branch, so the builder started from main without the lane's code (its prior work sat on worktree-agent-a398… at 75777a7dd)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] resuming a lane twice before a builder starts keeps the Resume section naming the same branch and tip — verify with `python3 plugin/tests/run.py test_lanes -k ResumeTwiceKeepsBranch`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test-first: ResumeTwiceKeepsBranch red on trunk  <- CURRENT
2. [ ] resume carries the previous resume branch and tip forward when the lane has no builder start since
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-25T08:57:35Z created
- 2026-11-26T01:49:35Z batched into T-6613
## Follow-ups captured
