---
id: T-5176
type: CLEAN
tier: M
status: planned
priority: normal
scope: [plugin/web/live/board.js, plugin/tests/test_board.py]
depends_on: [T-5174]
source: user
created: 2026-11-19T06:11:25Z
updated: 2026-11-26T01:51:15Z
parent: T-4328
big_key: unpaint
big_sig: 3d10c657
harness_plan: big
batched_in: T-6783
---
# The Board keeps no canvas painter the kit replaced
## Raw request
> Child unpaint of T-4328 (The live page and the Board): The Board keeps no canvas painter the kit replaced
## Interpretation
T-4328's Design, the interfaces this child touches:
- interface: boardkit.svg(key, scheme, hash) draws the kind body only (panelkit.panel_svg nested, panelkit.theme from the Board board-tokens.json, the same theme helper T-5001 custompanels uses, never a second); cached by hash, LRU bounded; boardkit.project_accent(slug) is the one project colour (board.js PCOL order)
- interface: board.js mounts one panel per board.kit entry of view board, in order: its HTML chrome (numbered chip, title, accent label, foot) around the fetched svg, refetched only when the hash changes; SampoBoard.mountKit(el, entry) is exported for the Network view and for custom panels (T-5002, T-5003); the mount, update and boardModel calls live.js makes keep working
- decision: motion is the kit SMIL (T-4327 k4 with the T-3736 helpers; the T-3734 data-p, data-drift and data-globe marks are retired there): the browser plays it, board.js pauses every mounted kit svg and seeks it to 0 (pauseAnimations, setCurrentTime) under Still, reduced motion and a hidden tab and plays it again after, and kit panels add no requestAnimationFrame work
## Assumptions (confidence)
## Acceptance criteria
- [ ] with a board.kit entry for every panel the Board opens no canvas: the painters and model code of the nine Board panels, the five T-3731 panels and Big tasks are gone, the mount, update and boardModel calls live.js makes still work, and test_board checks its data and All mode cases against board.kit — verify with `python3 plugin/tests/run.py test_board`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] delete the replaced painters and their model code in board.js (deletions are most of the diff); move the painter cases of test_board.py to the kit entries; a node test over a full board.kit counts canvases  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:11:25Z created
- 2026-11-26T01:51:15Z batched into T-6783
## Follow-ups captured
- [ ] FIX: no test covers gh failing (it should expect a state other than "reading"); the test at test_board.py:266 bakes in the drop-the-newest behaviour (f-cd646dde discovered)
