---
id: T-5292
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/tests/test_private_sink_inventory.py, plugin/lib/sampo/lanes.py]
depends_on: [T-5290, T-5033, T-5099]
source: user
created: 2026-11-19T06:13:37Z
updated: 2026-12-02T12:29:26Z
parent: T-4333
big_key: out
big_sig: 47598107
harness_plan: big
batched_in: T-6772
---
# --out targets and close lines in the private-sink inventory
## Raw request
> Child out of T-4333 (Inventories as tests): --out targets and close lines in the private-sink inventory
## Interpretation
T-4333's Design, the interfaces this child touches:
- relies on: T-5033 (repo-bound write and commit-message inventory, plugin/tests/test_private_sink_inventory.py; fm export, the lessons rule files, the CHANGELOG write in cli._changelog_line and the commit message in cli._commit_task route through redact_local strictly; change.py cmd_spec is already reviewed there as the user own wish; its audit left --out targets and lanes.close_line uninventoried; in a lane, built)
## Assumptions (confidence)
## Acceptance criteria
- [ ] the private-sink inventory counts a write to an --out target (args.out, a name bound from it, or a default joined under p.root) as bound for the repo and places the close line (the CHANGELOG write in cli._changelog_line and the commit message in cli._commit_task are seen as routed); every text --out writer is routed or reviewed with a reason, image, archive and binary writes are reviewed as no text, a synthetic unrouted --out write and a close line with its route removed are caught, and UNCLASSIFIED_MAX does not grow — verify with `python3 plugin/tests/run.py test_private_sink_inventory`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] in test_private_sink_inventory.py treat args.out (and a name bound from it) and a default joined under p.root as repo-bound targets; review image, archive and binary writes as no text; add negative controls for an --out write and for a close line without its route  <- CURRENT
2. [ ] run it: the outroute writers show as routed; review each other text --out writer with a reason saying why its text is no task or machine text; one that carries task text is routed in its own module with the scope widening logged; lanes.close_line changes only if the walk cannot see the route at the write
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:37Z created
- 2026-11-19T06:19:59Z set depends_on=['T-5290', 'T-5033', 'T-5099']
- 2026-11-26T01:51:09Z batched into T-6772
## Follow-ups captured
- [ ] FEATURE: Sink walk: _provably_local counts a call's path as placed when any node is p.dir, so c.write_atomic(os.path.join(p.dir, checkout), body) passes even when checkout is the repo root (pre-existing, test_private_sink_inventory.py ~294-302) (f-f8fd1eed discovered)
- [ ] FEATURE: Sink walk: _assigned misses item/attribute stores (d[0] = …), import, except-as, def and class bindings, so a name bound that way reads as local (test_private_sink_inventory.py ~206-219; the routing walk _nodes shares the table) (f-aa8a6474 discovered)
