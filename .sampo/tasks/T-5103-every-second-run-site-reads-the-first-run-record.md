---
id: T-5103
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/tests/test_first_failure_sites.py]
depends_on: [T-5095, T-5096, T-5097, T-5102, T-5046, T-5047]
source: user
created: 2026-11-19T06:10:26Z
updated: 2026-11-26T01:51:09Z
parent: T-4309
big_key: c5
big_sig: b7c8ec8f
harness_plan: big
batched_in: T-6772
---
# Every second-run site reads the first run record
## Raw request
> Child c5 of T-4309 (Tests cost what changed): Every second-run site reads the first run record
## Interpretation
T-4309's Design, the interfaces this child touches:
- none names its files: read T-4309's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] a scan of release.py, lanes.py, train.py and cli.py fails when a function that runs a test command a second time (lanes.pm_rerun_cmd, release._rerun_red, a flake rerun of the same command) does not stamp its first run with a run id and read the record (core.first_failures or core.run_record) — verify with `python3 plugin/tests/run.py test_first_failure_sites`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] walk the four modules ASTs, list each rerun site with its first run, and fail naming the file, function and line of one that reads no record; a site whose command can never be tests/run.py is exempt by name with its reason  <- CURRENT
2. [ ] a fixture module with one unstamped rerun makes the scan fail
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:10:26Z created
- 2026-11-19T06:18:05Z set depends_on=['T-5095', 'T-5096', 'T-5097', 'T-5102', 'T-5046', 'T-5047']
- 2026-11-26T01:51:09Z batched into T-6772
## Follow-ups captured
