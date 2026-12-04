---
id: T-5313
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/bus.py, plugin/tests/test_boxes.py]
depends_on: [T-5296]
source: user
created: 2026-11-19T06:13:47Z
updated: 2026-11-26T01:51:21Z
parent: T-4335
big_key: c1
big_sig: 3f7aeb10
harness_plan: big
batched_in: T-6794
---
# Box health record: each added box reach, disk and pause read over ssh, refreshed past ten minutes
## Raw request
> Child c1 of T-4335 (Operations): Box health record: each added box reach, disk and pause read over ssh, refreshed past ten minutes
## Interpretation
T-4335's Design, the interfaces this child touches:
- decision: no new module: box health lives in bus.py beside remotes, refresh and fleet, and the key watch in models.py beside secrets_path, secret_pairs and _key. A new module owes an fm shim, a MASTER.md bullet and a docs/map line (the gatemap.predict docs rule), and MASTER.md with files-lib-1 to 3 is being rewritten by the T-3516 lane.
- relied on: T-4208 (built: a bare lease drop releases only the callers own, bus.py cmd_lease drop branch, test_claims.test_drop_releases_only_the_callers_leases_and_force_names_a_foreign_one; the task itself is still captured and can be closed as done by T-3371).
## Assumptions (confidence)
## Acceptance criteria
- [ ] a stub ssh on PATH answering with a box field, a publickey refusal, a host key failure, exit 127 and a timeout gives five health records named apart (ok, key refused, host key changed, no sampo, unreachable); a box added with FM_PATH none reads its disk from df -Pk; an older box answering without the box field reads disk not reported; bus.box_stale is true only past ten minutes and then starts one detached refresh — verify with `python3 plugin/tests/run.py test_boxes`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests: a stub ssh script on PATH per outcome, a fixture state folder and a stand-in for the detached start  <- CURRENT
2. [ ] bus.ssh_reason; the box field in sampo conductor --json (lanes.disk_usage, lanes.disk_level, c.pause_info); refresh stores reach, disk, pause and at in remote-NAME.json; the df -Pk probe for FM_PATH none; bus.box_health and bus.box_stale with BOX_S 600
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:47Z created
- 2026-11-19T06:20:09Z set depends_on=['T-5296']
- 2026-11-26T01:51:21Z batched into T-6794
## Follow-ups captured
