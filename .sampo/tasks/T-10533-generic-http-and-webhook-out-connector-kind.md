---
id: T-10533
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/connectors/http.py, plugin/tests/fixtures/fake_http_service.py, plugin/tests/test_connectors_http.py]
depends_on: [T-10531]
source: user
created: 2026-12-03T19:06:49Z
updated: 2026-12-03T19:06:49Z
asked: derived
parent: T-10492
big_key: c4
big_sig: ac500f9e
harness_plan: big
---
# Generic HTTP and webhook-out connector kind
## Raw request
> Child c4 of T-10492 (Integrations with many services through one connector layer (chat and messaging, email,…): Generic HTTP and webhook-out connector kind
> CONTEXT: the user, 2026-12-03: "and stuff from things like grokbot, etc. not specific to code, etc. integrations wtih a bunch of things, able to granularly configure everything, humans in the loop at any point, or fully automatic, etc." Asked right after "what about all of the features? like that multi machine/organization stuff?" (T-6407 Sampo Factory, T-4311 other machines).
## Interpretation
T-10492's Design, the interfaces this child touches:
- none names its files: read T-10492's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] an http connector sends a GET or POST with a header token read from its secret ref to an allowlisted host on a local fake, refuses a host off the list and a loopback or private address unless allowed, caps the body and redirects, and never puts the token in a log or result — verify with `python3 plugin/tests/run.py test_connectors_http`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the failing tests against the local fake: allowed call, off-list host, private address, token never echoed, oversize body  <- CURRENT
2. [ ] write http.py (kind, actions get as read and post as send, allowlist, size caps, no cross-host redirect) and the fake service fixture
3. [ ] run the tests
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:06:49Z created
## Follow-ups captured
