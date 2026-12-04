---
id: T-10545
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/outbox.py, plugin/tests/test_outbox.py, plugin/lib/sampo/cli.py]
depends_on: [T-10542, T-10544]
source: user
created: 2026-12-03T19:07:04Z
updated: 2026-12-03T19:07:04Z
asked: derived
parent: T-10491
big_key: c4
big_sig: db5f53b7
harness_plan: big
---
# Outbox: drafts, approval, sinks
## Raw request
> Child c4 of T-10491 (Sampo works beyond code: a request that is not a code change (research, a document, an…): Outbox: drafts, approval, sinks
> CONTEXT: the user, 2026-12-03: "and stuff from things like grokbot, etc. not specific to code, etc. integrations wtih a bunch of things, able to granularly configure everything, humans in the loop at any point, or fully automatic, etc." Asked right after "what about all of the features? like that multi machine/organization stuff?" (T-6407 Sampo Factory, T-4311 other machines).
## Interpretation
T-10491's Design, the interfaces this child touches:
- none names its files: read T-10491's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] a message from a routine stays a draft, send refuses an unapproved draft, an approved draft reaches a fake sink once and never twice, and the file sink writes it under the workspace — verify with `python3 -m pytest plugin/tests/test_outbox.py::OutboxDrafts -q`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write outbox.py with the draft record (state file, status draft, approved, sent, discarded), the Sink interface and the file and notify sinks, then the sampo outbox verbs  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:07:04Z created
## Follow-ups captured
