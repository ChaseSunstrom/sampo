---
id: T-10539
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/connectors/mail.py, plugin/lib/sampo/connectors/calendar.py, plugin/tests/fixtures/fake_mail_calendar.py, plugin/tests/test_connectors_mail_calendar.py]
depends_on: [T-10533, T-10534]
source: user
created: 2026-12-03T19:06:49Z
updated: 2026-12-03T19:06:49Z
asked: derived
parent: T-10492
big_key: c10
big_sig: 1bc36274
harness_plan: big
---
# Mail and calendar connector definitions
## Raw request
> Child c10 of T-10492 (Integrations with many services through one connector layer (chat and messaging, email,…): Mail and calendar connector definitions
> CONTEXT: the user, 2026-12-03: "and stuff from things like grokbot, etc. not specific to code, etc. integrations wtih a bunch of things, able to granularly configure everything, humans in the loop at any point, or fully automatic, etc." Asked right after "what about all of the features? like that multi machine/organization stuff?" (T-6407 Sampo Factory, T-4311 other machines).
## Interpretation
T-10492's Design, the interfaces this child touches:
- none names its files: read T-10492's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] a mail connector searches and reads (read), saves a reply as a draft and sends only after a human sends the draft; a calendar connector lists events (read) and creates one (act); all against a local fake — verify with `python3 plugin/tests/run.py test_connectors_mail_calendar`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the failing tests: search, read, draft held in the outbox, event created only after a yes  <- CURRENT
2. [ ] write mail.py and calendar.py as kinds over http.py (a JSON mail API shape) with their action tables and the fake
3. [ ] run the tests
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:06:49Z created
## Follow-ups captured
