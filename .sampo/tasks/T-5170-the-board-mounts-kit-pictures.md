---
id: T-5170
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/web/live/board.js, plugin/tests/test_board_mount.py]
depends_on: [T-5165, T-5029, T-3731, T-3739]
source: user
created: 2026-11-19T06:11:25Z
updated: 2026-11-29T11:14:09Z
parent: T-4328
big_key: mount
big_sig: 62363f0d
harness_plan: big
batched_in: T-6782
---
# The Board mounts kit pictures
## Raw request
> Child mount of T-4328 (The live page and the Board): The Board mounts kit pictures
## Interpretation
T-4328's Design, the interfaces this child touches:
- interface: boardkit.svg(key, scheme, hash) draws the kind body only (panelkit.panel_svg nested, panelkit.theme from the Board board-tokens.json, the same theme helper T-5001 custompanels uses, never a second); cached by hash, LRU bounded; boardkit.project_accent(slug) is the one project colour (board.js PCOL order)
- interface: board.js mounts one panel per board.kit entry of view board, in order: its HTML chrome (numbered chip, title, accent label, foot) around the fetched svg, refetched only when the hash changes; SampoBoard.mountKit(el, entry) is exported for the Network view and for custom panels (T-5002, T-5003); the mount, update and boardModel calls live.js makes keep working
- decision: motion is the kit SMIL (T-4327 k4 with the T-3736 helpers; the T-3734 data-p, data-drift and data-globe marks are retired there): the browser plays it, board.js pauses every mounted kit svg and seeks it to 0 (pauseAnimations, setCurrentTime) under Still, reduced motion and a hidden tab and plays it again after, and kit panels add no requestAnimationFrame work
## Assumptions (confidence)
## Acceptance criteria
- [ ] under node and in the headless page the Board draws one panel per board.kit entry in order with its chip, title, label and foot, fetches a picture only when its hash changes, drops scripts, on attributes and outside hrefs from it while SMIL with fragment hrefs stays, and keeps the canvas painter for a key with no entry — verify with `python3 plugin/tests/run.py test_board_mount`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] board.js turns board.kit entries into panels, fetches by hash, sanitizes and inserts the svg, and exports SampoBoard.mountKit; the mount, update and boardModel calls live.js makes keep working; tests with a fixture snapshot and a stub /api/panel  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:11:25Z created
- 2026-11-19T06:18:52Z set depends_on=['T-5165', 'T-5029', 'T-3731', 'T-3739']
- 2026-11-26T01:51:15Z batched into T-6782
## Follow-ups captured
- [ ] FEATURE: Board panels: no canvas text under 11px - re-lay the nine painted panels (board.js draws about 100 texts at 7-10px on hand-laid line pitches); remove the #board exemption in test_live_page's CANVAS_TEXT; shots at 1600, 900 and 390 in both … (f-62fe48f6 discovered) — whole text: audits/T-5170.finding-62fe48f6.md
- [ ] FEATURE: FEATURE: the narrow SHIP card (under 420px) never shows its unshipped commit count, board.js narrow branch (T-3731 review) (f-94fd5f16 discovered)
