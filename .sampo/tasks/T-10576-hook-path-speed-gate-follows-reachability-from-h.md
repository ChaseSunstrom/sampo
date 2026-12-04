---
id: T-10576
type: PERFORMANCE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T19:10:27Z
updated: 2026-12-03T19:10:54Z
asked: derived
---
# Hook-path speed gate follows reachability from hook entry points, not whole files (T-8614 part 4)
## Raw request
> Hook-path speed gate follows reachability from hook entry points, not whole files (T-8614 part 4)
## Interpretation
Reading 1 (chosen): the child-process speed gate in lanes.py blocks only code a hook entry point can reach, through a bounded static call graph, and falls back to today's whole-file rule when the graph cannot be built. Reading 2 (ruled out): exempt hot files or raise the limit, because a real child process on a hook path costs every hook call and must stay blocked.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a diff in a hot file whose changed code no hook entry point reaches is not blocked by the child-process speed gate, and a child process on a reachable hook path still is — verify with `python3 plugin/tests/run.py test_lanes -k t8614_hookpath`
## Non-goals
## Approach (options → choice → why)
Option 1: from the hook entry points (plugin/hooks scripts and SPEED_HOOK files) build a bounded function-level call graph by name with a size cap; a spawn counts as blocking only inside a reachable function; likely outcome: 218 refusals on 37 tasks drop, real ones stay. Option 2: use-what-exists: reuse the diff-to-function mapping the speed code already does (hits, removed_spawn, SPEED_START_FILE); likely outcome: folded into option 1. Option 3: do-less: downgrade the block to a note; fails if a hook-path child process lands unblocked. Option 4: full import-reachability across modules; fails if it is slow and wider than needed, so cap it. Choice 1 (70%): bounded graph with whole-file fallback.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write failing test t8614_hookpath and a negative test  <- CURRENT
2. [ ] lanes.py speed gate: bounded static call graph from the hook entry points, whole-file fallback when it cannot be built
3. [ ] Run test_lanes
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:10:27Z created
## Follow-ups captured
