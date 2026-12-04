---
id: T-10538
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/connectors/chat.py, plugin/lib/sampo/connectors/issues.py, plugin/tests/fixtures/fake_chat_issues.py, plugin/tests/test_connectors_chat_issues.py]
depends_on: [T-10533, T-10534]
source: user
created: 2026-12-03T19:06:49Z
updated: 2026-12-03T19:06:49Z
asked: derived
parent: T-10492
big_key: c9
big_sig: e28d2778
harness_plan: big
---
# Chat and issue tracker connector definitions
## Raw request
> Child c9 of T-10492 (Integrations with many services through one connector layer (chat and messaging, email,…): Chat and issue tracker connector definitions
> CONTEXT: the user, 2026-12-03: "and stuff from things like grokbot, etc. not specific to code, etc. integrations wtih a bunch of things, able to granularly configure everything, humans in the loop at any point, or fully automatic, etc." Asked right after "what about all of the features? like that multi machine/organization stuff?" (T-6407 Sampo Factory, T-4311 other machines).
## Interpretation
T-10492's Design, the interfaces this child touches:
- none names its files: read T-10492's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] a chat connector lists channels and reads messages (read) and posts one (send, a draft by default); an issue connector lists, reads, creates and comments (create and comment are act); all against one local fake — verify with `python3 plugin/tests/run.py test_connectors_chat_issues`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the failing tests with the fake: each action's access class, a post held as a draft, an issue created after a yes  <- CURRENT
2. [ ] write chat.py and issues.py as thin kinds over http.py with their action tables
3. [ ] run the tests
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:06:49Z created
## Follow-ups captured
