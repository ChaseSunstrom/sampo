---
id: T-7308
type: FIX
tier: S
status: blocked
priority: normal
scope: [plugin/lib/sampo/live.py, plugin/web/live/live.js, plugin/tests/test_live.py, plugin/tests/test_live_page.py]
depends_on: []
source: discovered
created: 2026-11-27T10:48:00Z
updated: 2026-11-27T21:31:09Z
asked: derived
plan_verify: [python3 -m pytest plugin/tests/test_live.py plugin/tests/test_live_page.py -q]
base: 19830a26d6319118fbe0611df0870b7b42683726
base_tree: 8b76f5109e569c8d68a2f34f8009f569eaa9b407
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-27T21:28:58Z
plan0_scope: [plugin/lib/sampo/live.py, plugin/web/live/live.js, plugin/tests/test_live.py, plugin/tests/test_live_page.py]
builder_model: haiku
paused_tree: 8b76f5109e569c8d68a2f34f8009f569eaa9b407
---
# Live works list is capped at 5000 without a flag: say the page shows the first 5000 of total
## Raw request
> Live works list is capped at 5000 without a flag: say the page shows the first 5000 of total
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] the live works page says when it lists fewer than total — verify with `python3 plugin/tests/run.py test_live`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] flag the truncation in the payload and the page  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-27T10:48:00Z created
- 2026-11-27T12:29:36Z planning pass: scope plugin/lib/sampo/live.py, plugin/web/live/live.js, plugin/tests/test_live.py, plugin/tests/test_live_page.py
- 2026-11-27T21:28:52Z lane: ~/.claude/foreman.lanes/T-7308 on foreman/T-7308
- 2026-11-27T21:28:58Z focused
- 2026-11-27T21:28:58Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-27T21:29:09Z focused
- 2026-11-27T21:30:51Z blocked: Not reproducible on this branch: the live works list (/api/works, the works page, its 5000 cap) exists only on foreman/T-3111 (unmerged, blocked, check red). Main has no works gallery, so the cap is not in this lane's files. On foreman/T-3111 the cap is a per-page size (MAX_LISTED=5000 in worksgallery.py); works.js pages until it has all total and the page shows 'N works', so the list is not silently cut. Finish T-7308 after T-3111 merges, if its page ever stops short of total.
- 2026-11-27T21:31:09Z lane removed: ~/.claude/foreman.lanes/T-7308
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3111 [FEATURE M, blocked, 2 steps] Design works part 3: a gallery on the main site by type, with the user's picks and vetoes as the labels that set the bar (T-3104)
- T-5029 [FEATURE M, active, 1 steps] Board panel Big tasks: the tree drawn from board.bigs on the live Board (slice of T-4328)
- T-6782 [FEATURE M, planned, 8 steps] Batch: The live server serves kit pictures; Projects and Events as kit pictures; The Board mounts kit pictures; All mod…
- decision 2026-11-27: Arm roles shown as Claude alone, Claude in Sampo, local model in Sampo, ceiling, floor
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_board.py, plugin/tests/test_cli.py, plugin/tests/test_concerns.py, plugin/tests/test_design_surfaces.py, plugin/tests/test_design_tokens.py,…
## Preflight
Changed in scope since this was planned (2026-11-27): plugin/tests/test_live_page.py; re-ground the plan against them before editing
