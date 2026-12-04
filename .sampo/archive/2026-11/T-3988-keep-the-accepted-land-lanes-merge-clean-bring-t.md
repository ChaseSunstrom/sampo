---
id: T-3988
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-08T19:08:42Z
updated: 2026-11-08T19:16:49Z
base: 16fb5f3a3ce3c588094b6ce924932ca46014ba38
base_tree: 62202a2f16e4bd04fb71741f9597f0421c8407da
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-08T19:08:44Z
plan0_scope: []
verified: strong
---
# Keep the accepted land lanes merge-clean: bring T-3973's foreman/build merge into T-3954 and T-3963 so the land doesn't park them on train.py
## Raw request
> Keep the accepted land lanes merge-clean: bring T-3973's foreman/build merge into T-3954 and T-3963 so the land doesn't park them on train.py
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] T-3954 and T-3963 branches merge cleanly onto HEAD — verify with `git merge-tree --write-tree --name-only --no-messages HEAD worktree-agent-ac63089a6d894d70a`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] merge worktree-agent-abd38134646976db6 into both lanes, resolve train.py, run test_lane_land in each
## Resume here
## Docs impact
none: merge commits only
## Verification evidence
- (step 1) `git merge-tree --write-tree --name-only --no-messages HEAD worktree-agent-ac63089a6d894d70a && git merge-tree --write-tree --name-only --no-messages HEAD worktree-agent-a17be0212936c9af8` → exit 0 · a4fbf0e17ffc623a1fa8a025315af7770c2e56f1 / b1d11fe364f85f4a20f78d8abccfd5ace518091b [ran] [tree 62202a2f16e4] [world 3c28630d6b] (2026-11-08T19:14:21Z)
- (ac 1) `git merge-tree --write-tree --name-only --no-messages HEAD worktree-agent-ac63089a6d894d70a` → exit 0 · a4fbf0e17ffc623a1fa8a025315af7770c2e56f1 [ran] [tree 62202a2f16e4] [world 3c28630d6b] (2026-11-08T19:16:44Z)
- (audit edge) `read the train.py conflict in T-3963's lane (the _land init line) and resolved it to keep T-3963's stale set, T-3973's restart flag and T-3849's shipped; T-3954 merged cleanly; ran test_lane_land in both lanes and test_split in T-3954's` → both branches now merge onto HEAD with no conflict (merge-tree clean); both test runs OK [tree 62202a2f16e4] (2026-11-08T19:16:44Z)
- (audit self) `read the train.py conflict in T-3963's lane (the _land init line) and resolved it to keep T-3963's stale set, T-3973's restart flag and T-3849's shipped; T-3954 merged cleanly; ran test_lane_land in both lanes and test_split in T-3954's` → no findings [tree 62202a2f16e4] (2026-11-08T19:16:44Z)
## Log
- 2026-11-08T19:08:42Z created
- 2026-11-08T19:08:44Z focused
- 2026-11-08T19:08:44Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-08T19:16:40Z scope: the edits are the two lanes' merge commits and T-3963's train.py conflict line, the task's whole point
- 2026-11-08T19:16:49Z done
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3500 [FEATURE M, done, 4 steps] Sampo lands its own lanes: the builder's return records the changelog line, lesson and numbers, and sampo lane land trains, closes, par…
- T-3757 [FIX M, active, 4 steps] Performance stays fixed: a CPU regression gate on every merge. The user asked why CPU is…
- T-3907 [FIX S, active, 1 steps] A task closed inside its own lane (sampo task finish in foreman.lanes/T-N) is never…
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
- similar past tasks were M: consider --tier M
- the similar finished task took 4 steps
## Regression test
none: a merge resolution with no behaviour of its own; test_lane_land in both merged lanes (and test_split in T-3954's) is the check
## Lessons
- Lanes that touch one hub function conflict serially as each lands; merge the first accepted lane into the later ones before the train, not after a park
