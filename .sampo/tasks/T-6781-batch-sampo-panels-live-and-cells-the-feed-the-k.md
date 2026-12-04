---
id: T-6781
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/cards/_lib/panelkit.py, plugin/lib/fmpanelqa.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/measure.py, plugin/lib/sampo/panelqa.py, plugin/lib/sampo/panels.py, plugin/lib/sampo/rune.py, plugin/tests/fixtures/panel_pins.json, plugin/tests/test_genesis_levels.py, plugin/tests/test_measure_kit.py, plugin/tests/test_moons_verbs.py, plugin/tests/test_panel_pins.py, plugin/tests/test_panel_qa.py, plugin/tests/test_panels_live.py]
depends_on: [T-3051, T-3733, T-3734, T-3736, T-5005, T-5150, T-5154, T-5155, T-5156, T-5179, T-5180, T-5184, T-5185, T-5260, T-5263, T-5314, T-5332]
source: user
created: 2026-11-26T01:51:14Z
updated: 2026-11-26T01:51:14Z
asked: derived
batch: [T-5157, T-5158, T-5159, T-5160, T-5161, T-5162, T-5188, T-5335]
---
# Batch: sampo panels live and --cells: the feed…; The kit design gate in SVG: sampo panel…; The kit design gate in cells…
## Raw request
> T-5157: Child k8 of T-4327 (The panel kit): sampo panels live and --cells: the feed drawn from this machine
> T-5158: Child k9 of T-4327 (The panel kit): The kit design gate in SVG: sampo panels qa
> T-5159: Child k16 of T-4327 (The panel kit): The kit design gate in cells: 80 and 160 columns
> T-5160: Child k17 of T-4327 (The panel kit): Every kind passes the gate
> T-5161: Child k11 of T-4327 (The panel kit): The measure kit-gaps
> T-5162: Child k10 of T-4327 (The panel kit): Pinned drawings and the kit version
> T-5188: Child k10 of T-4338 (Moons at scale): The moons verbs: ground, held, draw and grow --hours
> T-5335: Child export of T-4339 (Depth): genesis.json carries the level stack
## Interpretation
Reading 1: do T-5157, T-5158, T-5159, T-5160, T-5161, T-5162, T-5188, T-5335 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6781. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-5157: sampo panels live builds the snapshot, writes its spec with --json, and draws it as svg pairs (--out DIR), one page (--html), the terminal (--term) or cells JSON (--cells, --frames N, --width N) in a fresh project and in one with lanes, tasks and tests; sampo panels render SPEC --cells prints the same JSON for a spec file at 80 and 160 columns — verify with `python3 plugin/tests/run.py test_panels_live`
- [ ] T-5158: sampo panels qa [SPEC|--live] checks every panel at the minimum, default and twice default size, dark and light, three styles, in SVG at t 0, 0.25, 0.5 and 0.75 for text outside its panel, overlapping text, a cut without an ellipsis, an empty content box and text contrast under 4.5 to 1; one seeded faulty drawing per check exits 1 naming kind, size, theme, style, renderer, phase and fault, and a clean spec exits 0 — verify with `python3 plugin/tests/run.py test_panel_qa`
- [ ] T-5159: sampo panels qa also draws every panel through panelcells.grid at 80 and 160 columns at the four phases and fails a blank cell panel, a word cut without an ellipsis and a row wider than its panel, naming renderer cells and the width; one seeded fault per check exits 1 and a clean spec exits 0 — verify with `python3 plugin/tests/run.py test_panel_qa`
- [ ] T-5160: sampo panels qa exits 0 over panelkit.sample_spec in each of the three styles and over panelfeed.spec of the empty, typical and huge fixture snapshots: every fault the gate finds in a kind is fixed in its drawing, never waived — verify with `python3 plugin/tests/run.py test_panel_qa`
- [ ] T-5161: sampo panels qa logs a panel_qa ledger event with its fault count, and sampo measure kit-gaps --max 0 exits 0 after a clean run and 1 after a run with a fault, listed among the measure names — verify with `python3 plugin/tests/run.py test_measure_kit`
- [ ] T-5162: panel_pins.json holds a digest per kind, size, theme and renderer under panelkit.KIT_VERSION; a changed drawing with the same version fails naming the kind, a kind with no pin fails, and sampo panels pin rewrites the pins only when KIT_VERSION changed — verify with `python3 plugin/tests/run.py test_panel_pins`
- [ ] T-5188: sampo moons ground, held --sample N, draw --gen N --max K --dry-run and grow --keep N --hours H reach their functions with those arguments and print one line each and their --json; funnel --status adds the grounded and held counts; grow --hours on a held store exits with the busy code, while ground, held and draw run with the store held — verify with `python3 plugin/tests/run.py test_moons_verbs`
- [ ] T-5335: the kalevala block of genesis.json carries levels from the journal (level, round, last choice or not enough signal, spent of its share, sessions, compactions), absent below depth 3, and a damaged or torn journal never breaks the export — verify with `python3 plugin/tests/run.py test_genesis_levels`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-5157: failing tests in plugin/tests/test_panels_live.py, then the live action and the --cells and --frames flags in cmd_panels routing the spec to the existing writers  <- CURRENT
2. [ ] T-5158: failing tests with one seeded fault per check, then the checks in panelqa.py over text boxes from the kit glyph metrics, panelkit.contrast and panelmotion.frame, and the qa action
3. [ ] T-5159: failing tests with one seeded cell fault per check, then the cell checks in panelqa.py over panelcells.grid
4. [ ] T-5160: run the gate over the samples and the feed fixtures, a failing test per faulty kind, then each drawing fixed in panelkit.py
5. [ ] T-5161: failing tests over a seeded ledger and one real qa run, then the panel_qa event in panelqa.py and kit-gaps in MEASURES
6. [ ] T-5162: failing tests in plugin/tests/test_panel_pins.py, then KIT_VERSION, the pin action and the first pins file
7. [ ] T-5188: on rune.py as T-3051 left it (it edits the moonshot branch)
8. [ ] T-5188: tests first through the CLI entry with the functions faked
9. [ ] T-5188: choices and flags in cli.py, dispatch in rune.py's moonshot branch
10. [ ] T-5335: tests first; rune._kalevala (rune.py:1227) adds the levels block from kalevala_journal.rows and across
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:51:14Z created
## Follow-ups captured
