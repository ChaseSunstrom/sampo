---
id: T-5315
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/models.py, plugin/tests/test_keys.py]
depends_on: [T-5217]
source: user
created: 2026-11-19T06:13:47Z
updated: 2026-11-26T01:51:21Z
parent: T-4335
big_key: c3
big_sig: 7a664200
harness_plan: big
batched_in: T-6794
---
# Keys read: the secrets file, each profile key_env and refused answers, never a value
## Raw request
> Child c3 of T-4335 (Operations): Keys read: the secrets file, each profile key_env and refused answers, never a value
## Interpretation
T-4335's Design, the interfaces this child touches:
- decision: no new module: box health lives in bus.py beside remotes, refresh and fleet, and the key watch in models.py beside secrets_path, secret_pairs and _key. A new module owes an fm shim, a MASTER.md bullet and a docs/map line (the gatemap.predict docs rule), and MASTER.md with files-lib-1 to 3 is being rewritten by the T-3516 lane.
## Assumptions (confidence)
## Acceptance criteria
- [ ] models.key_check names a secrets file others can read or another user owns, a configured profile whose key_env is unset, and a profile whose stub http.server on loopback (no model) answered 401 or 403, recorded through models.note_refused from complete and embed; a later answer that is neither clears it; no key value appears in any line or JSON — verify with `python3 plugin/tests/run.py test_keys`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests with a temporary SAMPO_SECRETS file, a fixture models.json and a loopback stub answering 401, then 403, then 200  <- CURRENT
2. [ ] models.key_check and models.note_refused (a small state file of profile name, status and time; names and statuses only)
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:47Z created
- 2026-11-19T06:20:10Z set depends_on=['T-5217']
- 2026-11-26T01:51:21Z batched into T-6794
## Follow-ups captured
