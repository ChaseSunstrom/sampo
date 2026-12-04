---
id: T-10573
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T19:10:14Z
updated: 2026-12-03T19:11:09Z
asked: derived
---
# Lane gates stop refusing read-only checks and the lane's own agent: check ambient edits, builder-task, no-builder-agent (T-8614 part 1)
## Raw request
> Lane gates stop refusing read-only checks and the lane's own agent: check ambient edits, builder-task, no-builder-agent (T-8614 part 1)
## Interpretation
Reading 1 (chosen): read-only check words (ambient edits, affected listings) must run in a lane and the builder-task and no-builder-agent refusals must use the lane's recorded agent, while config writes and a builder's own task close from inside a lane stay refused. Reading 2 (ruled out): drop the refusals for lanes entirely, because the lane must never edit project config or close its own task.
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo check ambient edits (and affected, bare listings) run inside a lane while add, rm, paths, on and off stay refused there — verify with `python3 plugin/tests/run.py test_cli -k t8614_ambient`
- [ ] the builder-task refusal and lane fixes' no-builder-agent refusal use the lane's own recorded agent, and closing a builder's task from inside a lane is still refused — verify with `python3 plugin/tests/run.py test_cli test_lanes -k t8614_builder`
## Non-goals
## Approach (options → choice → why)
Option 1: in cli.py _cmd_check split the refused set into mutating words (add, rm, paths, on, off, clear) and read-only ones (edits, affected with no clear) and refuse only the first; resolve the lane's agent once from its meta or its agent-<id> worktree and use it in the task-close refusal and lanes.fixes; likely outcome: two small diffs, replay tests green. Option 2: use-what-exists: reuse lanes.fixes_for's agent lookup in the cli refusal instead of a second lookup; likely outcome: one lookup, folded into option 1. Option 3: do-less: only allow ambient edits; fails if the 93 builder-task and 39 no-agent refusals keep firing. Option 4: remove the lane check from _cmd_check; fails if a builder can then rewrite project config. Choice 1 (85%): narrow, tested, reuses the existing lookup.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write failing tests t8614_ambient and t8614_builder for the ledger shapes plus a negative test each  <- CURRENT
2. [ ] cli.py _cmd_check: let the read-only check words through in a lane, keep config writes refused
3. [ ] Resolve the lane's recorded agent once and use it in the task-close refusal (cli.py) and lanes.fixes; run test_cli test_lanes
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_cli -k t8614_ambient` → ✗ exit 1 · run.py: no test matches test_cli with -k t8614_ambient [ran] [world c30dcdb9a4] (2026-12-03T19:11:09Z)
- (ac 2) `python3 plugin/tests/run.py test_cli test_lanes -k t8614_builder` → ✗ exit 1 · run.py: no test matches test_cli, test_lanes with -k t8614_builder [ran] [world c30dcdb9a4] (2026-12-03T19:11:09Z)
## Log
- 2026-12-03T19:10:14Z created
## Follow-ups captured
