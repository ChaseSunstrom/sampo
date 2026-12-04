---
id: T-5326
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/kalevala_review.py, docs/map/files-lib-2.md, plugin/tests/test_kalevala_review.py]
depends_on: [T-5014, T-5271]
source: user
created: 2026-11-19T06:13:55Z
updated: 2026-11-26T01:51:22Z
parent: T-4337
big_key: c2
big_sig: 3018d4b1
harness_plan: big
batched_in: T-6796
---
# The generation's review: what shipped and its misses
## Raw request
> Child c2 of T-4337 (A generation is a GIANT task): The generation's review: what shipped and its misses
## Interpretation
T-4337's Design, the interfaces this child touches:
- none names its files: read T-4337's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] review lists the behaviour-changing closes since the gen opened, each milestone's status and the avoidable steers in the gen with their count, and write puts them in gen-N/review.md and the GIANT's Review section, with every model call patched to raise — verify with `python3 plugin/tests/run.py test_kalevala_review`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests first in plugin/tests/test_kalevala_review.py over a seeded ledger and steers book in a temp state  <- CURRENT
2. [ ] new module kalevala_review.py with review(p, n) and write(p, n, res), reading kalevala.registry and steermeter.rows; no fm shim (a new module has no old import path, and a shim needs its own MASTER.md bullet, which test_docs checks); one line in docs/map/files-lib-2.md under the fmkalevala entry
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:55Z created
- 2026-11-19T06:20:21Z set depends_on=['T-5014', 'T-5271']
- 2026-11-26T01:51:22Z batched into T-6796
## Follow-ups captured
