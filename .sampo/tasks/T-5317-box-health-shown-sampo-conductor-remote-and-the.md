---
id: T-5317
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/bus.py, plugin/lib/sampo/doctor.py, plugin/tests/test_boxes.py]
depends_on: [T-5313, T-5297]
source: user
created: 2026-11-19T06:13:47Z
updated: 2026-12-02T19:12:10Z
parent: T-4335
big_key: c5
big_sig: 0ed98d60
harness_plan: big
batched_in: T-6794
---
# Box health shown: sampo conductor remote and the doctor boxes line
## Raw request
> Child c5 of T-4335 (Operations): Box health shown: sampo conductor remote and the doctor boxes line
## Interpretation
T-4335's Design, the interfaces this child touches:
- decision: no new module: box health lives in bus.py beside remotes, refresh and fleet, and the key watch in models.py beside secrets_path, secret_pairs and _key. A new module owes an fm shim, a MASTER.md bullet and a docs/map line (the gatemap.predict docs rule), and MASTER.md with files-lib-1 to 3 is being rewritten by the T-3516 lane.
- relied on: T-4208 (built: a bare lease drop releases only the callers own, bus.py cmd_lease drop branch, test_claims.test_drop_releases_only_the_callers_leases_and_force_names_a_foreign_one; the task itself is still captured and can be closed as done by T-3371).
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo conductor remote names each box with its one health line (reach, disk free and level, pause owner and lift, age) and a box never read says not read yet; the doctor boxes line reads the records only (a stub ssh that records its calls is never called), fails on a box at disk fail, warns on a refused key, an unreachable box or a record older than an hour, and passes with no box added — verify with `python3 plugin/tests/run.py test_boxes`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests over seeded remote-NAME.json records  <- CURRENT
2. [ ] bus.box_line and its use in the conductor remote listing (text and --json); doctor check_boxes registered with the other doctor checks
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:47Z created
- 2026-11-19T06:20:13Z set depends_on=['T-5313', 'T-5297']
- 2026-11-26T01:51:21Z batched into T-6794
## Follow-ups captured
- [ ] FEATURE: - bus.py:1266 — `os.unlink` on `remote-<args.words[1]>.json` has no name check; validate it (f-d8c3e587 discovered)
