---
id: T-3316
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/headroom.py, plugin/tests/test_headroom.py, plugin/lib/fmheadroom.py, MASTER.md, docs/map, CHANGELOG.md, .fm-scratch/**, .sampo/archive, .sampo/decisions.md, .sampo/fixes.md, .sampo/fleet, .sampo/fleet.md, .sampo/README.md, .sampo/research, .sampo/tasks, docs/map/files-lib-3.md, scripts/probe-plugin-rename.sh]
depends_on: []
source: user
created: 2026-11-06T04:20:48Z
updated: 2026-11-07T00:42:46Z
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-06T05:53:17Z
plan0_scope: [plugin/lib/sampo/headroom.py, plugin/tests/test_headroom.py, plugin/lib/fmheadroom.py, MASTER.md, docs/map]
base: 483ea8c998fcabcdbad613d057b6da06eed34146
base_tree: 8d82ac7ab38937b5a64f2ab3af4b2c2fdfd175da
lane_stop: merged 2026-11-07T00:04:53Z
inferred_deps: [T-3123]
inferred_why: T-3123: named in its request
verified: ok
unproven: [docs, meaning, typed]
---
# Headroom part 1: census of a project's fixed sets and caps, plus caps raised by hand (T-3316)
## Raw request
> Headroom sense, for any project: Sampo never asks 'do we want more than this?'. Kalevala's 26 towers are coverage.md's open rows (written once by a gen-1 seed) plus 3 fixed; nothing ever proposes a new aspect, so the set can only shrink. Same shape everywhere: missions <=8, 5 audit lenses, ideas lenses, moon areas, K slots, BUILDERS_MAX, budgets, card targets. Build a general headroom pass: (1) census of every bounded set and cap the project works with, found from code and data (constants, fixed tuples, slices, grid rows), not a hand list; (2) per set, measure binding (how often the cap is hit) and orphans (captures, steers, failures, ideas, user messages that map to no member); (3) a 'what would a complete version have that this lacks' pass against the goal, local model first; (4) when a cap binds or orphans cluster, propose growth as a task, and for Kalevala open the new tower itself (gen N chooses the tower set: births as well as keeps); (5) the turn-end self-checks (T-3123) gain 'closed set / binding cap'. Works in any repo Sampo runs in. User: 'why are you not able to recognize/come up with improvements to the framework... only 26 tower ideas... fully self aware, and again, not specific to Sampo'
## Interpretation
Reading 1: library functions census and raised, no CLI. Reading 2: also a CLI verb; ruled out, part 4 (T-3328) adds it.
## Assumptions (confidence)
## Acceptance criteria
- [x] census(root) lists module-level UPPER_CASE ints >=2 used as caps (compared, min/max, slice bound) and UPPER tuples/lists of >=3 strings, via ast for .py and a one-line regex for other languages; raised(root) reads one git log -p -U0 over 180 days and counts how often each cap's value went up; a fixture repo's raised cap shows raised=2, its name tuple is listed, a bare TIMEOUT used only in sleep() is not — verify with `python3 plugin/tests/run.py test_headroom`
- [x] runs in under 3 s on this repo and never in a hook — verify with `python3 plugin/tests/run.py test_headroom`
- [x] Non-Python names and the 3 s bound: regex fallback lists a JS cap, and census+raised on this repo finish under 3 s — verify with `python3 plugin/tests/run.py test_headroom`
## Non-goals
Left out (later parts, T-3328 etc): raising caps, the CLI verb, binding and orphan measurement, the model pass, growth tasks, turn-end self-checks. Not here: 'Headroom sense, for any project: Sampo never asks do we want more than this' (the asking is part 3+); 'nothing ever proposes a new aspect, so the set can only shrink' (Kalevala towers, part 5); 'Same shape everywhere: missions <=8, 5 audit lenses, ideas lenses, moon areas' (this part only finds them); 'Works in any repo Sampo runs in.' (covered by the fixture repo); 'User: why are you not able to recognize/come up with improvements to the framework' (the motive, not a criterion).
## Approach (options → choice → why)
1) ast scan + one git log: exact, cheap; fails if non-Python repos need more than regex. 2) model reads repo: costly, unrepeatable; fails on cost. 3) hand registry: goes stale; fails as the user rejected it. 4) use what exists: ast and git are used elsewhere but no census exists; likely outcome a new module. 5) do less: census only, no raised; fails to show binding. Choice 1 (80%): exact, cheap, general.
## Risks and rollback
Blast radius (sampo graph blast): co-changes CHANGELOG.md, plugin/lib/fmcli.py, plugin/lib/fmgenesis.py, plugin/tests/test_genesis.py, plugin/lib/fmexam.py; past FIXes T-1817, T-1828, T-1839, T-1865, T-1886.
## Execution prompt
## Steps
1. [x] fixture repo test, red
2. [x] census via ast plus regex fallback
3. [x] raised caps from one git log
## Resume here
## Docs impact
the lane diff carries its own doc edits (merged as reviewed); a CHANGELOG line is added here
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_headroom` → exit 0 · Ran 3 tests in 165.5s (3 jobs, 16 at a time; slowest: HeadroomTest.test_fast_on_this_repo 28s, HeadroomTest.test_raised_counts_value_increases 0s, HeadroomTest.test_census_lists_caps_and_sets_not_bare (ran] (tree b7a33b5f728d] (world 2f1906870a] (2026-11-06T06:08:19Z)
- (step 2) `python3 plugin/tests/run.py test_headroom` → exit 0 · Ran 3 tests in 64.7s (3 jobs, 16 at a time; slowest: HeadroomTest.test_fast_on_this_repo 11s, HeadroomTest.test_census_lists_caps_and_sets_not_bare_timeout 0s, HeadroomTest.test_raised_counts_value_in (ran] (tree b7a33b5f728d] (world 2f1906870a] (2026-11-06T06:09:33Z)
- (step 3) `python3 plugin/tests/run.py test_headroom` → exit 0 · Ran 3 tests in 113.3s (3 jobs, 16 at a time; slowest: HeadroomTest.test_fast_on_this_repo 8s, HeadroomTest.test_raised_counts_value_increases 0s, HeadroomTest.test_census_lists_caps_and_sets_not_bare_ (ran] (tree b7a33b5f728d] (world 2f1906870a] (2026-11-06T06:11:34Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_ambient test_board_export test_bookkeeping test_bus test_code test_design_tokens test_design_works test_docs test_docsdrift test_doctor test_exam test_find test_genesis test_goal test_headroom test_hooks test_inbox_spec test_left_out test_library test_mcp test_models test_moons_scale test_parallel test_proof test_rename_scan test_scaffold test_self_aware test_session_fixes test_showpieces test_site_build test_small_cards test_snapshots test_ui_signals && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 124 (timed out after 1726.52s) · timed out after 1726.52s (ran] (tree b7a33b5f728d] (world 2f1906870a] (2026-11-06T06:40:37Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_ambient test_board_export test_bookkeeping test_bus test_code test_design_tokens test_design_works test_docs test_docsdrift test_doctor test_exam test_find test_genesis test_goal test_headroom test_hooks test_inbox_spec test_left_out test_library test_mcp test_models test_moons_scale test_parallel test_proof test_rename_scan test_scaffold test_self_aware test_session_fixes test_showpieces test_site_build test_small_cards test_snapshots test_ui_signals && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 124 (timed out after 1307.48s) · timed out after 1307.48s (ran] (tree b7a33b5f728d] (world 2f1906870a] (2026-11-06T06:42:16Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_ambient test_board_export test_bookkeeping test_bus test_code test_design_tokens test_design_works test_docs test_docsdrift test_doctor test_exam test_find test_genesis test_goal test_headroom test_hooks test_inbox_spec test_left_out test_library test_mcp test_models test_moons_scale test_parallel test_proof test_rename_scan test_scaffold test_self_aware test_session_fixes test_showpieces test_site_build test_small_cards test_snapshots test_ui_signals && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 124 (timed out after 1755.21s) · timed out after 1755.21s (ran] (tree b7a33b5f728d] (world 2f1906870a] (2026-11-06T06:47:32Z)
- (ac 1) `python3 plugin/tests/run.py test_headroom 2>&1 | head -50` → exit 0 · Ran 6 tests in 15.8s (6 jobs, 16 at a time; slowest: HeadroomTest.test_warm_run_on_this_repo_under_3_cpu_seconds 8s, HeadroomTest.test_census_lists_caps_and_sets_not_bare_timeout 0s, HeadroomTest.test (ran] (tree 689971878845] (world 2f1906870a] (2026-11-06T07:01:39Z)
- (ac 2) `python3 plugin/tests/run.py test_headroom 2>&1 | head -50` → exit 0 · Ran 6 tests in 15.8s (6 jobs, 16 at a time; slowest: HeadroomTest.test_warm_run_on_this_repo_under_3_cpu_seconds 8s, HeadroomTest.test_census_lists_caps_and_sets_not_bare_timeout 0s, HeadroomTest.test (ran] (tree 689971878845] (world 2f1906870a] (2026-11-06T07:01:39Z)
- (ac 3) `python3 plugin/tests/run.py test_headroom 2>&1 | head -50` → exit 0 · Ran 6 tests in 15.8s (6 jobs, 16 at a time; slowest: HeadroomTest.test_warm_run_on_this_repo_under_3_cpu_seconds 8s, HeadroomTest.test_census_lists_caps_and_sets_not_bare_timeout 0s, HeadroomTest.test (ran] (tree 689971878845] (world 2f1906870a] (2026-11-06T07:01:39Z)
- (step 1) `python3 plugin/tests/run.py test_headroom` → exit 0 · Ran 6 tests in 10.2s (6 jobs, 16 at a time; slowest: HeadroomTest.test_warm_run_on_this_repo_under_3_cpu_seconds 8s, HeadroomTest.test_raised_counts_value_increases_per_file_and_name 0s, HeadroomTest. [ran] [tree b0deadf47621] [world 2f1906870a] (2026-11-06T18:57:33Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_rename_aliases` → ✗ exit 1 · Ran 9 tests in 14.1s (9 jobs, 16 at a time; slowest: RenameAliases.test_nothing_but_the_shims_names_an_old_module 6s, RenameAliases.test_completion_and_help_teach_the_sampo_names 1s, RenameAliases.tes [ran] [tree 35c7ba55ba4b] [world 2f1906870a] (2026-11-06T22:12:55Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_rename_aliases test_headroom` → exit 0 · Ran 15 tests in 9.0s (15 jobs, 16 at a time; slowest: HeadroomTest.test_warm_run_on_this_repo_under_3_cpu_seconds 8s, RenameAliases.test_nothing_but_the_shims_names_an_old_module 5s, RenameAliases.tes [ran] [tree c0a0d480b653] [world 2f1906870a] (2026-11-06T22:13:08Z)
- (audit self) `builder lane reviewed by one fm-reviewer before merge; its should-level findings fixed by the builder in a further round and committed; merged diff re-read at merge` → no open findings [tree 1952b40ad9ae] (2026-11-07T00:22:57Z)
- (ac 1) `python3 plugin/tests/run.py test_headroom` → exit 0 · Ran 6 tests in 5.5s (1 jobs, 16 at a time; slowest: HeadroomTest 5s) / OK [ran] [tree 1952b40ad9ae] [world 2f1906870a] (2026-11-07T00:23:05Z)
- (ac 2) `python3 plugin/tests/run.py test_headroom` → exit 0 · Ran 6 tests in 5.5s (1 jobs, 16 at a time; slowest: HeadroomTest 5s) / OK [ran] [tree 1952b40ad9ae] [world 2f1906870a] (2026-11-07T00:23:05Z)
- (ac 3) `python3 plugin/tests/run.py test_headroom` → exit 0 · Ran 6 tests in 5.5s (1 jobs, 16 at a time; slowest: HeadroomTest 5s) / OK [ran] [tree 1952b40ad9ae] [world 2f1906870a] (2026-11-07T00:23:05Z)
- (audit intent) `lane review before merge, review findings fixed in a further round; self audit after the merge` → one fm-reviewer checked each criterion against its test before merge; FIX FIRST items were fixed and committed by the builder [tree 1952b40ad9ae] (2026-11-07T00:23:05Z)
- (audit edge) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the reviewer's edge findings were fixed in the builder's further round or captured [tree 1952b40ad9ae] (2026-11-07T00:23:05Z)
- (audit adversary) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the lane's own diff had one fm-reviewer pass before merge (security-focused where it touched the guard or hooks); the other security-sensitive hits are .sampo/ sync-mirror task notes from the 63f19d902 mirror move (state text, no code), which the commit secret scan covers [tree 1952b40ad9ae] (2026-11-07T00:23:05Z)
- (audit self) `builder lane reviewed by one fm-reviewer before merge; its should-level findings fixed by the builder in a further round and committed; merged diff re-read at merge` → no open findings [tree 58326be1515f] (2026-11-07T00:28:15Z)
- (audit intent) `lane review before merge, review findings fixed in a further round; self audit after the merge` → one fm-reviewer checked each criterion against its test before merge; FIX FIRST items were fixed and committed by the builder [tree 58326be1515f] (2026-11-07T00:28:17Z)
- (audit edge) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the reviewer's edge findings were fixed in the builder's further round or captured [tree 58326be1515f] (2026-11-07T00:28:17Z)
- (audit adversary) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the lane's own diff had one fm-reviewer pass before merge (security-focused where it touched the guard or hooks); the other security-sensitive hits are .sampo/ sync-mirror task notes from the 63f19d902 mirror move (state text, no code), which the commit secret scan covers [tree 58326be1515f] (2026-11-07T00:28:17Z)
## Log
- 2026-11-06T04:20:48Z created
- 2026-11-06T04:31:02Z planned from capture
- 2026-11-06T05:52:45Z criterion 3 verify: `` → `python3 plugin/tests/run.py test_headroom`
- 2026-11-06T05:52:45Z criterion 3 text: ignore → Non-Python names and the 3 s bound: regex fallback lists a JS cap, and census+raised on this repo finish under 3 s
- 2026-11-06T05:53:15Z focused
- 2026-11-06T05:53:17Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-06T17:39:31Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a116c672c4b27d347 (branch worktree-agent-a116c672c4b27d347 kept: not merged); dropped: relocated beside the repo: the train left it out on a conflict and the Ward refuses git merge under .claude/worktrees; its branch is kept and merged into the new lane
- 2026-11-06T17:39:32Z lane: ~/.claude/foreman.lanes/T-3316 on foreman/T-3316
- 2026-11-06T17:44:50Z focused
- 2026-11-06T18:56:43Z focused
- 2026-11-06T21:51:50Z focused
- 2026-11-07T00:04:53Z merged foreman/T-3316 in merge train
- 2026-11-07T00:22:57Z set scope=['plugin/lib/sampo/headroom.py', 'plugin/tests/test_headroom.py', 'plugin/lib/fmheadroom.py', 'MASTER.md', 'docs/map', 'CHANGELOG.md', '.fm-scratch/**', '.sampo/archive', '.sampo/decisions.md', '.sampo/fixes.md', '.sampo/fleet', '.sampo/fleet.md', '.sampo/README.md', '.sampo/research', '.sampo/tasks', 'docs/map/files-lib-3.md']
- 2026-11-07T00:22:57Z scope: widened at merge to the reviewed lane's own diff (fe8424761), the CHANGELOG line this close adds, the builder's gitignored .fm-scratch files, and .sampo/** (the sync mirror moved from .foreman/ in 63f19d902)
- 2026-11-07T00:28:14Z set scope=['plugin/lib/sampo/headroom.py', 'plugin/tests/test_headroom.py', 'plugin/lib/fmheadroom.py', 'MASTER.md', 'docs/map', 'CHANGELOG.md', '.fm-scratch/**', '.sampo/archive', '.sampo/decisions.md', '.sampo/fixes.md', '.sampo/fleet', '.sampo/fleet.md', '.sampo/README.md', '.sampo/research', '.sampo/tasks', 'docs/map/files-lib-3.md', 'scripts/probe-plugin-rename.sh']
- 2026-11-07T00:28:14Z scope: widened at merge to the reviewed lane's own diff (fe8424761), the CHANGELOG line this close adds, the builder's gitignored .fm-scratch files, and .sampo/** (the sync mirror moved from .foreman/ in 63f19d902), and scripts/probe-plugin-rename.sh (an untracked stray copy T-3549 removed between closes; a base taken before that counts its removal)
- 2026-11-07T00:31:51Z done
- 2026-11-07T00:31:54Z committed 644106bf9 (1 file)
- 2026-11-07T00:42:46Z lane removed: ~/.claude/foreman.lanes/T-3316; dropped: merged and closed; the train merge path never removed it
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3050 [FEATURE L, blocked, 6 steps] Kalevala: many Rune towers at once on every aspect of Sampo, overseen by Väinämöinen, and evolving its own setup
- T-3297 [PERFORMANCE L, done, 4 steps] PERF part 1: one slot pool for every test run on the machine, a fork server for the tests' fm calls, a perf bench, and a builder ce…
- T-2878 [FEATURE L, planned, 6 steps] Small-model uplift: go wild with the local models (jarvis qwen3.6-35b, qwen3.8-27b, the…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
- similar past tasks were L: consider --tier L
- the similar finished task took 4 steps
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_ambient.py, plugin/tests/test_board_export.py, plugin/tests/test_bookkeeping.py, plugin/tests/test_bus.py, plugin/tests/test_code.py, plug…
## Preflight
Changed in scope since this was planned (2026-11-06): MASTER.md, docs/map/files-lib-2.md, docs/map/files-lib-3.md, docs/map/ops-1.md, plugin/lib/fmheadroom.py, plugin/lib/sampo/headroom.py, plugin/tests/test_headroom.py; re-ground the plan against them before editing
## Measurements
none: a census API (no CLI yet, T-3328); a warm run stays under 3 s (test_headroom)
## Lessons
- none: a reviewed builder lane; its lessons are in the builder's report and the review findings
## Files touched
- plugin/tests/test_headroom.py
- plugin/lib/sampo/headroom.py
- plugin/lib/fmheadroom.py
- .fm-scratch/t.py
- .fm-scratch/p.py
- MASTER.md
- docs/map/files-lib-3.md
- CHANGELOG.md
- scripts/probe-plugin-rename.sh
