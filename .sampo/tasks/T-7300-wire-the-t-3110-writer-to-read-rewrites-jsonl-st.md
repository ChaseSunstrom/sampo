---
id: T-7300
type: FIX
tier: S
status: blocked
priority: normal
scope: [plugin/lib/sampo/wired.py, plugin/lib/sampo/rune.py, plugin/lib/sampo/works.py]
depends_on: []
source: discovered
created: 2026-11-27T10:36:17Z
updated: 2026-11-30T05:09:46Z
asked: derived
plan_verify: [python -m pytest plugin/tests/test_vetoes.py -q, python -m pytest plugin/tests/test_wired.py -q]
base: 33af694c8309a563bf370099a851daf954382d9b
base_tree: 0608cf726c1f75649a03abbdb37c2d9dd5f16550
predict_minutes: 10
predict_attempts: 1
plan0_at: 2026-11-28T03:25:22Z
plan0_scope: [plugin/lib/sampo/wired.py, plugin/lib/sampo/rune.py, plugin/lib/sampo/works.py]
builder_model: haiku
paused_tree: 0608cf726c1f75649a03abbdb37c2d9dd5f16550
---
# Wire the T-3110 writer to read rewrites.jsonl (style flags after 3 vetoes)
## Raw request
> Wire the T-3110 writer to read rewrites.jsonl (style flags after 3 vetoes)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] the writer applies rewrite flags from rewrites.jsonl — verify with `python3 plugin/tests/run.py test_genesis`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] read rewrites.jsonl in the writer loop and apply its flags  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-27T10:36:17Z created
- 2026-11-27T12:29:27Z planning pass: scope plugin/lib/sampo/wired.py, plugin/lib/sampo/rune.py, plugin/lib/sampo/works.py
- 2026-11-28T03:25:20Z lane: ~/.claude/foreman.lanes/T-7300 on foreman/T-7300
- 2026-11-28T03:25:22Z focused
- 2026-11-28T03:25:22Z predicted from its closes: 10 min, 1 attempt(s)
- 2026-11-28T03:27:01Z blocked: Depends on T-3111 (blocked, not on main): the writer wiring (worksgrow.attempt -> worksgallery.bar reads rewrites.jsonl) exists only on foreman/T-3111, and worksgallery.py is not on main. Re-wiring here would duplicate it. Resume when plugin/lib/sampo/worksgallery.py lands on main, then verify with python3 plugin/tests/run.py test_works_grow test_works_gallery. (revisit exists plugin/lib/sampo/worksgallery.py)
- 2026-11-28T03:27:18Z lane removed: ~/.claude/foreman.lanes/T-7300
- 2026-11-30T04:00:32Z reopened: plugin/tests/run.py changed since it was blocked
- 2026-11-30T05:08:21Z lane: ~/.claude/foreman.lanes/T-7300 on foreman/T-7300
- 2026-11-30T05:08:22Z focused
- 2026-11-30T05:08:37Z focused
- 2026-11-30T05:09:26Z blocked: Still blocked on T-3111: the rewrites.jsonl reader (plugin/lib/sampo/worksgallery.py, load of rewrites.jsonl rows) and the writer hookup exist only on foreman/T-3111, which is itself blocked. The lane base 33af694c8 has no worksgallery.py and no rewrites reader (grep for rewrites in plugin/lib/sampo/works*.py finds none). Re-implementing the reader here would duplicate T-3111 and conflict when it lands. Resume when worksgallery.py lands on the lane base; then verify with python3 plugin/tests/run.py test_genesis plus test_works_grow.
- 2026-11-30T05:09:46Z lane removed: ~/.claude/foreman.lanes/T-7300
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3111 [FEATURE M, blocked, 2 steps] Design works part 3: a gallery on the main site by type, with the user's picks and vetoes as the labels that set the bar (T-3104)
- T-3971 [FEATURE M, active, 3 steps] Uplift stage per Rune generation: local-model bench, frontier gap per generation, tower page Uplift section
- T-6855 [FEATURE M, done, 2 steps] Batch: Custom art engine for cards: procedural…; SVG panel variety: every panel kind get… — lesson: A flag that a sibling mode silently…
- decision 2026-11-27: T-3111: rewrites.jsonl is documented, not wired into the T-3110 writer yet (follow-up T-7300)
- similar past tasks were M: consider --tier M
- the similar finished task took 2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_moons_scale.py, plugin/tests/test_rename_scan.py, plugin/tests/test_svgcards.py, plugin/tests/test_wired.py, plugin/tests/test_works_grow.py
## Preflight
Changed in scope since this was planned (2026-11-27): plugin/lib/sampo/wired.py, plugin/lib/sampo/works.py; re-ground the plan against them before editing
