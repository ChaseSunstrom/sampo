---
id: T-5324
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/kalevala.py, plugin/tests/test_kalevala_inputs.py, docs/map/files-lib-2.md]
depends_on: [T-5321, T-5322, T-5005, T-5037, T-5025]
source: user
created: 2026-11-19T06:13:50Z
updated: 2026-11-26T01:51:22Z
parent: T-4336
big_key: measures-feed
big_sig: 05e2869e
harness_plan: big
batched_in: T-6796
---
# Each generation snapshots every registered sampo measure and records its change
## Raw request
> Child measures-feed of T-4336 (The inputs): Each generation snapshots every registered sampo measure and records its change
## Interpretation
T-4336's Design, the interfaces this child touches:
- note: relied on, in a lane: T-5037 plugin/lib/sampo/kalevala.py _inputs, _inputs_text, _caps_text and _inputs_change: gen snapshots the held-out scorecard (rune.scorecard) and the long row (rune.card_long), select records the change; its _inputs_change returns None when the held-out scorecard is unreadable, which drops the long row too, and its _caps_text names weak held-out rows only, never the long row
## Assumptions (confidence)
## Acceptance criteria
- [ ] gen keeps measure.summary of every name in measure.MEASURES over 7 days under inputs.measures and lists them in setup.md; select records each before and after; a measure that raises or has no row is kept as unread with its note; one whole-path test runs a stubbed scorecard, a graded long pair and a registered measure through gen and select — verify with `python3 plugin/tests/run.py test_kalevala_inputs`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests first in plugin/tests/test_kalevala_inputs.py, then the measures key in _inputs, _inputs_text and _inputs_change  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:50Z created
- 2026-11-19T06:20:21Z set depends_on=['T-5321', 'T-5322', 'T-5005', 'T-5037', 'T-5025']
- 2026-11-26T01:51:22Z batched into T-6796
## Follow-ups captured
