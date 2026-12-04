---
id: T-7358
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py]
depends_on: []
source: discovered
created: 2026-11-27T13:29:16Z
updated: 2026-11-27T13:39:42Z
asked: derived
base: 914804b6d75e085ff6a660b595c1b61c444d262d
base_tree: 81a5d46545e65322d797940af6d6c1974fde85fb
predict_minutes: 8
predict_attempts: 1
plan0_at: 2026-11-27T13:29:19Z
plan0_scope: [plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py]
ptier: small
ptier_why: claimed S
verified: strong
---
# Trunk red: test_core.LazyPatterns, module-level re.compile in core.py TURN_WASTE_VERB/WHAT and hooks.py _OUT_SKILLS/_OUT_CMD stops every land
## Raw request
> Trunk red: test_core.LazyPatterns, module-level re.compile in core.py TURN_WASTE_VERB/WHAT and hooks.py _OUT_SKILLS/_OUT_CMD stops every land
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] LazyPatterns and the three conflicted classes green on trunk — verify with `python3 plugin/tests/run.py test_core.LazyPatterns test_guard.KnownVars test_lane_train.PrivateTerm test_hooks`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Defer the four patterns with lazy(), run the classes
## Resume here
<!-- auto -->
- 2026-11-27T13:37:03Z steps 1/1 done
- git: foreman/build; 3 uncommitted: plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py
- touched since last checkpoint: plugin/lib/sampo/core.py, plugin/tests/test_hooks.py, plugin/lib/sampo/hooks.py
## Docs impact
## Verification evidence
- `python3 plugin/tests/run.py test_core.LazyPatterns test_hooks.SessionStart` → ✗ exit 1 · Ran 35 tests in 25.3s (33 jobs, 16 at a time; slowest: SessionStart.test_budget_holds_with_large_queue 4s, SessionStart.test_the_whole_note_fits_one_budget_with_a_long_mandate 2s, SessionStart.test_the_project_map_comes_with_the_session 1s; cpu 40.2 s) / FAILED (1 classes: test_core.LazyPatterns) (start tree + this task's tests) [ran] [tree 7584429eb023] [world c30dcdb9a4] (2026-11-27T13:35:47Z)
- `python3 plugin/tests/run.py test_core.LazyPatterns test_hooks.SessionStart` → exit 0 · Ran 0 tests in 14.2s (0 jobs, 16 at a time; slowest: ; cpu 13.8 s); 35 more green in the cache / OK [ran] [tree 7584429eb023] [world c30dcdb9a4] (2026-11-27T13:35:47Z)
- (step 1) `python3 plugin/tests/run.py test_core test_hooks test_guard.KnownVars test_lane_train.PrivateTerm` → exit 0 · Ran 154 tests in 29.0s (103 jobs, 16 at a time; slowest: SessionStart.test_budget_holds_with_large_queue 4s, Migrate 3s, Reload 3s; cpu 90.9 s; waited 9 s of 29 s wall for a slot (32%), 64 s summed over jobs); 786 more green in the cache / OK [ran] [tree 7584429eb023] [world c30dcdb9a4] (2026-11-27T13:36:18Z)
- (ac 1) `python3 plugin/tests/run.py test_core.LazyPatterns test_guard.KnownVars test_lane_train.PrivateTerm test_hooks` → exit 0 · Ran 107 tests in 42.0s (104 jobs, 16 at a time; slowest: Stop.test_a_busy_project_lock_never_repeats_a_said_once_push 15s, Stop.test_a_busy_project_lock_still_holds_a_claim_without_evidence 8s, Stop.test_a_tests_pass_claim_needs_a_passing_run_after_the_last_edit 2s; cpu 81.7 s; waited 11 s of 42 s wall for a slot (27%), 70 s summed over jobs); 625 more green in the cache / OK [ran] [tree 7584429eb023] [world c30dcdb9a4] (2026-11-27T13:37:01Z)
- (ac 1) `python3 plugin/tests/run.py test_core.LazyPatterns test_guard.KnownVars test_lane_train.PrivateTerm test_hooks` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T13:37:01Z [ran] [tree 7584429eb023] [world c30dcdb9a4] (2026-11-27T13:39:03Z)
- (audit edge) `self: four hook-path patterns now lazy (LazyPatterns green); leads-room test sized to one byte under the full note; 743 tests over test_core, test_hooks, KnownVars, PrivateTerm green` → a room one byte short of the full note still shows the short rules and rows; the note fits the room [tree 7584429eb023] (2026-11-27T13:39:03Z)
- (audit intent) `self: four hook-path patterns now lazy (LazyPatterns green); leads-room test sized to one byte under the full note; 743 tests over test_core, test_hooks, KnownVars, PrivateTerm green` → no behaviour change, the patterns compile on first use; only the land-blocking reds [tree 7584429eb023] (2026-11-27T13:39:03Z)
- (audit self) `self: four hook-path patterns now lazy (LazyPatterns green); leads-room test sized to one byte under the full note; 743 tests over test_core, test_hooks, KnownVars, PrivateTerm green` → no findings [tree 7584429eb023] (2026-11-27T13:39:03Z)
- (audit edge) `self: four hook-path patterns now lazy (LazyPatterns green); leads-room test sized to one byte under the full note; 743 tests over test_core, test_hooks, KnownVars, PrivateTerm green` → a room one byte short of the full note still shows the short rules and rows; the note fits the room [tree 7584429eb023] (2026-11-27T13:39:26Z)
- (audit intent) `self: four hook-path patterns now lazy (LazyPatterns green); leads-room test sized to one byte under the full note; 743 tests over test_core, test_hooks, KnownVars, PrivateTerm green` → no behaviour change, the patterns compile on first use; only the land-blocking reds [tree 7584429eb023] (2026-11-27T13:39:26Z)
- (audit self) `self: four hook-path patterns now lazy (LazyPatterns green); leads-room test sized to one byte under the full note; 743 tests over test_core, test_hooks, KnownVars, PrivateTerm green` → no findings [tree 7584429eb023] (2026-11-27T13:39:26Z)
## Log
- 2026-11-27T13:29:16Z created
- 2026-11-27T13:29:19Z focused
- 2026-11-27T13:29:19Z predicted from its closes: 8 min, 1 attempt(s)
- 2026-11-27T13:38:53Z set scope=['plugin/lib/sampo/core.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_hooks.py']
- 2026-11-27T13:38:54Z scope widened: test_hooks.SessionStart leads-room test was red on HEAD too (T-7279 longer short rules), same land blocker
- 2026-11-27T13:39:34Z affected tests waived: trunk red fix blocking every land: the four failing classes and all of test_core+test_hooks (743 tests) were run green; the next land's full gate covers the rest
- 2026-11-27T13:39:37Z done
- 2026-11-27T13:39:42Z committed 20c331568 (3 files)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6067 [FIX S, done, 1 steps] Trunk red: test_core.LazyPatterns (module-level re.compile in core.py ~4591/4598/7810 and hooks.py) and test_plan_clock Creates/Rounds ('St…
- T-5444 [FIX M, active, 2 steps] NOW: FIX!: land 100+ finished lanes in under 30 minutes, not days (the user, 2026-11-21:… — lesson: When a later safety net (the behind s…
- T-7045 [FEATURE M, done, 4 steps] Pipeline verbs run from a promoted last-known-good build, not the live checkout — lesson: A re-exec gate keyed on an env var breaks on …
- decision 2026-11-27: Add plugin/lib/fmcpubudget.py as the fm shim for sampo.cpubudget
- similar finished tasks took 1–4 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_breaker.py, plugin/tests/test_builder_wide_check.py, plugin/tests/test_close_one_view.py, plugin/tests/test_close_own_change.py, plugin/test…
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Files touched
- plugin/lib/sampo/core.py
- plugin/lib/sampo/hooks.py
- plugin/tests/test_hooks.py
