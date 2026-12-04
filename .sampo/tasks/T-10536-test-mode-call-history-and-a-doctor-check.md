---
id: T-10536
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/connectors/health.py, plugin/lib/sampo/doctor.py, plugin/tests/test_connectors_health.py]
depends_on: [T-10531]
source: user
created: 2026-12-03T19:06:49Z
updated: 2026-12-03T19:06:49Z
asked: derived
parent: T-10492
big_key: c13
big_sig: 52663ba9
harness_plan: big
---
# Test mode, call history and a doctor check
## Raw request
> Child c13 of T-10492 (Integrations with many services through one connector layer (chat and messaging, email,…): Test mode, call history and a doctor check
> CONTEXT: the user, 2026-12-03: "and stuff from things like grokbot, etc. not specific to code, etc. integrations wtih a bunch of things, able to granularly configure everything, humans in the loop at any point, or fully automatic, etc." Asked right after "what about all of the features? like that multi machine/organization stuff?" (T-6407 Sampo Factory, T-4311 other machines).
## Interpretation
T-10492's Design, the interfaces this child touches:
- none names its files: read T-10492's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo connect test NAME runs a connector's safe probe through the gateway in dry-run (no write reaches the service), sampo connect history lists recent calls with status and reason, and doctor warns on a connector whose last three calls failed — verify with `python3 plugin/tests/run.py test_connectors_health`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the failing tests: dry-run send does not reach the fake, history rows, three failures warn and one success resets  <- CURRENT
2. [ ] write health.py (probe per kind, history read from the ledger events) and a check in doctor.py beside check_notify
3. [ ] run the tests
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:06:49Z created
## Follow-ups captured
