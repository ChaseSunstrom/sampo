---
id: T-5211
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/handover.py, plugin/lib/fmhandover.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/bus.py, MASTER.md, docs/map/files-lib-4.md, plugin/tests/test_handover.py]
depends_on: [T-5209, T-5199]
source: user
created: 2026-11-19T06:12:03Z
updated: 2026-11-30T09:55:49Z
parent: T-4317
big_key: c5
big_sig: 3b7f40c4
harness_plan: big
batched_in: T-6785
---
# Orchestrators hand work to orchestrators
## Raw request
> Child c5 of T-4317 (The council): Orchestrators hand work to orchestrators
## Interpretation
T-4317's Design, the interfaces this child touches:
- note: grounded: smith's guard runs the PreToolUse hook as fm-code-ID (smith.py:2349, Run.hook), the hook's bus note (hooks.py:3339 and _bus_note at hooks.py:3758) calls bus.note, whose bus.unread (bus.py:74) moves the seen mark, and Run.guard keeps only the permission decision, so today a sampo code run's mail is marked read and never shown
- interface: plugin/lib/sampo/handover.py: give(p, tid, to, sender, why) returns the record, take(p, hid, by), rows(p) and tree(p); a hand-off is a bus message of type hand naming the task, so its read receipt is the bus's; one given by an agent that holds a taken hand-off records that one as its parent, which makes the tree
- note: the close note goes in cli.py's task done path beside outcomes.record_close (cli.py near line 1136) and in the drop path, both in cli.py, which c5 owns; core.py is not needed
- note: bus.py's _for (bus.py:69) delivers only to a name of 6 or more characters by prefix, so a short name such as run never matches; handover.rows reads hand messages by their exact to field, and sampo run moves its own seen mark (seen-run) when it picks a handed task, so the receipt says read only then
- decision: a new module adds its plugin/lib shim (fmcouncil.py, fmhandover.py; test_rename_aliases requires one for every sampo module) and its MASTER.md module line (test_docs requires it) and docs/map/files-lib-4.md line: c1 for council.py, c5 for handover.py
- decision: file order: plugin/lib/sampo/cli.py is edited by c2, then c5, then c7; council.py and test_council.py by c1, then c7; smith.py by c2, then c3, then c4; bus.py by c5, then c4; MASTER.md and docs/map/files-lib-4.md by c1, then c5
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo hand give, take and list show each link as sent, read, taken or done from the bus receipt and the task's status, a hand-off given by a taker is its child in the tree, and the giver gets exactly one bus note when the task is done or dropped — verify with `python3 plugin/tests/run.py test_handover`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test first with two stub sessions and a three-link chain, closing one task by sampo task done and dropping another  <- CURRENT
2. [ ] then handover.py with its fmhandover shim and MASTER.md and docs/map/files-lib-4.md lines, the hand bus type, the sampo hand verb, and the close note in cli.py's done and drop paths
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:12:03Z created
- 2026-11-19T06:19:16Z set depends_on=['T-5209', 'T-5199']
- 2026-11-26T01:51:16Z batched into T-6785
## Follow-ups captured
- [ ] CLEAN: CLEAN: the lease listing says 'min left' while the conflict message now names a clock time (plugin/lib/sampo/bus.py, the lease listing near line 1145): one wording for both (f-b51d070d discovered)
- [ ] FEATURE: Cross-project shared proposal thread: one plan thread per feature with an owner per repo (kith, foreman, parlor, JARVIS box), built on bus.py and claims (T-3321). Split from T-6404. (f-fad16c15 discovered)
