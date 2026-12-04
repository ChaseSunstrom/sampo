---
id: T-5321
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/kalevala.py, plugin/tests/test_kalevala_inputs.py, docs/map/files-lib-2.md]
depends_on: [T-3845, T-5037, T-5025]
source: user
created: 2026-11-19T06:13:50Z
updated: 2026-11-26T01:51:22Z
parent: T-4336
big_key: direction-feed
big_sig: 4f215c20
harness_plan: big
batched_in: T-6796
---
# Kalevala gen feeds the direction's scorecard into the next generation's pack
## Raw request
> Child direction-feed of T-4336 (The inputs): Kalevala gen feeds the direction's scorecard into the next generation's pack
## Interpretation
T-4336's Design, the interfaces this child touches:
- note: relied on, in a lane: T-5037 plugin/lib/sampo/kalevala.py _inputs, _inputs_text, _caps_text and _inputs_change: gen snapshots the held-out scorecard (rune.scorecard) and the long row (rune.card_long), select records the change; its _inputs_change returns None when the held-out scorecard is unreadable, which drops the long row too, and its _caps_text names weak held-out rows only, never the long row
## Assumptions (confidence)
## Acceptance criteria
- [ ] gen keeps scorecard.compute rows (name, value, bar, ok) under inputs.direction in the manifest and gen-N/setup.md; every tower pack names the measures past their bar and a long-horizon row that is not ahead, with no scenario id; select writes each input's before and after into select.md and lineage even when the held-out scorecard is unreadable; a scorecard that raises never stops a gen; the inputs are read before the project lock, so a compute stub that takes the project lock itself still reads — verify with `python3 plugin/tests/run.py test_kalevala_inputs`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests first in plugin/tests/test_kalevala_inputs.py on a temp state, scorecard.compute stubbed with a passing, a failing and an unread row, and one stub that takes the project lock  <- CURRENT
2. [ ] extend _inputs, _inputs_text, _caps_text and _inputs_change in kalevala.py with the direction key, the change recorded per input; gen and select call _inputs before c.lock
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:50Z created
- 2026-11-19T06:20:20Z set depends_on=['T-3845', 'T-5037', 'T-5025']
- 2026-11-26T01:51:22Z batched into T-6796
## Follow-ups captured
