---
id: T-6260
type: FEATURE
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-23T14:43:15Z
updated: 2026-12-03T17:53:56Z
explore: true
asked: derived
confirm: true
---
# Why do all tests need to run? and why can't stuff be merged in parallel? why is it one…
## Raw request
> why do all tests need to run? and why can't stuff be merged in parallel? why is it one at a time?
> (fm second session: why do all tests need to run? and why can't stuff be merged in parallel? why is it one at a time? — nothing open or closed covers running only the relevant tests or merging in parallel.)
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
- 2026-11-23T14:43:15Z created
- 2026-12-03T17:53:56Z dropped: done on trunk: sampo check --affected runs only the classes a diff touches (lanes.py:6093, cli.affected) and the lane train merges many lanes in one gate run (lanes.py train_lock)
## Follow-ups captured
