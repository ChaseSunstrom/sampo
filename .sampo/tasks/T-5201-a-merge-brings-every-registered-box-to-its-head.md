---
id: T-5201
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/reach.py, plugin/tests/test_reach_boxes.py]
depends_on: [T-5198, T-5200]
source: user
created: 2026-11-19T06:11:46Z
updated: 2026-11-26T01:51:10Z
parent: T-4311
big_key: c4
big_sig: 90b7be66
harness_plan: big
batched_in: T-6773
---
# A merge brings every registered box to its head
## Raw request
> Child c4 of T-4311 (Other machines within a minute): A merge brings every registered box to its head
## Interpretation
T-4311's Design, the interfaces this child touches:
- note: companions: c1 adds plugin/lib/fmreach.py (test_rename_aliases wants an old-path shim per module), one MASTER.md bullet (test_docs wants one per module) and a docs/map entry; T-3516 (parked, triaged REWORK) rewrites every MASTER.md bullet on the trunk it lands on, so c1 does not wait on it
- interface: reach.needs(root, a, b) -> {"now": [paths], "reload": [paths], "restart": [paths], "read": [paths]} in plugin/lib/sampo/reach.py: what a running session must do for the change between commits a and b; one path-pattern table kept as data in the module
## Assumptions (confidence)
## Acceptance criteria
- [ ] after a fixture merge a stand-in ssh on PATH pushes the head into each registered box clone as sampo-latest and runs its update --from there once per box, box_live records each status, head and seconds since the merge, an unreachable box and a refusal are recorded lines while the train still succeeds, a merge in a repo that is not the Sampo checkout pushes nowhere, and a merge during a running fan-out makes it go once more with the new head — verify with `python3 plugin/tests/run.py test_reach_boxes`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests with a fixture Sampo checkout, two box clones (one dirty) and an ssh shim on PATH that runs the remote command locally  <- CURRENT
2. [ ] reach.push_boxes (detached through python3 -m sampo.reach, one marker per project with again, boxes in parallel, bus.remotes for the list, the box checkout from its registered fm path) and its call from reach.after_merge
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:11:46Z created
- 2026-11-26T01:51:10Z batched into T-6773
## Follow-ups captured
