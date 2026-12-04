---
id: T-7550
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-28T01:54:19Z
updated: 2026-11-29T23:26:07Z
asked: derived
inferred_deps: [T-6300]
inferred_why: T-6300: named in its request
batched_in: T-8331
---
# T-6168 class-wall fix still to make at train.py::_run: each named test takes the raw run…
## Raw request
> T-6168 class-wall fix still to make at train.py::_run: each named test takes the raw run wall, and class_load/class_wall are deleted (its andon: one edit blocked by T-6300's lease on _run). The review's edge and intent findings on train.py:2434 stay open until it lands.
> (a follow-up captured on T-7189)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-28T01:54:19Z created
- 2026-11-29T23:26:07Z batched into T-8331
## Follow-ups captured
