---
id: T-10190
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/agents/fm-resolver.md, plugin/agents/fm-fixer.md, plugin/lib/sampo/agents.py, plugin/lib/sampo/lanes.py, plugin/tests/test_agents.py]
depends_on: []
source: discovered
created: 2026-12-02T20:01:06Z
updated: 2026-12-02T20:02:20Z
asked: derived
planned_by: run-plan
plan_verify: [python3 -m unittest discover -s plugin/tests -p test_agents.py, python3 -m unittest discover -s plugin/tests -p test_lanes.py]
---
# A resolver or fixer cannot work a lane-held task from the Agent tool; only lane rm plus a fresh builder works
## Raw request
> A resolver or fixer cannot work a lane-held task from the Agent tool; only lane rm plus a fresh builder works
## Interpretation
Reading 1: a resolver or fixer launched for a lane-held, conflicted task takes over that lane in its own worktree and commits the merge, the way recover's stop-and-relaunch moves a lane. Reading 2: the resolver stays read-only and reports the conflict, and the fix is a documented lane rm followed by a fresh builder. Reading 1 holds: the criterion requires the resolver to commit its merge, and Reading 2 fails that criterion by construction.
## Assumptions (confidence)
## Acceptance criteria
- [ ] an fm-resolver launched for a lane-held task can take the lane over and commit its merge, the way recover's stop-and-relaunch moves a lane — verify with `python3 plugin/tests/run.py test_lanes -k resolver_takes_lane`
## Non-goals
## Approach (options → choice → why)
1. use what exists: reuse recover's stop-and-relaunch lane move inside the resolver brief. fails if: recover's move refuses a lane it did not create, or the test_lanes runner is not in this repository, since the verified runners are only test_map_room, test_bench_swe, and sampo research show. 2. do less: keep lane rm plus a fresh builder as the documented path and have the resolver only report the conflict. likely outcome: the criterion still fails because the resolver never commits its merge. 3. new handoff: the resolver brief rewrites the lane's owner and worktree pointer, then commits. fails if: the owner and worktree updates are not atomic, leaving two agents on one lane. Choice 1 (60%): it produces the required behavior and reuses recover's existing logic. The uncertainty is that the lane code is unread and the test_lanes runner is not on the verified list.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Red test: a resolver brief for a lane-held, conflicted task  <- CURRENT
2. [ ] Route: the resolver brief moves the lane to the resolver's worktree (or recover offers it)
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-02T20:01:06Z created
- 2026-12-02T20:02:09Z planning pass: wrote interpretation, approach from one model call
- 2026-12-02T20:02:20Z planning pass: scope plugin/agents/fm-resolver.md, plugin/agents/fm-fixer.md, plugin/lib/sampo/agents.py, plugin/lib/sampo/lanes.py, plugin/tests/test_agents.py
## Follow-ups captured
