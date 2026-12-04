---
id: T-7307
type: FIX
tier: S
status: blocked
priority: normal
scope: [plugin/lib/sampo/works.py, plugin/tests/test_design_works.py]
depends_on: []
source: discovered
created: 2026-11-27T10:47:58Z
updated: 2026-11-28T07:00:41Z
asked: derived
plan_verify: [python3 -m pytest plugin/tests/test_design_works.py -q]
base: 013926def9b42870428d2602fa5e213c5ff3be9b
base_tree: 10a66a5223616fde39c48641ff48cfaebed08b3a
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-11-28T06:58:37Z
plan0_scope: [plugin/lib/sampo/works.py, plugin/tests/test_design_works.py]
builder_model: haiku
paused_tree: 10a66a5223616fde39c48641ff48cfaebed08b3a
---
# Works cache key: add the inode and a content hash so a same-size rewrite in one mtime tick is not served stale
## Raw request
> Works cache key: add the inode and a content hash so a same-size rewrite in one mtime tick is not served stale
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a same-size rewrite of works.jsonl reloads — verify with `python3 plugin/tests/run.py test_works_gallery`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] key the load cache on inode plus a content hash  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-27T10:47:58Z created
- 2026-11-27T12:29:36Z planning pass: scope plugin/lib/sampo/works.py, plugin/tests/test_design_works.py
- 2026-11-28T06:58:33Z lane: ~/.claude/foreman.lanes/T-7307 on foreman/T-7307
- 2026-11-28T06:58:37Z focused
- 2026-11-28T06:58:37Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-11-28T07:00:24Z blocked: The cache it names (plugin/lib/sampo/worksgallery.py _load, key = path, st_mtime_ns, st_size at lines 120-125) exists only on the blocked foreman/T-3111 branch (f66a44741), not on main 013926def or this lane's base; its test test_works_gallery.py is also only there. Probe on a throwaway export of foreman/T-3111: a same-size rewrite with equal mtime still served the old work (bug confirmed). The fix (key on st_ino and a content hash) belongs on T-3111's branch once it resumes, or a re-scope onto main. Nothing was changed or committed on this lane.
- 2026-11-28T07:00:41Z lane removed: ~/.claude/foreman.lanes/T-7307
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6149 [FEATURE M, active, 3 steps] Native output compression: delta reruns, JSON and log shrinkers, fetch saved output by part (Headroom's features remade)
- T-7366 [FIX M, done, 2 steps] Baseline red at 20c331568, misc: local_shadow rollup key case (S/feature vs S/FEATURE) breaks Record and site ProvingData, watchdog Ticks N…
- T-7060 [FEATURE M, blocked, 4 steps] Sentinel: the lead knows of a pipeline breakage within seconds, at no token cost while healthy — lesson: Test fixtures must name the…
- decision 2026-11-07: T-3542: fm ui's cache key leaves out derived state files (risk.json, genesis-step.json) that lanes rewrite several times a second, with a 10 s stale…
- similar past tasks were M: consider --tier M
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_svgcards.py, plugin/tests/test_works_grow.py
## Preflight
Changed in scope since this was planned (2026-11-27): plugin/lib/sampo/works.py, plugin/tests/test_design_works.py; re-ground the plan against them before editing
