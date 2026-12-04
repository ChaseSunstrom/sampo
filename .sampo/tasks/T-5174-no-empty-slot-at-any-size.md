---
id: T-5174
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/web/live/board.css, plugin/web/live/board.js, plugin/tests/test_board_slots.py]
depends_on: [T-5170, T-5172, T-3739]
source: user
created: 2026-11-19T06:11:25Z
updated: 2026-11-26T01:51:15Z
parent: T-4328
big_key: slots
big_sig: 1a78c15b
harness_plan: big
batched_in: T-6782
---
# No empty slot at any size
## Raw request
> Child slots of T-4328 (The live page and the Board): No empty slot at any size
## Interpretation
T-4328's Design, the interfaces this child touches:
- interface: boardkit.svg(key, scheme, hash) draws the kind body only (panelkit.panel_svg nested, panelkit.theme from the Board board-tokens.json, the same theme helper T-5001 custompanels uses, never a second); cached by hash, LRU bounded; boardkit.project_accent(slug) is the one project colour (board.js PCOL order)
- interface: board.js mounts one panel per board.kit entry of view board, in order: its HTML chrome (numbered chip, title, accent label, foot) around the fetched svg, refetched only when the hash changes; SampoBoard.mountKit(el, entry) is exported for the Network view and for custom panels (T-5002, T-5003); the mount, update and boardModel calls live.js makes keep working
- decision: motion is the kit SMIL (T-4327 k4 with the T-3736 helpers; the T-3734 data-p, data-drift and data-globe marks are retired there): the browser plays it, board.js pauses every mounted kit svg and seeks it to 0 (pauseAnimations, setCurrentTime) under Still, reduced motion and a hidden tab and plays it again after, and kit panels add no requestAnimationFrame work
- decision: the grid packer starts from T-3739 fillRow (the last shown panel takes the rest of its row, which already replaces the nth-of-type rule of board.css:50) and also closes the holes a span leaves mid-grid when it does not fit the row it would start, for any panel count, span and hidden set; each panel height follows its kind aspect so the picture fills it
## Assumptions (confidence)
## Acceptance criteria
- [ ] under node the packer leaves no hole for every panel count from 1 to 24 with spans 1 to 3 and any hidden set at 1, 2 and 3 columns; in the headless page at 360, 390, 700, 900, 1199, 1200, 1600 and 2560 px wide, dark and light, with 9, 17, 22 and 24 panels and a layout with spans and hidden panels, every grid row is full, each picture fills at least four fifths of its panel body, no title or id is cut without its full text in a title attribute, nothing overlaps and nothing scrolls sideways — verify with `python3 plugin/tests/run.py test_board_slots`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-3739 fillRow grows into a packer that also closes the holes a span leaves mid-grid; panel heights from each kind aspect; the node and page tests over the size grid  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:11:25Z created
- 2026-11-19T06:18:53Z set depends_on=['T-5170', 'T-5172', 'T-3739']
- 2026-11-26T01:51:15Z batched into T-6782
## Follow-ups captured
