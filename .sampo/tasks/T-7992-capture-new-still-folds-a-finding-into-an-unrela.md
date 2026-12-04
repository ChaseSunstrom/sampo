---
id: T-7992
type: FIX
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/cli.py]
depends_on: []
source: discovered
created: 2026-11-29T10:26:56Z
updated: 2026-11-29T23:28:24Z
asked: derived
batched_in: T-8446
---
# capture --new still folds a finding into an unrelated task that shares a file
## Raw request
> capture --new still folds a finding into an unrelated task that shares a file
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] capture --new files a new task even when an open task's scope names the same file — verify with `python3 plugin/tests/run.py test_capture`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] red test: an open task scoped to cli.py, then capture --new naming cli.py files a task; --new must skip the scope fold as it skips the unlanded-lane fold (seen 2026-11-29: a T-7390 first-focus finding landed in T-5290's follow-ups)  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T10:26:56Z created
- 2026-11-29T23:28:24Z batched into T-8446
## Follow-ups captured
