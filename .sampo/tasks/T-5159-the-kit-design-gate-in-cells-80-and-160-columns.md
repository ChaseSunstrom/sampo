---
id: T-5159
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/panelqa.py, plugin/tests/test_panel_qa.py]
depends_on: [T-5158]
source: user
created: 2026-11-19T06:11:12Z
updated: 2026-11-26T01:51:14Z
parent: T-4327
big_key: k16
big_sig: f20619a0
harness_plan: big
batched_in: T-6781
---
# The kit design gate in cells: 80 and 160 columns
## Raw request
> Child k16 of T-4327 (The panel kit): The kit design gate in cells: 80 and 160 columns
## Interpretation
T-4327's Design, the interfaces this child touches:
- decision: the gate is code, never a model: plugin/lib/sampo/panelqa.py and sampo panels qa [SPEC|--live] check text boxes (inside the panel, no overlap, cut only with an ellipsis), ink coverage of the content box, text contrast of 4.5 to 1 or more (panelkit.contrast), and cell rows (no blank panel, words whole), at the kind minimum, default and twice default size, dark and light, three styles, SVG (k9) and cells at 80 and 160 columns (k16), at t 0, 0.25, 0.5 and 0.75; a fault the gate finds in a kind is fixed in its drawing (k17), never waived
- note: sampo panels qa is the kit share of T-3755 (captured: a UI QA gate every UI lane passes): the SVG-box and cell-grid checks for kit panels; the page DOM, pane and design-lens parts stay in T-3755, which calls plugin/lib/sampo/panelqa.py for kit panels
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo panels qa also draws every panel through panelcells.grid at 80 and 160 columns at the four phases and fails a blank cell panel, a word cut without an ellipsis and a row wider than its panel, naming renderer cells and the width; one seeded fault per check exits 1 and a clean spec exits 0 — verify with `python3 plugin/tests/run.py test_panel_qa`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests with one seeded cell fault per check, then the cell checks in panelqa.py over panelcells.grid  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:11:12Z created
- 2026-11-26T01:51:14Z batched into T-6781
## Follow-ups captured
