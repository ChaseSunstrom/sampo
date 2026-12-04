---
id: T-5157
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/panels.py, plugin/lib/sampo/cli.py, plugin/tests/test_panels_live.py]
depends_on: [T-5150, T-5154, T-3734, T-3733, T-5263]
source: user
created: 2026-11-19T06:11:12Z
updated: 2026-11-26T01:51:14Z
parent: T-4327
big_key: k8
big_sig: 846a2f4a
harness_plan: big
batched_in: T-6781
---
# sampo panels live and --cells: the feed drawn from this machine
## Raw request
> Child k8 of T-4327 (The panel kit): sampo panels live and --cells: the feed drawn from this machine
## Interpretation
T-4327's Design, the interfaces this child touches:
- note: finished, the panel kit (plugin/cards/_lib/panelkit.py, driven by sampo panels in plugin/lib/sampo/panels.py) is the one model of every mechanism kind Sampo shows: each kind draws from one spec as SVG and as terminal cells, moves by one motion model in the page and in cells, is bound to Sampo own live data by one feed, and is held to a code design gate, pinned drawings and a measure, so m2 (T-4328, live page and Board), m3 (T-4329, mod and sampo code TUI) and m4 (T-4331, site and README) only mount it.
- relied on: T-3662 (done: the kit, 13 kinds, SVG, calling cards), T-3659 (done: the Board, board.collect), T-3701 (done: the mod in the Board look), T-3734 (in a lane: --html page and --term cells from the kit SVG; creates plugin/lib/sampo/panelterm.py, plugin/lib/sampo/panelhtml.py and plugin/tests/test_panels_html.py), T-3736 (in a lane: eight moving kinds with the SMIL helpers; rewrites plugin/cards/_lib/panelkit.py), T-3733 (in a lane: sampo panels plan for any project; rewrites plugin/lib/sampo/panels.py and plugin/tests/test_panels.py), T-5001 (in a lane: custom panel sources), T-3731 (in a lane: SESSIONS, ASKS, SHIP and CI, USAGE, GUARD collectors in board.py), T-5027 (in a lane: board.bigs, the big-task tree data), T-5005 (in a lane: sampo measure)
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo panels live builds the snapshot, writes its spec with --json, and draws it as svg pairs (--out DIR), one page (--html), the terminal (--term) or cells JSON (--cells, --frames N, --width N) in a fresh project and in one with lanes, tasks and tests; sampo panels render SPEC --cells prints the same JSON for a spec file at 80 and 160 columns — verify with `python3 plugin/tests/run.py test_panels_live`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests in plugin/tests/test_panels_live.py, then the live action and the --cells and --frames flags in cmd_panels routing the spec to the existing writers  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:11:12Z created
- 2026-11-19T06:18:45Z set depends_on=['T-5150', 'T-5154', 'T-3734', 'T-3733', 'T-5263']
- 2026-11-26T01:51:14Z batched into T-6781
## Follow-ups captured
- [ ] FEATURE: - CHANGELOG.md and plugin/lib/sampo/panels.py:4 kind lists omit load (f-db00d143 discovered)
