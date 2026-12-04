---
id: T-3755
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-07T22:59:00Z
updated: 2026-11-29T17:39:33Z
done_in: T-6676
---
# UI work catches its own layout flaws before anyone sees it (the user had to point out an…
## Raw request
> FIX!: UI work catches its own layout flaws before anyone sees it (the user had to point out an empty grid slot beside TESTS, 2026-11-07: 'I shouldnt even need to say stuff like that'). A UI QA gate every UI lane passes before it reports, as rule plus check: (1) automatic layout checks on each screenshot's source (the pane's cell grid, the web page's DOM through the headless browser, SVG boxes): no empty grid slot or orphan panel, no text cut where the full text is the point (IDs, titles) without a rule and a place showing it whole, nothing overlapping, clipped or touching a border, no panel mostly empty or crammed, rows of equal height, both themes and narrow/wide/tall; (2) a design-lens reviewer pass on the screenshots against the reference, whose findings the builder fixes unasked; (3) the checklist in fm-builder.md's UI section, the ui-design skill and every UI brief, so the gate runs without being told
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-07T22:59:00Z created
- 2026-11-08T00:02:19Z T-3765 brainstorm folds in: C29 screenshot-vs-reference critic (shot.py:422, critique.py:220, design.py:824 exist; add the reference compare and a layout lint: empty slots, cut words, overlap), C15 run it as a pre-show step before any UI screenshot reaches the user
- 2026-11-10T14:40:23Z steer audit T-4115: root R6 UI shipped without self-QA is the top root (17 steers, 14 repeats); shot.py has no layout assertions; render each view at three sizes and fail on empty grid slots, overflow, clipping
- 2026-11-26T01:50:20Z batched into T-6676
- 2026-11-29T17:39:33Z done in T-6676 (batch)
## Follow-ups captured
