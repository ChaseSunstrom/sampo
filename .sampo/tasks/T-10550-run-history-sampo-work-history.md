---
id: T-10550
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/workhist.py, plugin/tests/test_workhist.py, plugin/lib/sampo/cli.py]
depends_on: [T-10548, T-10549]
source: user
created: 2026-12-03T19:07:04Z
updated: 2026-12-03T19:07:04Z
asked: derived
parent: T-10491
big_key: c9
big_sig: 004c60fc
harness_plan: big
---
# Run history: sampo work history
## Raw request
> Child c9 of T-10491 (Sampo works beyond code: a request that is not a code change (research, a document, an…): Run history: sampo work history
> CONTEXT: the user, 2026-12-03: "and stuff from things like grokbot, etc. not specific to code, etc. integrations wtih a bunch of things, able to granularly configure everything, humans in the loop at any point, or fully automatic, etc." Asked right after "what about all of the features? like that multi machine/organization stuff?" (T-6407 Sampo Factory, T-4311 other machines).
## Interpretation
T-10491's Design, the interfaces this child touches:
- none names its files: read T-10491's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] history lists each non-code task and order run with its status, reason and evidence, newest first, and a waiting-on-a-person run says which draft or ask it waits on — verify with `python3 -m pytest plugin/tests/test_workhist.py::WorkHistory -q`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] read the ledger events of non-code tasks and the outbox states into rows and register the sampo work history verb  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:07:04Z created
## Follow-ups captured
