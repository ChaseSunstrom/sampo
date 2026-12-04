---
id: T-6351
type: SECURITY
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-25T09:15:08Z
updated: 2026-11-26T01:49:58Z
asked: derived
batched_in: T-6642
---
# fmguard._plugin_runner vouches for a sampo runner in any worktree of the same repository, so a builder lane that edits its own plugin/bin or plugin/lib can run that code with the guard's trust for Sampo's own runner (state env, state writes); trust only the main checkout's runner and the installed plugin, and run a lane's code as lane code
## Raw request
> fmguard._plugin_runner vouches for a sampo runner in any worktree of the same repository, so a builder lane that edits its own plugin/bin or plugin/lib can run that code with the guard's trust for Sampo's own runner (state env, state writes); trust only the main checkout's runner and the installed plugin, and run a lane's code as lane code
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a sampo runner path inside a lane worktree is not vouched for as Sampo's runner, the main checkout's and the installed plugin's still are — verify with `python3 plugin/tests/run.py test_guard_sampo -k LaneRunnerNotVouched`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test-first: LaneRunnerNotVouched red on trunk (a lane-path runner setting FOREMAN_STATE is allowed today)  <- CURRENT
2. [ ] _plugin_runner compares realpaths against the main checkout and the installed plugin root only; adversary review
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-25T09:15:08Z created
- 2026-11-26T01:49:58Z batched into T-6642
## Follow-ups captured
