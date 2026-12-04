---
id: T-10543
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/deliverable.py, plugin/tests/test_deliverable.py, plugin/lib/sampo/cli.py]
depends_on: [T-10542]
source: user
created: 2026-12-03T19:07:04Z
updated: 2026-12-03T19:07:04Z
asked: derived
parent: T-10491
big_key: c2
big_sig: 2f514fd0
harness_plan: big
---
# sampo check deliverable
## Raw request
> Child c2 of T-10491 (Sampo works beyond code: a request that is not a code change (research, a document, an…): sampo check deliverable
> CONTEXT: the user, 2026-12-03: "and stuff from things like grokbot, etc. not specific to code, etc. integrations wtih a bunch of things, able to granularly configure everything, humans in the loop at any point, or fully automatic, etc." Asked right after "what about all of the features? like that multi machine/organization stuff?" (T-6407 Sampo Factory, T-4311 other machines).
## Interpretation
T-10491's Design, the interfaces this child touches:
- none names its files: read T-10491's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] a document with a missing heading, a placeholder, or an unresolved citation fails, an analysis whose cell does not recompute from its source file fails, and a clean one passes — verify with `python3 -m pytest plugin/tests/test_deliverable.py::DeliverableCheck -q`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write deliverable.check for the document spec (headings, word bounds, placeholder words, citations resolving to workspace notes) and register the check verb beside check office  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:07:04Z created
## Follow-ups captured
