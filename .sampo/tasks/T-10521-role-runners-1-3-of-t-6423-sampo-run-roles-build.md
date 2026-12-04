---
id: T-10521
type: FEATURE
tier: M
status: active
priority: normal
scope: [plugin/lib/sampo/roles.py, plugin/lib/sampo/serve.py, plugin/lib/sampo/cli.py, plugin/tests/test_run_roles_parse.py]
depends_on: []
source: discovered
created: 2026-12-03T19:04:19Z
updated: 2026-12-04T01:04:22Z
asked: derived
lane: ~/.claude/foreman/.claude/worktrees/wf_6d4234eb-e87-126
lane_branch: worktree-wf_6d4234eb-e87-126
base: 52d370569bfbd8255ba6fb6153b03fd5a2ef6b4e
base_tree: 241c7cf1b43de099d5a28e5842588c15fa7dbaed
predict_minutes: 43
predict_attempts: 1
plan0_at: 2026-12-04T01:02:09Z
plan0_scope: [plugin/lib/sampo/roles.py, plugin/lib/sampo/serve.py, plugin/lib/sampo/cli.py, plugin/tests/test_run_roles_parse.py]
lane_started: 2026-12-04T01:02:28Z
---
# Role runners 1/3 (of T-6423): sampo run --roles build=N,land=M,chores=K parses and caps the build pool and the one land worker
## Raw request
> Role runners 1/3 (of T-6423): sampo run --roles build=N,land=M,chores=K parses and caps the build pool and the one land worker
## Interpretation
Reading 1 (chosen): this is the first slice of T-6423: sampo run --roles build=N,land=M,chores=K is parsed into role caps in a new roles.py, build=N sets the existing lane pool width (what --parallel N gives today), land stays the one merge worker (land above 1 is refused: the train is one at a time), and chores is parsed and stored but its pool comes in T-10522. Reading 2 (ruled out): the whole feature in one task: it is tier L across parse, a new pool and the cost report, and a builder takes S or M only, so the chores pool and the cost report are the later children.
## Assumptions (confidence)
## Acceptance criteria
- [ ] --roles parses build=N,land=M,chores=K into caps; an unknown or repeated role, a non-integer or negative cap, land above 1 and all-zero are refused with a usage error naming the problem; build=N sets the lane pool width like --parallel N; omitting --roles leaves today's run unchanged — verify with `python3 plugin/tests/run.py test_run_roles_parse`
- [ ] existing parallel suite stays green — verify with `python3 plugin/tests/run.py test_parallel`
## Non-goals
## Approach (options → choice → why)
Option 1: roles.parse_roles(text) returns a dict of caps and raises a usage error naming the problem; cli.py adds --roles; serve.cmd_run turns build into args.parallel and keeps the caps in args and in the re-exec hand-over; likely outcome: a small diff, no change when the flag is absent. Option 2: use-what-exists: tell users to pass --parallel and run a second process for other work; likely outcome: no single lock and no chores cap, the done-when is not met. Option 3: do-less: accept the flag and ignore it; fails if build=N must set the pool width, since the width would stay at --parallel. Option 4: change _run_pool to take a roles dict now; fails if the pool's re-exec and merge logic regress while the chores pool does not exist yet. Choice 1 (80%): parse and map first, add the pool later.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_serve.py, CHANGELOG.md, plugin/lib/sampo/lanes.py, plugin/lib/sampo/core.py, plugin/tests/test_audit.py; past FIXes T-6188, T-6399, T-6409, T-6412, T-6444.
## Execution prompt
## Steps
1. [ ] Test first (red today): parse, refusals, build width, absent flag unchanged
2. [ ] Add roles.parse_roles in plugin/lib/sampo/roles.py and the --roles flag in cli.py  <- CURRENT
3. [ ] Wire serve.cmd_run so build sets the pool width, land stays the one merge worker, and the caps survive the re-exec hand-over and run.state.json; run sampo check --affected
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_run_roles_parse` → ✗ exit 1 · run.py: no test matches test_run_roles_parse [ran] [world c30dcdb9a4] (2026-12-03T19:10:07Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_run_roles_parse` → ✗ exit 1 · Ran 14 tests in 27.5s (3 jobs, 16 at a time; slowest: RunRoles 3s, ApplyRoles 1s, ParseRoles 0s; cpu 8.5 s) / FAILED (2 classes: test_run_roles_parse.ParseRoles, test_run_roles_parse.RunRoles) [ran] [tree ca8bc2d4e189] [world c30dcdb9a4] (2026-12-04T01:04:22Z)
## Log
- 2026-12-03T19:04:19Z created
- 2026-12-04T01:02:09Z focused
- 2026-12-04T01:02:09Z predicted from its closes: 43 min, 1 attempt(s)
- 2026-12-04T01:02:23Z focused
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5098 [PERFORMANCE M, planned, 1 steps] One verb flags reach only the classes that parsed that verb — lesson: a carried-forward label must default to shared for stateme…
- T-9049 [FIX M, blocked, 9 steps] Bottlenecks round 2: union-file leases, merged-not-done closes, L briefs, andon brief check, trunk-red auto-fixer, ando… — lesson: A rat…
- T-6423 [FEATURE L, blocked, 4 steps] Role runners: split sampo run's single pool into role pools under one lock: build (Haiku…
- decision 2026-11-30: [confidence: 80%] [revisit: after 2026-12-14] Keep the runner's exclusive hold on lane files under 256 KB (serve.py, lanepilot.py, test_serve.py); s…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_baseline_close.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-12-03): plugin/lib/sampo/cli.py; re-ground the plan against them before editing
