---
id: T-10544
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/work.py, plugin/agents/fm-worker.md, plugin/templates/brief-kind.md, plugin/tests/test_work.py]
depends_on: [T-10542, T-10543]
source: user
created: 2026-12-03T19:07:04Z
updated: 2026-12-03T19:07:04Z
asked: derived
parent: T-10491
big_key: c3
big_sig: 5d3664fb
harness_plan: big
---
# Task workspace and worker role
## Raw request
> Child c3 of T-10491 (Sampo works beyond code: a request that is not a code change (research, a document, an…): Task workspace and worker role
> CONTEXT: the user, 2026-12-03: "and stuff from things like grokbot, etc. not specific to code, etc. integrations wtih a bunch of things, able to granularly configure everything, humans in the loop at any point, or fully automatic, etc." Asked right after "what about all of the features? like that multi machine/organization stuff?" (T-6407 Sampo Factory, T-4311 other machines).
## Interpretation
T-10491's Design, the interfaces this child touches:
- none names its files: read T-10491's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] workspace() makes state/work/T-N once, inside() accepts a path under it and refuses .. and symlink escapes, and the worker role file lists no code-edit tool — verify with `python3 -m pytest plugin/tests/test_work.py::NonCodeWorkspace -q`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write work.py (workspace, inside, list of produced files) and the fm-worker agent file with its tool list, then the per-kind brief template  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:07:04Z created
## Follow-ups captured
