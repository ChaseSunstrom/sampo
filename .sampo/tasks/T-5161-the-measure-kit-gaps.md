---
id: T-5161
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/measure.py, plugin/lib/sampo/panelqa.py, plugin/tests/test_measure_kit.py]
depends_on: [T-5159, T-5005, T-5260]
source: user
created: 2026-11-19T06:11:12Z
updated: 2026-11-26T01:51:14Z
parent: T-4327
big_key: k11
big_sig: 1e3df58e
harness_plan: big
batched_in: T-6781
---
# The measure kit-gaps
## Raw request
> Child k11 of T-4327 (The panel kit): The measure kit-gaps
## Interpretation
T-4327's Design, the interfaces this child touches:
- decision: the gate is code, never a model: plugin/lib/sampo/panelqa.py and sampo panels qa [SPEC|--live] check text boxes (inside the panel, no overlap, cut only with an ellipsis), ink coverage of the content box, text contrast of 4.5 to 1 or more (panelkit.contrast), and cell rows (no blank panel, words whole), at the kind minimum, default and twice default size, dark and light, three styles, SVG (k9) and cells at 80 and 160 columns (k16), at t 0, 0.25, 0.5 and 0.75; a fault the gate finds in a kind is fixed in its drawing (k17), never waived
- note: sampo panels qa is the kit share of T-3755 (captured: a UI QA gate every UI lane passes): the SVG-box and cell-grid checks for kit panels; the page DOM, pane and design-lens parts stay in T-3755, which calls plugin/lib/sampo/panelqa.py for kit panels
- decision: the measure kit-gaps is the fault count of the latest sampo panels qa run, read from its panel_qa ledger event and registered in plugin/lib/sampo/measure.py MEASURES (T-5005)
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo panels qa logs a panel_qa ledger event with its fault count, and sampo measure kit-gaps --max 0 exits 0 after a clean run and 1 after a run with a fault, listed among the measure names — verify with `python3 plugin/tests/run.py test_measure_kit`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests over a seeded ledger and one real qa run, then the panel_qa event in panelqa.py and kit-gaps in MEASURES  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:11:12Z created
- 2026-11-19T06:18:46Z set depends_on=['T-5159', 'T-5005', 'T-5260']
- 2026-11-26T01:51:14Z batched into T-6781
## Follow-ups captured
