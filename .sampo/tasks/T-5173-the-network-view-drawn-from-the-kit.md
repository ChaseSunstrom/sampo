---
id: T-5173
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/boardspecs/net.py, plugin/web/live/live.js, plugin/web/live/live.css, plugin/tests/test_live_net_kit.py]
depends_on: [T-5170, T-3019, T-3130]
source: user
created: 2026-11-19T06:11:25Z
updated: 2026-11-26T01:51:15Z
parent: T-4328
big_key: net
big_sig: a68db8d7
harness_plan: big
batched_in: T-6782
---
# The Network view drawn from the kit
## Raw request
> Child net of T-4328 (The live page and the Board): The Network view drawn from the kit
## Interpretation
T-4328's Design, the interfaces this child touches:
- interface: board.js mounts one panel per board.kit entry of view board, in order: its HTML chrome (numbered chip, title, accent label, foot) around the fetched svg, refetched only when the hash changes; SampoBoard.mountKit(el, entry) is exported for the Network view and for custom panels (T-5002, T-5003); the mount, update and boardModel calls live.js makes keep working
- decision: the Forge look stays an opt-in theme with its scene and its Network painter (it has no Board: live.js:1776); in the modern theme the old deck, counters, charts, ticker and rail lists are hidden because each figure has a Board panel (Cards and UI cards: Library; Moons: Moons funnel; Closed today; Calls: Models and the Network view; At work: Lanes and Jobs; Spend today: Usage; Queue: Sampo; focus: The loop; GPU; Jobs; Benchmarks; ticker: Events; rail: Sessions and Projects), and the Board canvas painters the kit replaced are deleted
## Assumptions (confidence)
## Acceptance criteria
- [ ] in the modern theme the Network view shows one full-width arch picture (agents, tools and jobs, models, a packet per call) mounted by SampoBoard.mountKit in dark and light at desktop and phone, its calls still listed as text for screen readers, and the Forge look keeps its net painter — verify with `python3 plugin/tests/run.py test_live_net_kit`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] a view net spec in boardspecs/net.py over the snapshot flows; live.js mounts it in place of the net canvas painter in the modern theme only  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:11:25Z created
- 2026-11-19T06:18:53Z set depends_on=['T-5170', 'T-3019', 'T-3130']
- 2026-11-26T01:51:15Z batched into T-6782
## Follow-ups captured
