---
id: T-5337
type: FEATURE
tier: M
status: planned
priority: normal
scope: [site/genesis/genesis.js, site/genesis/genesis.css, plugin/tests/test_genesis_rings.py]
depends_on: [T-5335, T-5182]
source: user
created: 2026-11-19T06:14:02Z
updated: 2026-11-26T01:49:54Z
parent: T-4339
big_key: ring
big_sig: 93abf0d2
harness_plan: big
batched_in: T-6637
---
# The Rune page draws the stack, one ring per level
## Raw request
> Child ring of T-4339 (Depth): The Rune page draws the stack, one ring per level
## Interpretation
T-4339's Design, the interfaces this child touches:
- none names its files: read T-4339's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] genesis.js run under node with a stub DOM draws one ring per level of the kalevala block with its round and last choice or not enough signal, nothing when the block has no levels, and escapes a hostile choice text — verify with `python3 plugin/tests/run.py test_genesis_rings`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] tests first, with the stub DOM in the test itself (plugin/tests/genesis_page.js belongs to T-4338 k14), then genesis.js draws the rings in the Kalevala section and genesis.css styles them in both themes and at phone width  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:14:02Z created
- 2026-11-19T06:20:24Z set depends_on=['T-5335', 'T-5182']
- 2026-11-26T01:49:54Z batched into T-6637
## Follow-ups captured
