---
id: T-10532
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/connectors/inbound.py, plugin/tests/test_connectors_inbound.py]
depends_on: [T-10530]
source: user
created: 2026-12-03T19:06:49Z
updated: 2026-12-03T19:06:49Z
asked: derived
parent: T-10492
big_key: c8
big_sig: d37c6331
harness_plan: big
---
# Inbound webhooks become captured tasks
## Raw request
> Child c8 of T-10492 (Integrations with many services through one connector layer (chat and messaging, email,…): Inbound webhooks become captured tasks
> CONTEXT: the user, 2026-12-03: "and stuff from things like grokbot, etc. not specific to code, etc. integrations wtih a bunch of things, able to granularly configure everything, humans in the loop at any point, or fully automatic, etc." Asked right after "what about all of the features? like that multi machine/organization stuff?" (T-6407 Sampo Factory, T-4311 other machines).
## Interpretation
T-10492's Design, the interfaces this child touches:
- none names its files: read T-10492's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo connect listen on port 0 accepts a POST with a valid HMAC signature and a fresh timestamp and captures a task from the mapped fields, and refuses a bad signature, a replayed or old request and a body over the cap, each with a ledger line — verify with `python3 plugin/tests/run.py test_connectors_inbound`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the failing tests over a real socket: valid, bad signature, replay, stale time, oversize, an unmapped route  <- CURRENT
2. [ ] write inbound.py (loopback server, HMAC check with the secret ref, replay window, route-to-capture map, rate cap) calling the same capture the orders use
3. [ ] run the tests
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:06:49Z created
## Follow-ups captured
