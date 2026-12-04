---
id: T-5267
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/modkit.py, plugin/lib/fmmodkit.py, plugin/lib/sampo/watch.py, plugin/lib/sampo/cli.py, MASTER.md, docs/map/files-lib-3.md, plugin/tests/test_modkit.py]
depends_on: [T-4327, T-3734, T-3736, T-5164, T-5266]
source: user
created: 2026-11-19T06:13:19Z
updated: 2026-11-26T01:51:19Z
parent: T-4329
big_key: modkit
big_sig: 38a5a9e8
harness_plan: big
batched_in: T-6791
---
# The view hands the mod kit panels as cells and SVG
## Raw request
> Child modkit of T-4329 (The mod and the terminal): The view hands the mod kit panels as cells and SVG
## Interpretation
T-4329's Design, the interfaces this child touches:
- interface: plugin/lib/sampo/modkit.py view(p, cols, have=None, svg=False) gives {digest, cols, panels: [{key, n, kind, title, what, accent, stat, foot}], frames: {key: [one Raster cells string per frame]}, svg: {key: text}}; frames and svg are left out when have equals digest; sampo ui --json --kit COLS [--kit-have DIGEST] [--kit-svg] puts it at view.kit
- decision: frames are drawn in the detached board-cache refresh (sampo ui --board-cache, watch.py:720, niced) from panelfeed.spec and panelcells.frames at the widths the mod last asked for, kept in cache/kit-COLS.json; the 2 s poll only reads that file and never draws (T-4312)
- note: T-3516 (a lane since 2026-11-07) renames every entry of MASTER.md and of the map files modkit and jobsview add one line to; they do not wait on it: a one-line add merges as every module added since has
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo ui --json --kit 60 carries view.kit with a digest and an entry per panel of the live feed (key, n, kind, title, what, accent, stat, foot), frames for each as Raster-ready base64 whose every cell is a printable one-column BMP code point, none when --kit-have names the same digest, each panel SVG under 131072 characters with --kit-svg, and the poll draws nothing: it reads what the board-cache refresh drew — verify with `python3 plugin/tests/run.py test_modkit`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests over a fixture snapshot; then modkit.view, its Raster encoding and its cache drawn in the board-cache refresh  <- CURRENT
2. [ ] the --kit, --kit-have and --kit-svg flags of sampo ui, view.kit in watch.py, the shim, its MASTER bullet and its map line
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:19Z created
- 2026-11-19T06:19:48Z set depends_on=['T-4327', 'T-3734', 'T-3736', 'T-5164', 'T-5266']
- 2026-11-26T01:51:19Z batched into T-6791
## Follow-ups captured
