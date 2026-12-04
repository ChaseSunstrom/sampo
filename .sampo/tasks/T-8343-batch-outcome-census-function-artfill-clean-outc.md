---
id: T-8343
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/artfill.py, plugin/lib/sampo/armpick.py, plugin/lib/sampo/budget.py, plugin/lib/sampo/bus.py, plugin/lib/sampo/callcards.py, plugin/lib/fmartfill.py, plugin/lib/fmarmpick.py, plugin/tests/test_art_fill.py, plugin/tests/test_armpick.py, plugin/tests/test_callcards.py, plugin/tests/test_census_t8343.py, MASTER.md, docs/map/files-lib-4.md, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-11-29T23:26:21Z
updated: 2026-12-03T17:12:54Z
asked: derived
batch: [T-6903, T-6909, T-7247, T-7249, T-7626, T-7630, T-7947, T-7951]
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_lanes -k BuilderChecklist, python3 -m unittest plugin.tests.test_lanepilot_trigger, sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*']
base: 809a96a9dc3f39cc9899b3e64b434d61cd2fb70e
base_tree: 77f50aeb846e8c0acfb844e829fd1ae5df404903
predict_minutes: 23
predict_attempts: 1
plan0_at: 2026-11-30T08:38:54Z
plan0_scope: [plugin/lib/sampo/artfill.py, plugin/tests/test_art_fill.py]
builder_model: haiku
paused_tree: 77f50aeb846e8c0acfb844e829fd1ae5df404903
run_kept: ~/.claude/foreman.lanes/T-8343
parked_tip: 809a96a9dc3f39cc9899b3e64b434d61cd2fb70e
base_note: Calibration: this plan states Choice 70% where FEATURE M closes (968) held on the first finish 96% of the time: 26 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
---
# Batch: Outcome census: function artfill.clean_…; Outcome census: function artfill.fill_s…; Outcome census: function arm…
## Raw request
> T-6903: Outcome census: function artfill.clean_brief is no caller on the default path: wire it in (who should reach it, when) or retire it
> T-6909: Outcome census: function artfill.fill_slots is no caller on the default path: wire it in (who should reach it, when) or retire it
> T-7247: Outcome census: function armpick.pick_arm is no caller on the default path: wire it in (who should reach it, when) or retire it
> T-7249: Outcome census: function armpick.split_model is no caller on the default path: wire it in (who should reach it, when) or retire it
> T-7626: Outcome census: function artfill.load_briefs is no caller on the default path: wire it in (who should reach it, when) or retire it
> T-7630: Outcome census: function budget.check_subagent is no caller on the default path: wire it in (who should reach it, when) or retire it
> T-7947: Outcome census: function bus.own_session is no caller on the default path: wire it in (who should reach it, when) or retire it
> T-7951: Outcome census: function callcards.remeasure is no caller on the default path: wire it in (who should reach it, when) or retire it
## Interpretation
The outcome census (sampo wired) still lists eight library functions with no caller on the default path: artfill.clean_brief, artfill.fill_slots, artfill.load_briefs, armpick.pick_arm, armpick.split_model, budget.check_subagent, bus.own_session and callcards.remeasure. Re-checked on trunk 2026-12-03: all eight are still unwired and nothing outside the tests calls them (artfill.load_briefs is only the name that other modules reach on a different symbol, c.load_briefs of the brief store). The original criteria ran -k T69xx filters on test_lanepilot_trigger, which match no test (exit 5), and the lease covered only artfill. Re-planned as one retire batch over the owning modules: each dead function is deleted with its own tests, the two modules left empty (armpick, artfill) go with their old-path shims, and the system map and changelog lines are kept truthful. A new test class pins the census result so a later change cannot re-add an unwired function silently.
## Assumptions (confidence)
## Acceptance criteria
- [ ] The eight functions are gone from the census: no row of sampo wired scan names artfill.clean_brief, fill_slots, load_briefs, armpick.pick_arm, split_model, budget.check_subagent, bus.own_session or callcards.remeasure — verify with `python3 plugin/tests/run.py test_census_t8343`
- [ ] The owning modules' remaining tests stay green after the removals (callcards, budget, bus) — verify with `python3 plugin/tests/run.py test_callcards test_budget test_bus`
- [ ] The wired scan's own tests stay green and no module is skipped as unreadable — verify with `python3 plugin/tests/run.py test_wired test_census_t8343`
- [ ] The docs checks stay green after the map and changelog edits (map line lengths, links, changelog claims) — verify with `python3 plugin/tests/run.py test_docs`
## Non-goals
## Approach (options → choice → why)
Option 1 wire each function into an existing default-path caller: fails because armpick, artfill and callcards.remeasure serve local-model experiments the default path never runs, so each wire-in would be an artificial caller that only silences the census. Option 2 add one new verb that reaches all eight: a new public surface and docs for code nobody asked to run. Option 3 retire the eight with their tests, delete the modules they leave empty and their shims, update the map and changelog lines, and add a census test (wired.scan finds none of the eight): smallest surface, and the test passes for a later wire-in too. Choice 3 (70%).
## Risks and rollback
Blast radius (sampo graph blast): unknown, no co-change history for plugin/lib/sampo/artfill.py, plugin/tests/test_art_fill.py.
## Execution prompt
## Steps
1. [ ] Test-first: create plugin/tests/test_census_t8343.py with class CensusRetired: import sampo.wired and sampo.common as c; rows = wired.scan(c.PLUGIN_ROOT); assert that no row has (module, name) in {(artfill, clean_brief), (artfill, fill_slots), (artfill, load_briefs), (armpick, pick_arm), (armpick, split_model), (budget, check_subagent), (bus, own_session), (callcards, remeasure)}; one test method per member named test_T6903 .. test_T7951 so a failure names the member. Run python3 plugin/tests/run.py test_census_t8343 and see it red.
2. [ ] T-7630 and T-7947: delete budget.check_subagent (plugin/lib/sampo/budget.py, keep subagent_pause and the HELD_ constants that other code reads) and bus.own_session (plugin/lib/sampo/bus.py, keep _sid and _by_pid); grep first that no hook, script or test calls them (checked 2026-12-03: none). Run python3 plugin/tests/run.py test_budget test_bus.
3. [ ] T-7951: delete callcards.remeasure (plugin/lib/sampo/callcards.py near line 2122) and its tests in plugin/tests/test_callcards.py (the block near lines 770-850, class around the remeasure calls); keep sign_test and anything else it used if another function still calls it, else leave it. Run python3 plugin/tests/run.py test_callcards.
4. [ ] T-7247 and T-7249: delete plugin/lib/sampo/armpick.py, its shim plugin/lib/fmarmpick.py and plugin/tests/test_armpick.py (the module holds only these two functions). Remove the fmarmpick line from MASTER.md and its entry in docs/map/files-lib-4.md (grep -n armpick for every mention, outside CHANGELOG history and state/).
5. [ ] T-6903, T-6909 and T-7626: delete plugin/lib/sampo/artfill.py, its shim plugin/lib/fmartfill.py and plugin/tests/test_art_fill.py after checking that nothing else imports sampo.artfill (checked 2026-12-03: only the shim and the test). Remove the fmartfill line from MASTER.md and its docs/map/files-lib-4.md entry. Leave the CHANGELOG history lines for T-4994 and T-5069 as written and add one line under the newest heading saying the eight uncalled functions were retired (T-8343).
6. [ ] Run python3 plugin/tests/run.py test_census_t8343 test_wired test_callcards test_budget test_bus test_docs and read every line; run sampo check --affected, then close each member through T-8343 with the evidence from these runs.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:26:21Z created
- 2026-11-30T08:36:29Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T08:37:10Z planning pass: scope plugin/lib/sampo/artfill.py, plugin/tests/test_art_fill.py
- 2026-11-30T08:38:52Z lane: ~/.claude/foreman.lanes/T-8343 on foreman/T-8343
- 2026-11-30T08:38:54Z focused
- 2026-11-30T08:38:54Z predicted from its closes: 23 min, 1 attempt(s)
- 2026-11-30T08:39:07Z focused
- 2026-11-30T08:40:38Z blocked: Census verify cannot pass as written: each criterion runs python3 -m unittest plugin.tests.test_lanepilot_trigger -k T69xx/T79xx, which matches 0 tests and exits 5 (NO TESTS RAN); the lease is plugin/lib/sampo/artfill.py and plugin/tests/test_art_fill.py, but 5 of the 8 functions live in armpick, budget, bus and callcards (budget.check_subagent also has a parity entry in plugin/native/crates/sampo-fast/src/main.rs). Fix: fix the verify commands and widen scope, then re-run this task; the wire-or-retire call per function is recorded as a costly decision
- 2026-12-03T17:12:00Z unblocked
- 2026-12-03T17:12:37Z set scope=['plugin/lib/sampo/artfill.py', 'plugin/lib/sampo/armpick.py', 'plugin/lib/sampo/budget.py', 'plugin/lib/sampo/bus.py', 'plugin/lib/sampo/callcards.py', 'plugin/lib/fmartfill.py', 'plugin/lib/fmarmpick.py', 'plugin/tests/test_art_fill.py', 'plugin/tests/test_armpick.py', 'plugin/tests/test_callcards.py', 'plugin/tests/test_census_t8343.py', 'MASTER.md', 'docs/map/files-lib-4.md', 'CHANGELOG.md']
- 2026-12-03T17:12:54Z lane removed: ~/.claude/foreman.lanes/T-8343
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8341 [FEATURE M, planned, 8 steps] Batch: Outcome census: verb conductor is never…; Outcome census: verb misses is used, ne…; Outcome census: night census…
- T-6741 [CLEAN M, done, 2 steps] Batch: CLEAN: big.py (T-4221) keeps its own is…; CLEAN: one reader for a big task's chil… — lesson: every reader of a parent's children m…
- T-8342 [FEATURE M, active, 8 steps] Batch: Outcome census: verb outcomes is used, …; Outcome census: verb adopt is never use…; Outcome census: verb agents …
- decision 2026-11-27: [costly] Parked T-6598 at a one-way, ambiguous step: T-3708: Never disable a useful capability outright (`rm`, `mv`, `git clean`, `truncate`, `dd`,…
- the similar finished task took 2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
