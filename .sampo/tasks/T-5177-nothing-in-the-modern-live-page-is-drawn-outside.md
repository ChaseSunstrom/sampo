---
id: T-5177
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/web/live/index.html, plugin/web/live/live.css, plugin/web/live/live.js, plugin/tests/test_live_offkit.py]
depends_on: [T-5166, T-5167, T-5168, T-5169, T-5173, T-5176]
source: user
created: 2026-11-19T06:11:25Z
updated: 2026-11-26T01:51:15Z
parent: T-4328
big_key: retire
big_sig: 270b64e7
harness_plan: big
batched_in: T-6782
---
# Nothing in the modern live page is drawn outside the kit
## Raw request
> Child retire of T-4328 (The live page and the Board): Nothing in the modern live page is drawn outside the kit
## Interpretation
T-4328's Design, the interfaces this child touches:
- interface: board.js mounts one panel per board.kit entry of view board, in order: its HTML chrome (numbered chip, title, accent label, foot) around the fetched svg, refetched only when the hash changes; SampoBoard.mountKit(el, entry) is exported for the Network view and for custom panels (T-5002, T-5003); the mount, update and boardModel calls live.js makes keep working
- decision: the Forge look stays an opt-in theme with its scene and its Network painter (it has no Board: live.js:1776); in the modern theme the old deck, counters, charts, ticker and rail lists are hidden because each figure has a Board panel (Cards and UI cards: Library; Moons: Moons funnel; Closed today; Calls: Models and the Network view; At work: Lanes and Jobs; Spend today: Usage; Queue: Sampo; focus: The loop; GPU; Jobs; Benchmarks; ticker: Events; rail: Sessions and Projects), and the Board canvas painters the kit replaced are deleted
## Assumptions (confidence)
## Acceptance criteria
- [ ] in the modern theme every visible picture at desktop and phone, dark and light, is a kit svg; a static check that runs without Chromium finds a modern-theme rule hiding each deck, counter, chart, ticker and rail element and names the Board panel that carries each figure they showed; the Forge look still draws its scene and its Network painter — verify with `python3 plugin/tests/run.py test_live_offkit`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] hide the deck, counters, charts, ticker and rail lists in the modern theme and stop live.js filling them there; the figure to panel table in the test; a page test lists any visible canvas or list outside the kit  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:11:25Z created
- 2026-11-26T01:51:15Z batched into T-6782
## Follow-ups captured
- [ ] FIX: concerns.user_facing counts files a builder's trunk merge brought into its lane (hooks attribute the merge's incoming files): T-5516 was refused a close for plugin/web/live/index.html, which only T-3130 changed. Read user-visible paths fro… (f-2917c266 discovered) — whole text: audits/T-5177.finding-2917c266.md
