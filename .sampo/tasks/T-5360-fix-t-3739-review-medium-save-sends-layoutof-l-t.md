---
id: T-5360
type: FIX
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-19T12:54:50Z
updated: 2026-12-03T08:20:42Z
inferred_deps: [T-3739]
inferred_why: T-3739: named in its request
---
# FIX: T-3739 review (MEDIUM): save() sends layoutOf(L), the full nine-panel layout…
## Raw request
> FIX: T-3739 review (MEDIUM): save() sends layoutOf(L), the full nine-panel layout including values inherited from the global scope, and _board_layout writes it with replace=True. After a single drag in a project, that project's file pins order, every span, height and hidden, style and motion. Later global changes (for example unhiding cpu globally) no longer reach that project. This contradicts the 'sparse per-field project override merged over global' reading adopted in the dissent, and board.py's docstring says each scope file is partial. Fix: On a project-scope save, send only the fields that differ from the layout in force below it (the global or built-in one the page already has). Alternatively diff against layout_view(None) in _board_layout before layout_set, and drop fields equal to the fallback. Add a test that a global change still shows through an edited project. (wf_b27337d9-072-6/plugin/web/live/board.js:1436)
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
- 2026-11-19T12:54:50Z created
- 2026-12-03T08:20:42Z dropped: done on trunk: board.py:940 layout_set(replace, base) drops fields equal to the page's global (_inherited_dropped), live.py:1054 passes base; commit fa305e7c1b T-3739 review
## Follow-ups captured
