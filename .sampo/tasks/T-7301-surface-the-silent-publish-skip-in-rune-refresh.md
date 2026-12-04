---
id: T-7301
type: FIX
tier: S
status: blocked
priority: normal
scope: [plugin/lib/sampo/rune.py, plugin/lib/sampo/works.py]
depends_on: []
source: discovered
created: 2026-11-27T10:36:19Z
updated: 2026-11-28T03:29:22Z
asked: derived
plan_verify: [python -m pytest plugin/tests/test_works_grow.py -q, python -m pytest plugin/tests/test_design_works.py -q]
base: d4651f3d648add36c98c9954f6470ff03a6e0ab5
base_tree: 8e506d2560c870ba157f6f022654cba668822c35
predict_minutes: 10
predict_attempts: 1
plan0_at: 2026-11-28T03:27:27Z
plan0_scope: [plugin/lib/sampo/rune.py, plugin/lib/sampo/works.py]
builder_model: haiku
paused_tree: 8e506d2560c870ba157f6f022654cba668822c35
---
# Surface the silent publish skip in rune._refresh_works when the works store is absent
## Raw request
> Surface the silent publish skip in rune._refresh_works when the works store is absent
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] an absent store with works in the export is reported, not skipped silently — verify with `python3 plugin/tests/run.py test_genesis -k test_refresh_works`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] report the skip reason in the refresh result  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-27T10:36:19Z created
- 2026-11-27T12:29:27Z planning pass: scope plugin/lib/sampo/rune.py, plugin/lib/sampo/works.py
- 2026-11-28T03:27:21Z lane: ~/.claude/foreman.lanes/T-7301 on foreman/T-7301
- 2026-11-28T03:27:27Z focused
- 2026-11-28T03:27:27Z predicted from its closes: 10 min, 1 attempt(s)
- 2026-11-28T03:29:12Z blocked: Premise false on base d4651f3d6: rune._refresh_works and its works store (site/works, worksgallery) exist only on the unlanded foreman/T-3111 branch (f66a44741), where the absent-store early return is the silent skip. The verify test test_refresh_works does not exist on base. Re-scope once T-3111 lands, or re-target the fix onto foreman/T-3111.
- 2026-11-28T03:29:22Z lane removed: ~/.claude/foreman.lanes/T-7301; ended 2 leftover processes: python3
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3971 [FEATURE M, active, 3 steps] Uplift stage per Rune generation: local-model bench, frontier gap per generation, tower page Uplift section
- T-3111 [FEATURE M, blocked, 2 steps] Design works part 3: a gallery on the main site by type, with the user's picks and vetoes as the labels that set the bar (T-3104)
- T-4868 [FIX M, done, 5 steps] The website's daily stats and genesis refresh (rune live) has not run since 2026-11-02,… — lesson: A gate placed before a daily job can ski…
- decision 2026-11-27: T-3111: _refresh_works refuses to overwrite the export when the store is empty but the export had works (rewrite-guard change)
- similar past tasks were M: consider --tier M
- the similar finished task took 5 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_moons_scale.py, plugin/tests/test_rename_scan.py, plugin/tests/test_svgcards.py, plugin/tests/test_works_grow.py
