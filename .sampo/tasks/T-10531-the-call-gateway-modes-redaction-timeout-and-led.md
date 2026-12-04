---
id: T-10531
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/connectors/gateway.py, plugin/tests/test_connectors_gateway.py]
depends_on: [T-10530]
source: user
created: 2026-12-03T19:06:49Z
updated: 2026-12-03T19:06:49Z
asked: derived
parent: T-10492
big_key: c3
big_sig: 58d97a25
harness_plan: big
---
# The call gateway: modes, redaction, timeout and ledger event
## Raw request
> Child c3 of T-10492 (Integrations with many services through one connector layer (chat and messaging, email,…): The call gateway: modes, redaction, timeout and ledger event
> CONTEXT: the user, 2026-12-03: "and stuff from things like grokbot, etc. not specific to code, etc. integrations wtih a bunch of things, able to granularly configure everything, humans in the loop at any point, or fully automatic, etc." Asked right after "what about all of the features? like that multi machine/organization stuff?" (T-6407 Sampo Factory, T-4311 other machines).
## Interpretation
T-10492's Design, the interfaces this child touches:
- none names its files: read T-10492's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] gateway.call runs an allowed read at once, holds an act in ask mode as pending and runs it after a yes, runs and then notifies in notify mode, refuses in off mode and when denied, redacts secrets in every result and log line, kills a call past its timeout, and writes one ledger event per call — verify with `python3 plugin/tests/run.py test_connectors_gateway`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the failing tests with the fake connector for each mode, the denial, a secret in a result, a hung call and the ledger event  <- CURRENT
2. [ ] write gateway.py (call, Result, the asker hook with a default that queues a grant-style row, timeout, redaction through secrets.py) and sampo connect call
3. [ ] run the tests
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:06:49Z created
## Follow-ups captured
