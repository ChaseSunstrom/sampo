---
id: T-5319
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/bus.py, plugin/tests/test_box_repair.py]
depends_on: [T-5317]
source: user
created: 2026-11-19T06:13:47Z
updated: 2026-11-26T01:51:21Z
parent: T-4335
big_key: c7
big_sig: cfb17d51
harness_plan: big
batched_in: T-6794
---
# Box repair command: registered by the user, judged by the guard, run over ssh
## Raw request
> Child c7 of T-4335 (Operations): Box repair command: registered by the user, judged by the guard, run over ssh
## Interpretation
T-4335's Design, the interfaces this child touches:
- decision: no new module: box health lives in bus.py beside remotes, refresh and fleet, and the key watch in models.py beside secrets_path, secret_pairs and _key. A new module owes an fm shim, a MASTER.md bullet and a docs/map line (the gatemap.predict docs rule), and MASTER.md with files-lib-1 to 3 is being rewritten by the T-3516 lane.
- relied on: T-4208 (built: a bare lease drop releases only the callers own, bus.py cmd_lease drop branch, test_claims.test_drop_releases_only_the_callers_leases_and_force_names_a_foreign_one; the task itself is still captured and can be closed as done by T-3371).
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo conductor remote set NAME repair CMD stores the command only once cli.guard_stored passes it and shows it in sampo conductor remote; sampo conductor remote repair NAME runs sampo tidy --apply --lanes-only on that box over a stub ssh (with no NAME, each box whose record is at disk fail), or for a box with no Sampo its stored command after cli.guard_stored passes it again; a command the guard refuses is named and never run; a second repair of the same box within the hour starts nothing, and none starts when its stamp cannot be written; each run logs box_repair with the box name, what ran and the free space before — verify with `python3 plugin/tests/run.py test_box_repair`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests with a stub ssh on PATH that records its argv, and a stored command the guard refuses  <- CURRENT
2. [ ] the remote set and remote repair words in cmd_conductor (no new parser choice), the guard call at store and at run, the per-box hourly stamp written first, the box_repair ledger line
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:47Z created
- 2026-11-26T01:51:21Z batched into T-6794
## Follow-ups captured
