---
id: T-7302
type: FIX
tier: S
status: done
priority: normal
scope: [site/build.py, plugin/tests/test_site_build.py]
depends_on: []
source: discovered
created: 2026-11-27T10:36:21Z
updated: 2026-11-30T19:23:35Z
asked: derived
plan_verify: [python3 -m pytest plugin/tests/test_site_build.py -q]
base: ea8e463860a9185733437ea800097025f355e4b2
base_tree: c3bab3f74f216888c877cba072e125a8d9eb9264
predict_minutes: 10
predict_attempts: 1
plan0_at: 2026-11-27T20:19:22Z
plan0_scope: [site/build.py, plugin/tests/test_site_build.py]
builder_model: haiku
ptier: small
ptier_why: claimed S
verified: strong
builder_returned: 2026-11-30T05:12:15Z
returned_tip: fee9b624bfaf5b43688a77b252e394ccf8b08de4
review_tree: 3c44ad10e7e2
reviewed_tip: fee9b624bfaf5b43688a77b252e394ccf8b08de4
accepted_tip: fee9b624bfaf5b43688a77b252e394ccf8b08de4
accepted_at: 1796015602.3
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-30T05:50:10Z
---
# site/build.py standalone works store default is the state dir; make it explicit
## Raw request
> site/build.py standalone works store default is the state dir; make it explicit
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] standalone build.py reads the project store or fails clearly — verify with `python3 plugin/tests/run.py test_site_build`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] pick the project store default or require SAMPO_WORKS
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_site_build` → exit 0 · Ran 0 tests in 8.2s (0 jobs, 16 at a time; slowest: ; cpu 7.5 s); 39 more green in the cache / OK [ran] [tree 48d794f505e9] [world c30dcdb9a4] (2026-11-30T05:10:56Z)
- `python3 plugin/tests/run.py test_site_build -k without_a_named_store` → ✗ exit 1 · Ran 1 tests in 16.1s (1 jobs, 16 at a time; slowest: CardsExport 9s; cpu 13.7 s) / FAILED (1 classes: test_site_build.CardsExport) (start tree + this task's tests) [ran] [tree 48d794f505e9] [world c30dcdb9a4] (2026-11-30T05:11:19Z)
- `python3 plugin/tests/run.py test_site_build -k without_a_named_store` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: CardsExport 0s; cpu 1.3 s) / OK [ran] [tree 48d794f505e9] [world c30dcdb9a4] (2026-11-30T05:11:19Z)
- (ac 1) `python3 plugin/tests/run.py test_site_build` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T05:10:56Z [ran] [tree 48d794f505e9] [world c30dcdb9a4] (2026-11-30T05:11:37Z)
- (audit self) `self: diff read; standalone --cards now needs SAMPO_CARDS or FOREMAN_CARDS and exits clearly without them; rune.py already passes SAMPO_CARDS so its refresh is unchanged; red→green proven; full test_site_build module green (39)` → no findings [tree 48d794f505e9] (2026-11-30T05:11:37Z)
- (ac 1) `python3 plugin/tests/run.py test_site_build` → exit 0 · Ran 8 tests in 26.4s (8 jobs, 16 at a time; slowest: CardsExport.test_the_cli_exports_the_store_and_refuses_a_store_with_no_cards 9s, GenesisScorecard 1s, TitleCard 1s; cpu 21.9 s; waited 11 s of 26 s wall for a slot (42%), 67 s summed over jobs); 31 more green in the cache / OK [ran] [tree 3c44ad10e7e2b3750c7f4e600b905bf92a01f0d7] [world c30dcdb9a4] (2026-11-30T05:12:44Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 3c44ad10e7e2] (2026-11-30T05:13:19Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 3c44ad10e7e2] (2026-11-30T05:13:19Z)
## Log
- 2026-11-27T10:36:21Z created
- 2026-11-27T12:29:35Z planning pass: scope site/build.py, plugin/tests/test_site_build.py
- 2026-11-27T20:19:19Z lane: ~/.claude/foreman.lanes/T-7302 on foreman/T-7302
- 2026-11-27T20:19:22Z focused
- 2026-11-27T20:19:22Z predicted from its closes: 10 min, 1 attempt(s)
- 2026-11-27T20:20:39Z blocked: The code this targets is not on main: site/build.py has no works store, store_dir or --works export; worksgallery.py exists only on foreman/T-3111 (FEATURE, blocked, unmerged). That branch's build.py already requires FOREMAN_WORKS/SAMPO_WORKS for --works (line ~1089), so the explicit-store fix lands with T-3111; re-scope T-7302 against main after T-3111 merges.
- 2026-11-27T20:22:13Z lane removed: ~/.claude/foreman.lanes/T-7302
- 2026-11-30T04:00:33Z reopened: site/build.py changed since it was blocked
- 2026-11-30T05:09:01Z lane: ~/.claude/foreman.lanes/T-7302 on foreman/T-7302
- 2026-11-30T05:09:02Z focused
- 2026-11-30T05:11:32Z surface waived: the change is the --cards export CLI only (no page output changes); no URL or browser surface to reach
- 2026-11-30T05:11:48Z done
- 2026-11-30T05:11:57Z committed f49f58d748 (3 files)
- 2026-11-30T05:12:15Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T05:50:10Z merged foreman/T-7302 in merge train
- 2026-11-30T19:23:35Z lane removed: ~/.claude/foreman.lanes/T-7302
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3111 [FEATURE M, blocked, 2 steps] Design works part 3: a gallery on the main site by type, with the user's picks and vetoes as the labels that set the bar (T-3104)
- decision 2026-11-27: T-3111: store_dir(p) defaults to the project's grow store (research/genesis/works), env SAMPO_WORKS overrides
- playbook C++ Testing (Agent Skill) (fm playbooks show lang/cpp-testing)
- T-3971 [FEATURE M, active, 3 steps] Uplift stage per Rune generation: local-model bench, frontier gap per generation, tower page Uplift section
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_bench_hooks.py, plugin/tests/test_design_gates.py, plugin/tests/test_design_lint.py, plugin/tests/test_design_sprint.py, plugin/tests/test_d…
## Preflight
Changed in scope since this was planned (2026-11-27): plugin/tests/test_site_build.py, site/build.py; re-ground the plan against them before editing
## Files touched
- plugin/tests/test_site_build.py
- site/build.py
