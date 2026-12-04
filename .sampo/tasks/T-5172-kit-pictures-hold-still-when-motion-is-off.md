---
id: T-5172
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/web/live/board.js, plugin/tests/test_board_motion.py]
depends_on: [T-5170, T-3736]
source: user
created: 2026-11-19T06:11:25Z
updated: 2026-11-26T01:51:15Z
parent: T-4328
big_key: motion
big_sig: 52e73fae
harness_plan: big
batched_in: T-6782
---
# Kit pictures hold still when motion is off
## Raw request
> Child motion of T-4328 (The live page and the Board): Kit pictures hold still when motion is off
## Interpretation
T-4328's Design, the interfaces this child touches:
- interface: boardkit.svg(key, scheme, hash) draws the kind body only (panelkit.panel_svg nested, panelkit.theme from the Board board-tokens.json, the same theme helper T-5001 custompanels uses, never a second); cached by hash, LRU bounded; boardkit.project_accent(slug) is the one project colour (board.js PCOL order)
- interface: board.js mounts one panel per board.kit entry of view board, in order: its HTML chrome (numbered chip, title, accent label, foot) around the fetched svg, refetched only when the hash changes; SampoBoard.mountKit(el, entry) is exported for the Network view and for custom panels (T-5002, T-5003); the mount, update and boardModel calls live.js makes keep working
- decision: motion is the kit SMIL (T-4327 k4 with the T-3736 helpers; the T-3734 data-p, data-drift and data-globe marks are retired there): the browser plays it, board.js pauses every mounted kit svg and seeks it to 0 (pauseAnimations, setCurrentTime) under Still, reduced motion and a hidden tab and plays it again after, and kit panels add no requestAnimationFrame work
## Assumptions (confidence)
## Acceptance criteria
- [ ] every kind boardkit renders moves only by the kit SMIL subset (no script, no CSS animation), and every mounted kit svg on the Board is paused at time 0 under Still, reduced motion and a hidden tab, plays again when they lift, and kit panels start no requestAnimationFrame of their own — verify with `python3 plugin/tests/run.py test_board_motion`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] one hold function in board.js on the Still control, the reduced-motion query and visibilitychange; a test renders every kit kind through boardkit and lists any animation element outside the subset, and drives the hold under node with stub svgs  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:11:25Z created
- 2026-11-19T06:18:53Z set depends_on=['T-5170', 'T-3736']
- 2026-11-26T01:51:15Z batched into T-6782
## Follow-ups captured
