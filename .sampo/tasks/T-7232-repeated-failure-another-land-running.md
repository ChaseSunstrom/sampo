---
id: T-7232
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-27T07:43:10Z
updated: 2026-12-01T22:30:38Z
asked: derived
trigger: failure classes
trigger_key: 90b047232b4d5f08
failure_class: another land running
done_in: T-8403
---
# Repeated failure: another land running
## Raw request
> Repeated failure: another land running
> 
> The same class of failure, in the land, ship and local logs (the instances are the lines the logs wrote):
> - 00:11:40 sampo: refused: a land is already running: another sampo lane land is running; it lands these lanes too
> - 01:34:24 sampo: refused: a land is already running: another sampo lane land is running; it lands these lanes too
> 
> Next: name the change that removes this class; its later instances are appended to this task.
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
- 2026-11-27T07:43:10Z created
- 2026-11-27T08:06:10Z instance: 01:43:10 sampo: refused: a land is already running: another sampo lane land is running; it lands these lanes too
- 2026-11-27T10:56:05Z instance: 04:44:42 sampo: refused: a land is already running: another sampo lane land is running; it lands these lanes too
- 2026-11-27T11:24:46Z instance: 04:56:06 sampo: refused: a land is already running: another sampo lane land is running; it lands these lanes too
- 2026-11-27T11:42:58Z instance: 05:24:46 sampo: refused: a land is already running: another sampo lane land is running; it lands these lanes too
- 2026-11-27T12:20:09Z instance: 05:42:58 sampo: refused: a land is already running: another sampo lane land is running; it lands these lanes too
- 2026-11-27T12:35:19Z instance: 06:20:09 sampo: refused: a land is already running: another sampo lane land is running; it lands these lanes too
- 2026-11-27T12:49:05Z instance: 06:35:19 sampo: refused: a land is already running: another sampo lane land is running; it lands these lanes too
- 2026-11-27T14:44:35Z instance: 07:55:03 sampo: refused: a land is already running: another sampo lane land is running; it lands these lanes too
- 2026-11-29T23:27:35Z batched into T-8403
- 2026-12-01T22:30:38Z done in T-8403 (batch)
## Follow-ups captured
