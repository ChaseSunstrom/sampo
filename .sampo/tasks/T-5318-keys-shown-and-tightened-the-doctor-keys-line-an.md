---
id: T-5318
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/doctor.py, plugin/tests/test_keys.py]
depends_on: [T-5315, T-5317]
source: user
created: 2026-11-19T06:13:47Z
updated: 2026-11-26T01:51:21Z
parent: T-4335
big_key: c6
big_sig: 96f67e6d
harness_plan: big
batched_in: T-6794
---
# Keys shown and tightened: the doctor keys line and sampo doctor --fix
## Raw request
> Child c6 of T-4335 (Operations): Keys shown and tightened: the doctor keys line and sampo doctor --fix
## Interpretation
T-4335's Design, the interfaces this child touches:
- none names its files: read T-4335's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] the doctor keys line lists the models.key_check findings and each box whose record reads key refused, by name and status only; sampo doctor --fix sets a secrets file the user owns to 600 and says so, leaves one another user owns untouched and named, and the line passes once nothing is found; no key value appears in the output — verify with `python3 plugin/tests/run.py test_keys`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests with a 644 secrets file, seeded box records and a stand-in owner for the other-user case  <- CURRENT
2. [ ] doctor check_keys and its --fix repair (chmod 600 only when the user owns the file); a login or a new key named with its one step
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:47Z created
- 2026-11-26T01:51:21Z batched into T-6794
## Follow-ups captured
