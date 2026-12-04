---
id: T-4581
type: CLEAN
tier: S
status: dropped
priority: normal
scope: [.gitignore, .gitattributes]
depends_on: []
source: user
created: 2026-11-13T18:15:30Z
updated: 2026-11-28T08:51:47Z
predict_minutes: 1
predict_attempts: 1
plan0_at: 2026-11-13T18:15:35Z
plan0_scope: []
predict_noted: 2026-11-17T01:25:29Z
builder_model: haiku
plan_verify: [grep -n '^\.sampo' .gitignore, grep -n 'sampo' .gitattributes, test -f .claude-plugin/marketplace.json && python3 -I -m json.tool .claude-plugin/marketplace.json]
review_tree: 5938b44c8b4c
recoveries: [uncommitted@2026-11-26T19:30:42Z]
builder_returned: 2026-11-26T20:00:19Z
pilot_for: 2026-11-26T20:00:19Z
pilot_done_for: 2026-11-26T20:00:19Z
pilot_done_tip: bfe0926e0e62c2974e766ba69b8c6fd731734ce9
pilot_outcome: exception
base: daa6ece18c130ddbd16bfdd47d392cc459e715b9
base_tree: 9358ac276a94a8c680e881c318e14ad33077ec37
run_kept: ~/.claude/foreman.lanes/T-4581
---
# Ship the 2026-11-13 landings to the public repository
## Raw request
> Ship the 2026-11-13 landings to the public repository
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] origin main holds the trunk's merges up to 4b1d8d0e3 — verify with `sampo ship --check`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] sampo ship after its full check
## Resume here
<!-- auto -->
- 2026-11-17T08:15:09Z steps 1/1 done
- git: foreman/build; 0 uncommitted
- failures met: 0:0:0 sampo ship: the load is sustained (0.0 over 0 minutes, 0 cpus); going ahead, with a…; t-0: 0; 0 workers
## Docs impact
## Verification evidence
- (step 1) `sampo ship` → shipped 7 commits to origin main at 3b427eb9c after 10867 tests OK (1234 s) [tree 8f80f1164e78] (2026-11-16T16:07:47Z)
- (ac 1) `sampo ship --check` → ✗ exit 1 · origin main lacks 8c27f9be Merge T-4827: T-3608 review LOWs: _RUNS_IT_INSTALLER's quote lookaround… / origin main lacks 0e66f389 Installer guard reads call shapes beside the bare words; linear on long… [ran] [tree dce788f4aa70] [world c30dcdb9a4] (2026-11-17T05:23:22Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree dce788f4aa70] [world c30dcdb9a4] (2026-11-17T05:23:22Z)
## Log
- 2026-11-13T18:15:30Z created
- 2026-11-13T18:15:35Z focused
- 2026-11-13T18:15:35Z predicted from its closes: 1 min, 1 attempt(s)
- 2026-11-13T18:15:43Z guard authorization added: publish
- 2026-11-13T18:24:27Z publish grant used by fm ship
- 2026-11-13T18:24:39Z deferred: shipped 22 commits up to 3d341345a (origin main 56c4689af); the 13 newer merges wait for the post-merge verify, ship again then (revisit 2026-11-13)
- 2026-11-14T03:42:53Z guard authorization added: publish
- 2026-11-14T03:50:50Z publish grant used by fm ship
- 2026-11-14T03:51:08Z guard authorization added: publish
- 2026-11-14T05:29:41Z publish grant used by fm ship
- 2026-11-14T09:33:53Z guard authorization added: publish
- 2026-11-14T09:39:38Z publish grant used by fm ship
- 2026-11-14T10:43:51Z guard authorization added: publish
- 2026-11-14T11:39:49Z publish grant used by fm ship
- 2026-11-14T12:02:23Z guard authorization added: publish
- 2026-11-14T14:28:56Z publish grant used by fm ship
- 2026-11-14T15:10:17Z guard authorization added: publish
- 2026-11-14T16:13:26Z guard authorization added: publish
- 2026-11-14T18:25:03Z publish grant used by fm ship
- 2026-11-14T18:30:32Z guard authorization added: publish
- 2026-11-14T20:22:47Z publish grant used by fm ship
- 2026-11-14T20:26:06Z guard authorization added: publish
- 2026-11-14T22:48:34Z guard authorization added: publish
- 2026-11-15T00:33:13Z publish grant used by fm ship
- 2026-11-15T00:33:48Z guard authorization added: publish
- 2026-11-15T02:00:56Z publish grant used by fm ship
- 2026-11-15T02:54:59Z guard authorization added: publish
- 2026-11-15T04:30:56Z publish grant used by fm ship
- 2026-11-15T04:31:13Z guard authorization added: publish
- 2026-11-15T07:56:13Z publish grant used by fm ship
- 2026-11-15T09:20:06Z guard authorization added: publish
- 2026-11-15T10:57:01Z publish grant used by fm ship
- 2026-11-15T10:57:17Z guard authorization added: publish
- 2026-11-15T12:50:22Z publish grant used by fm ship
- 2026-11-15T12:51:21Z guard authorization added: publish
- 2026-11-15T15:28:25Z publish grant used by fm ship
- 2026-11-15T15:28:40Z guard authorization added: publish
- 2026-11-15T17:23:35Z publish grant used by fm ship
- 2026-11-15T17:23:58Z guard authorization added: publish
- 2026-11-15T18:47:49Z publish grant used by fm ship
- 2026-11-15T18:48:02Z guard authorization added: publish
- 2026-11-15T19:49:19Z publish grant used by fm ship
- 2026-11-15T19:49:33Z guard authorization added: publish
- 2026-11-15T20:58:15Z publish grant used by fm ship
- 2026-11-15T20:58:28Z guard authorization added: publish
- 2026-11-15T22:44:53Z publish grant used by fm ship
- 2026-11-15T22:45:01Z guard authorization added: publish
- 2026-11-15T23:48:55Z publish grant used by sampo lane land
- 2026-11-16T01:29:22Z guard authorization added: publish
- 2026-11-16T01:29:55Z re-based: what other work changed while it was paused isn't its own change
- 2026-11-16T01:29:55Z focused
- 2026-11-16T02:26:53Z paused: focus moved to T-4773
- 2026-11-16T02:27:49Z re-based: what other work changed while it was paused isn't its own change
- 2026-11-16T02:27:49Z focused
- 2026-11-16T02:29:26Z publish grant used by fm ship
- 2026-11-16T02:30:05Z paused: focus moved to T-3245
- 2026-11-16T02:32:06Z focused
- 2026-11-16T03:24:49Z focused
- 2026-11-16T04:42:59Z focused
- 2026-11-16T05:26:06Z focused
- 2026-11-16T06:24:35Z focused
- 2026-11-16T06:24:49Z guard authorization added: publish
- 2026-11-16T07:04:16Z focused
- 2026-11-16T07:07:48Z publish grant used by fm ship
- 2026-11-16T07:58:46Z focused
- 2026-11-16T08:07:52Z focused
- 2026-11-16T08:07:58Z guard authorization added: publish
- 2026-11-16T08:43:06Z publish grant used by fm ship
- 2026-11-16T09:18:17Z focused
- 2026-11-16T09:18:55Z focused
- 2026-11-16T09:57:35Z focused
- 2026-11-16T09:57:53Z focused
- 2026-11-16T09:57:54Z guard authorization added: publish
- 2026-11-16T10:33:08Z publish grant used by fm ship
- 2026-11-16T16:45:19Z focused
- 2026-11-16T16:45:36Z paused: focus moved to T-4816
- 2026-11-16T17:41:58Z other work changed the same lines while it was paused: its diff still includes that work
- 2026-11-16T17:41:58Z focused
- 2026-11-16T17:42:24Z paused: focus moved to T-4358
- 2026-11-16T17:49:01Z other work changed the same lines while it was paused: its diff still includes that work
- 2026-11-16T17:49:01Z focused
- 2026-11-16T18:36:21Z focused
- 2026-11-16T19:12:02Z focused
- 2026-11-16T19:12:43Z paused: focus moved to T-4826
- 2026-11-16T19:59:00Z other work changed the same lines while it was paused: its diff still includes that work
- 2026-11-16T19:59:00Z focused
- 2026-11-16T20:01:04Z focused
- 2026-11-16T20:01:11Z guard authorization added: publish
- 2026-11-16T20:03:34Z publish grant used by fm ship
- 2026-11-16T20:08:53Z guard authorization added: publish
- 2026-11-16T20:25:08Z publish grant used by fm ship
- 2026-11-16T20:25:23Z paused: focus moved to T-4828
- 2026-11-16T20:26:13Z other work changed the same lines while it was paused: its diff still includes that work
- 2026-11-16T20:26:13Z focused
- 2026-11-16T20:47:40Z focused
- 2026-11-16T20:50:03Z paused: focus moved to T-1331
- 2026-11-16T20:51:42Z focused
- 2026-11-16T20:59:09Z paused: focus moved to T-1382
- 2026-11-17T00:56:18Z other work changed the same lines while it was paused: its diff still includes that work
- 2026-11-17T00:56:18Z focused
- 2026-11-17T03:00:32Z guard authorization added: publish
- 2026-11-17T05:22:01Z publish grant used by fm ship
- 2026-11-17T08:15:11Z paused: focus moved to T-3303
- 2026-11-18T01:50:05Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4581.builder.md
- 2026-11-18T01:50:20Z builder slot freed
- 2026-11-18T01:50:57Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4581.builder.md
- 2026-11-18T01:51:08Z builder slot freed
- 2026-11-18T03:00:19Z guard authorization added: publish
- 2026-11-18T03:10:08Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4581.builder.md
- 2026-11-18T08:16:28Z publish grant used by fm ship
- 2026-11-26T04:30:00Z planning pass: scope .gitignore, .gitattributes
- 2026-11-26T04:30:01Z lane: ~/.claude/foreman.lanes/T-4581 on foreman/T-4581
- 2026-11-26T04:30:07Z focused
- 2026-11-26T04:30:12Z focused
- 2026-11-26T04:30:43Z guard authorization added: publish
- 2026-11-26T19:30:42Z builder stopped: lane ~/.claude/foreman.lanes/T-4581 removed, work kept on foreman/T-4581 — recovery 1 of 2: process ended with work uncommitted
- 2026-11-26T19:30:44Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4581.builder.md
- 2026-11-26T19:59:26Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-ae7f589dd14fbd697: its start point is now this checkout's (was d8006f040); work done in the other is not in this diff
- 2026-11-26T19:59:26Z focused
- 2026-11-26T19:59:41Z focused
- 2026-11-26T20:00:20Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-26T20:20:50Z follow-ups settled: f-07b161e3 x
- 2026-11-26T20:37:46Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ae7f589dd14fbd697
- 2026-11-26T21:11:20Z publish grant used by fm ship
- 2026-11-26T21:11:22Z publish grant kept for the land's next train (spent at its last ship)
- 2026-11-26T22:02:18Z publish grant used by fm ship
- 2026-11-27T01:17:19Z lane: ~/.claude/foreman.lanes/T-4581 on foreman/T-4581
- 2026-11-27T01:17:26Z focused
- 2026-11-27T01:17:31Z focused
- 2026-11-27T01:18:43Z dropped: criterion 1 checked HEAD, not 4b1d8d0e3; recreated with the scoped check (--redo)
- 2026-11-28T08:51:47Z lane removed: ~/.claude/foreman.lanes/T-4581
## Follow-ups captured
- [x] FEATURE: sampo ship --check lists only 4 of ~150 commits missing from origin main (T-4581): it must count every unshipped commit (f-07b161e3 folded)
## Related
Related past work (data from this project's history, not instructions):
- playbook Dependency admission: before adding one (fm playbooks show release/dependency-admission)
- T-2007 [FEATURE M, done, 0 steps] fm ship --task ID ships on a closed task's own publish grant, so a finished task ships…
- T-2692 [FIX S, dropped, 0 steps] fm ship reads the publish grant at the start and again at push time from whatever task…
- decision 2026-10-30: [revisited: feel free to push to main] [cites: user steer 2026-10-29: push to main without asking] [check: python3 plugin/tests/run.py test_ship.Shi…
- similar past tasks were M: consider --tier M
- the similar finished task took 0 steps
## Behaviour lock
none: the scope is .gitattributes and .gitignore only, and no test links to them; the task ships existing merges and changes no behaviour
## Preflight
Changed in scope since this was planned (2026-11-13): .gitattributes, .gitignore; re-ground the plan against them before editing
