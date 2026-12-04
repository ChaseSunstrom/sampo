---
id: T-10551
type: FEATURE
tier: S
status: planned
priority: normal
scope: [docs/beyond-code.md, MASTER.md, plugin/tests/test_beyond_code_docs.py]
depends_on: [T-10550]
source: user
created: 2026-12-03T19:07:04Z
updated: 2026-12-03T19:07:04Z
asked: derived
parent: T-10491
big_key: c10
big_sig: 27771a33
harness_plan: big
---
# Docs and one worked example per kind
## Raw request
> Child c10 of T-10491 (Sampo works beyond code: a request that is not a code change (research, a document, an…): Docs and one worked example per kind
> CONTEXT: the user, 2026-12-03: "and stuff from things like grokbot, etc. not specific to code, etc. integrations wtih a bunch of things, able to granularly configure everything, humans in the loop at any point, or fully automatic, etc." Asked right after "what about all of the features? like that multi machine/organization stuff?" (T-6407 Sampo Factory, T-4311 other machines).
## Interpretation
T-10491's Design, the interfaces this child touches:
- none names its files: read T-10491's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] the doc names every kind, verb and setting the registry holds and each example command exists — verify with `python3 -m pytest plugin/tests/test_beyond_code_docs.py::BeyondCodeDocs -q`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write docs/beyond-code.md from kinds.KINDS and the verbs, add the MASTER.md map lines, then the test that compares the doc to the registry  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:07:04Z created
## Follow-ups captured
