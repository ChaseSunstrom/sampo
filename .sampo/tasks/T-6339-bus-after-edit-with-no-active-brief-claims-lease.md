---
id: T-6339
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: [T-6238]
source: discovered
created: 2026-11-25T08:55:36Z
updated: 2026-12-02T02:52:56Z
asked: derived
done_in: T-6620
---
# bus.after_edit with no active brief claims leases under task None and skips the builder_returned guard, so a returned builder's later edits renew leases release(task) never drops; and bus._own_task loads every brief on each conflict call under a pilot env
## Raw request
> bus.after_edit with no active brief claims leases under task None and skips the builder_returned guard, so a returned builder's later edits renew leases release(task) never drops; and bus._own_task loads every brief on each conflict call under a pilot env
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] an edit with no active brief takes no lease a returned task's release misses, and _own_task reads the briefs at most once per process per mtime — verify with `python3 plugin/tests/run.py test_bus -k NoneTaskLease`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test-first: NoneTaskLease red on trunk  <- CURRENT
2. [ ] after_edit resolves the task from the lane path (as conflict does) or takes no lease; cache _own_task's brief read
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-25T08:55:36Z created
- 2026-11-25T08:55:44Z set depends_on=['T-6238']
- 2026-11-25T09:10:23Z also from T-6238's final round (LOW, not done): _task_of_lane compares lane realpath with a normpath'd edit path (symlinked project path misses); a fix session's edit lease tagged edit is dropped by a later return of the same task; _mark_builder has two retry idioms and release keeps a speculative by parameter; the main session's lease after a return has no test pinning it
- 2026-11-25T09:22:15Z steer: 2026-11-25 T-6238 accepted under the round-cap rule (4 reviews, MEDIUM/LOW only). Fix these too: (1) bus.py:516-520 act is None covers open/blocked/deferred briefs, so a lane whose brief is not active takes no edit lease at all (fix round widened the rule; restore a lease for a lane whose builder has not returned); (2) bus.py:48 _task_of_lane returns the first non-closed brief in filename order, so an older blocked/deferred sibling on the same lane shadows the active task; (3) a plain git worktree that no brief names is treated as a lane (core.py:3744); (4) after_edit + _own_task load briefs twice under the bus lock (one load, fast path); (5) one lane-match rule shared by after_edit, active_brief and _task_of_lane; (6) LOWs: dead str branch of release(by), log text vs (5.0,15.0) literal, unreachable 'if not path', shared test helper, map line files-lib-1.md:63, CHANGELOG line for T-6238, return hook's 20 s stall
- 2026-11-25T09:23:27Z steer: also bus.after_edit (~495) reads a file past the read cap with _lines(path) or '' and takes no lease; T-6158 fixed the sibling conflict/auto_take (whole-file lease when cut) but its edit to after_edit was refused by T-6238's stale lease: same one-branch change
- 2026-11-26T01:49:41Z batched into T-6620
- 2026-12-02T02:52:56Z done in T-6620 (batch)
## Follow-ups captured
