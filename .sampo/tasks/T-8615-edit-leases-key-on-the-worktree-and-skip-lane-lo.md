---
id: T-8615
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T05:46:34Z
updated: 2026-12-04T01:03:17Z
asked: verbatim
builder: 2026-12-04T01:03:17Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
---
# Edit leases key on the worktree and skip lane-local and scratch files
## Raw request
> FIX: Edit leases key on the worktree and skip lane-local and scratch files
>   lease forced_drop 1,360 events (789 where the dropper is the holder); lease block 1,060.
>   Cause: bus.py after_edit (about bus.py:596-630) and conflict (about bus.py:915-985) key on bare paths such as ANDON.md, without the worktree; mine() (bus.py:1034-1049) is False for another task under a shared session id.
>   Fix: key leases by worktree and path; skip lane-local and scratch paths; mine() matches the task, not only the session.
> CONTEXT: The user asked on 2026-11-29: "Can all coand failures, agent failures, review failures, be entirely mined in detail and have batch task fixes so stuff like them stops happening, but not 1-1, just genuinely all issues." Mined: the ledger since 2026-11-22 (23,386 lens findings, 4,713 tripwire flags, every command, agent and review failure event), grouped by root cause. Each item below is one class: fix the class, not the instance, and fold the overlapping tasks it names into it.
> DONE-WHEN: two lanes editing their own ANDON.md never conflict, and a real same-file clash still blocks :: python3 plugin/tests/run.py test_bus
## Interpretation
Reading 1 (chosen): the lease key (_lease_rel in plugin/lib/sampo/bus.py, used by after_edit, conflict, cmd_lease) must name the worktree for lane-local untracked files, not only .fm-scratch (T-7341 did that): ANDON.md, git-ignored per worktree, keys bare today, so two lanes editing their own ANDON.md clash (lease_block 1,060, forced_drop 1,360 of which 789 by the holder itself); and the lease ledger's mine() in cmd_lease must match the task, not only the shared session id, so a drop does not need --force for a same-session lease under another task. Real same-file clashes on tracked files (same rel in the shared tree) must still block. Reading 2 (ruled out): key every lease by worktree plus path; that would make two lanes editing the same tracked file never conflict and lose the real-clash block the DONE-WHEN requires, and the merge would meet the overlap blind.
## Assumptions (confidence)
## Acceptance criteria
- [ ] Two lanes' own ANDON.md each take and keep a lease without refusal or forced drop, and the key shows the worktree path — verify with `python3 plugin/tests/run.py test_leases -k T8615`
- [ ] A real same-file clash on a tracked file in the shared tree still blocks — verify with `python3 plugin/tests/run.py test_bus`
- [ ] A bare drop or forced drop by a session over its own lease under a task its caller does not hold is decided by the task, not only the session id, with a test — verify with `python3 plugin/tests/run.py test_leases -k T8615_mine`
- [ ] lease.forced_drop events and holder-is-dropper drops fall: a lane that drops its own task's lease, and a lane that drops a leftover lease of its own closed task, log no lease.forced_drop and need no --force; a drop of a live sibling task's lease still needs --force and logs it — verify with `python3 plugin/tests/run.py test_leases -k T8615_forced`
- [ ] lease block falls: an edit by a lane to its own ANDON.md or .fm-scratch file logs no lease_block while another lane holds the same bare name, and mine() matches the task, not only the session, so a lane's drop of its own task's lease never counts another task's as its own — verify with `python3 plugin/tests/run.py test_leases -k T8615_block`
## Non-goals
## Approach (options → choice → why)
Option 1: extend _lease_rel with a LANE_LOCAL set (.fm-scratch, ANDON.md at the root) keyed by the resolved worktree path; fix mine() so a lease of this session under a task that is neither the active one nor closed is the sibling's and a drop of it is refused without --force while a lease of this session whose task is closed or whose lane is gone is mine; likely outcome: both counters fall, small diff (about 30 lines + tests). Option 2: use-what-exists: ask git check-ignore for every edited path and key all ignored files by worktree; likely outcome: general (covers any lane-local file) but a subprocess per edit on the hook path, which the speed standing refuses unless cached per root. Option 3: do-less: only add ANDON.md to the scratch rule; fails if: the 789 holder-is-dropper forced drops come from mine() and stay. Option 4: key every lease by worktree; fails if: two lanes on one tracked file stop conflicting, the done-when real clash test goes red. Choice 1 (70%): smallest change that fixes both named causes; read the ignore list once per process (cache of .git/info/exclude plus .gitignore names is the follow-up if more lane-local files show up).
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write failing tests in plugin/tests/test_leases.py: two lanes each leasing ANDON.md (cmd_lease take and after_edit), and mine() for a same-session lease under another task  <- CURRENT
2. [ ] Extend _lease_rel in plugin/lib/sampo/bus.py so lane-local root files (ANDON.md next to .fm-scratch) key by resolved worktree path; make cmd_lease mine() match the task for same-session leases; keep listings showing the path
3. [ ] Run test_leases, test_bus and test_robustness; add an edge test that a tracked file clash across lanes still blocks; sampo check --affected
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_leases -k T8615` → ✗ exit 1 · run.py: no test matches test_leases with -k T8615 [ran] [world c30dcdb9a4] (2026-12-03T19:12:52Z)
- (ac 2) `python3 plugin/tests/run.py test_bus` → ✗ exit 124 (timed out after 247.467s) · run.py: got a CPU slot after 30 s / timed out after 247.467s [ran] [world c30dcdb9a4] (2026-12-03T19:12:52Z)
- (ac 3) `python3 plugin/tests/run.py test_leases -k T8615_mine` → ✗ exit 1 · run.py: no test matches test_leases with -k T8615_mine [ran] [world c30dcdb9a4] (2026-12-03T19:12:52Z)
- (ac 4) `python3 plugin/tests/run.py test_leases -k T8615_forced` → ✗ exit 1 · run.py: no test matches test_leases with -k T8615_forced [ran] [world c30dcdb9a4] (2026-12-03T19:12:52Z)
- (ac 5) `python3 plugin/tests/run.py test_leases -k T8615_block` → ✗ exit 1 · run.py: no test matches test_leases with -k T8615_block [ran] [world c30dcdb9a4] (2026-12-03T19:12:52Z)
- (ac 1) `python3 plugin/tests/run.py test_leases -k T8615` → ✗ exit 1 · run.py: no test matches test_leases with -k T8615 [ran] [world c30dcdb9a4] (2026-12-04T01:03:00Z)
- (ac 3) `python3 plugin/tests/run.py test_leases -k T8615_mine` → ✗ exit 1 · run.py: no test matches test_leases with -k T8615_mine [ran] [world c30dcdb9a4] (2026-12-04T01:03:00Z)
- (ac 4) `python3 plugin/tests/run.py test_leases -k T8615_forced` → ✗ exit 1 · run.py: no test matches test_leases with -k T8615_forced [ran] [world c30dcdb9a4] (2026-12-04T01:03:00Z)
- (ac 5) `python3 plugin/tests/run.py test_leases -k T8615_block` → ✗ exit 1 · run.py: no test matches test_leases with -k T8615_block [ran] [world c30dcdb9a4] (2026-12-04T01:03:00Z)
## Log
- 2026-11-30T05:46:34Z created
- 2026-11-30T06:55:27Z overlap: T-8682 (in T-8689) claims sweep sites under a lease and returns a dead lane's sites when it expires; use the same lease ledger (brainstorm T-8623)
- 2026-12-04T01:03:17Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8615.builder.md
## Follow-ups captured
