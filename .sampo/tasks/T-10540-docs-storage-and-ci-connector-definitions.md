---
id: T-10540
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/connectors/docs.py, plugin/lib/sampo/connectors/storage.py, plugin/lib/sampo/connectors/cipipeline.py, plugin/tests/fixtures/fake_docs_storage_ci.py, plugin/tests/test_connectors_docs_storage_ci.py]
depends_on: [T-10533]
source: user
created: 2026-12-03T19:06:50Z
updated: 2026-12-03T19:06:50Z
asked: derived
parent: T-10492
big_key: c11
big_sig: 587c6c9b
harness_plan: big
---
# Docs, storage and CI connector definitions
## Raw request
> Child c11 of T-10492 (Integrations with many services through one connector layer (chat and messaging, email,…): Docs, storage and CI connector definitions
> CONTEXT: the user, 2026-12-03: "and stuff from things like grokbot, etc. not specific to code, etc. integrations wtih a bunch of things, able to granularly configure everything, humans in the loop at any point, or fully automatic, etc." Asked right after "what about all of the features? like that multi machine/organization stuff?" (T-6407 Sampo Factory, T-4311 other machines).
## Interpretation
T-10492's Design, the interfaces this child touches:
- none names its files: read T-10492's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] a docs connector reads and searches pages and writes one (act); a storage connector lists, downloads and uploads (upload is act); a CI connector lists runs, reads a run's status and triggers one (act); all against a local fake — verify with `python3 plugin/tests/run.py test_connectors_docs_storage_ci`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the failing tests with the fake: the access class of each action, an upload and a trigger held until a yes  <- CURRENT
2. [ ] write the three kinds over http.py with their action tables and the fake
3. [ ] run the tests
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:06:50Z created
## Follow-ups captured
