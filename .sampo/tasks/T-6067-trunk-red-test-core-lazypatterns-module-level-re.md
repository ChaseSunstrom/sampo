---
id: T-6067
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-23T00:57:16Z
updated: 2026-11-23T01:49:51Z
asked: derived
builder_model: sonnet
base: f3558830f937f4eff39b7291a92469773fe1f021
base_tree: ea413cae415e928588c28bd648ce29eb3385e5aa
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-23T01:05:39Z
plan0_scope: []
pilot_for: 2026-11-23T01:21:40Z
review_tree: 2e9e2b22ab2d
reviewed_tip: b4a0cf9399f89139cd4f469686ce798106b8e345
ptier: risky
ptier_why: sensitive: plugin/tests/test_session_fixes.py
pilot_done_for: 2026-11-23T01:21:40Z
pilot_done_tip: b4a0cf9399f89139cd4f469686ce798106b8e345
pilot_outcome: changes
accepted_tip: b4a0cf9399f89139cd4f469686ce798106b8e345
accepted_at: 1795397022.1
lane_stop: merged 2026-11-23T01:36:47Z
lane_stop_tip: de2fee7d74254508d05588b85bd254bebb84245b
builder_returned: 2026-11-23T01:21:40Z
pilot_tip: b4a0cf9399f89139cd4f469686ce798106b8e345
verified: strong
---
# Trunk red: test_core.LazyPatterns (module-level re.compile in core.py ~4591/4598/7810 and hooks.py) and test_plan_clock Creates/Rounds ('Stub' has no attribute 'watch_steps')
## Raw request
> Trunk red: test_core.LazyPatterns (module-level re.compile in core.py ~4591/4598/7810 and hooks.py) and test_plan_clock Creates/Rounds ('Stub' has no attribute 'watch_steps')
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] test_core LazyPatterns is green on the branch: module-level patterns use c.lazy — verify with `python3 plugin/tests/run.py test_core -k LazyPatterns`
- [x] test_plan_clock is green: its Stub carries what the plan clock now reads, or the code tolerates a stub without it — verify with `python3 plugin/tests/run.py test_plan_clock`
- [x] SuiteHygiene inherited-methods check is green on the branch — verify with `python3 plugin/tests/run.py test_suite_hygiene -k inherited`
- [x] train._lane_own reads git merge-base --is-ancestor by exit code (0 = ancestor), not as a truth value; AncestorExitCodes green — verify with `python3 plugin/tests/run.py test_pm_reopen -k AncestorExitCodes`
- [x] test_relate Review is green (the relate stub child gets its calls and deps) — verify with `python3 plugin/tests/run.py test_relate -k Review`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] find the commits that introduced each red (git log -S), fix the code or the stale test in the minimal way, keep behaviour
## Resume here
## Docs impact
none: no behaviour change
## Verification evidence
- (ac 2) `python3 plugin/tests/run.py test_plan_clock` → exit 0 · Ran 11 tests in 15.6s (2 jobs, 16 at a time; slowest: Creates 0s, Rounds 0s; cpu 8.3 s); 15 more green in the cache / OK [ran] [tree 63d497fb3e1c] [world c30dcdb9a4] (2026-11-23T01:08:40Z)
- (step 1) `python3 plugin/tests/run.py test_plan_clock` → exit 0 · Ran 11 tests in 15.6s (2 jobs, 16 at a time; slowest: Creates 0s, Rounds 0s; cpu 8.3 s); 15 more green in the cache / OK [ran] [tree 63d497fb3e1c] [world c30dcdb9a4] (2026-11-23T01:08:40Z)
- (step 1) `python3 plugin/tests/run.py test_plan_clock` → exit 0 · Ran 0 tests in 3.8s (0 jobs, 16 at a time; slowest: ; cpu 3.2 s); 26 more green in the cache / OK [ran] [tree 63d497fb3e1c] [world c30dcdb9a4] (2026-11-23T01:09:01Z)
- (ac 5) `python3 plugin/tests/run.py test_relate -k Review` → ✗ exit 1 · Ran 9 tests in 6.6s (1 jobs, 16 at a time; slowest: Review 5s; cpu 5.5 s) / FAILED (1 classes: test_relate.Review) [ran] [tree 63d497fb3e1c] [world c30dcdb9a4] (2026-11-23T01:10:43Z)
- (audit self) `fm audit run (claude -p reviewer)` → ok [tree cd62ce02e6a1] (2026-11-23T01:11:39Z)
- (ac 5) `python3 plugin/tests/run.py test_relate -k Review` → exit 0 · Ran 9 tests in 6.7s (1 jobs, 16 at a time; slowest: Review 5s; cpu 5.7 s) / OK [ran] [tree e7a94d462b2f] [world c30dcdb9a4] (2026-11-23T01:12:57Z)
- (audit self) `lead read the 6-file, 22-line diff: 9 module patterns to c.lazy, two Stub attributes, a test helper renamed off test_*, test_relate on safe_config_dir, and _lane_own's 'not rc' rewritten as 'rc == 0' (same behaviour, satisfies the exit-code lint); builder ran all 5 criteria green` → ok: test-only and lazy-pattern changes, no behaviour change [tree e7a94d462b2f] (2026-11-23T01:16:44Z)
- (audit intent) `pilot review; conflict resolved by taking trunk's T-6020 test_relate, diff is only the five T-6067 repairs` → ok [tree 2e9e2b22ab2d] (2026-11-23T01:23:40Z)
- (audit edge) `5 criteria re-run green after merging foreman/build` → ok [tree 2e9e2b22ab2d] (2026-11-23T01:23:40Z)
- (audit maintainer) `lazy patterns, exit-code read, renamed fixture helper` → ok [tree 2e9e2b22ab2d] (2026-11-23T01:23:40Z)
- (audit adversary) `test_session_fixes.py reaches the lane only through the merge of foreman/build (T-6020's hunk, adversary-reviewed at its accept); T-6067's own diff touches no launcher, guard or credential path; the train._lane_own change reads --is-ancestor by exit code, which only narrows what counts as own` → held [tree 2e9e2b22ab2d] (2026-11-23T01:23:40Z)
- (ac 1) `python3 plugin/tests/run.py test_core -k LazyPatterns` → exit 0 · Ran 3 tests in 1.1s (1 jobs, 16 at a time; slowest: LazyPatterns 0s; cpu 0.9 s) / OK [ran] [tree cbcaa1316835] [world c30dcdb9a4] (2026-11-23T01:37:43Z)
- (ac 2) `python3 plugin/tests/run.py test_plan_clock` → exit 0 · Ran 26 tests in 6.4s (4 jobs, 16 at a time; slowest: Creates 0s, PlanningShare 0s, DecidesBudget 0s; cpu 6.1 s) / OK [ran] [tree cbcaa1316835] [world c30dcdb9a4] (2026-11-23T01:37:43Z)
- (ac 3) `python3 plugin/tests/run.py test_suite_hygiene -k inherited` → exit 0 · Ran 1 tests in 9.5s (1 jobs, 16 at a time; slowest: SuiteHygiene 8s; cpu 7.6 s) / OK [ran] [tree cbcaa1316835] [world c30dcdb9a4] (2026-11-23T01:37:43Z)
- (ac 4) `python3 plugin/tests/run.py test_pm_reopen -k AncestorExitCodes` → exit 0 · Ran 1 tests in 12.6s (1 jobs, 16 at a time; slowest: AncestorExitCodes 11s; cpu 8.7 s) / OK [ran] [tree cbcaa1316835] [world c30dcdb9a4] (2026-11-23T01:37:43Z)
- (ac 5) `python3 plugin/tests/run.py test_relate -k Review` → exit 0 · Ran 9 tests in 4.0s (9 jobs, 16 at a time; slowest: Review.test_a_dropped_edge_stays_dropped 1s, Review.test_a_failed_child_leaves_the_day_unclaimed_and_is_logged 1s, Review.test_no_child_and_a_sensitive_project_keep_the_childs_edges 1s; cpu 6.6 s) / OK [ran] [tree cbcaa1316835] [world c30dcdb9a4] (2026-11-23T01:37:43Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b4a0cf939)` → as recorded before the merge, after lane tip b4a0cf939 [tree cbcaa1316835] (2026-11-23T01:37:43Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b4a0cf939)` → as recorded before the merge, after lane tip b4a0cf939 [tree cbcaa1316835] (2026-11-23T01:37:43Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b4a0cf939)` → as recorded before the merge, after lane tip b4a0cf939 [tree cbcaa1316835] (2026-11-23T01:37:43Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b4a0cf939)` → as recorded before the merge, after lane tip b4a0cf939 [tree cbcaa1316835] (2026-11-23T01:37:43Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b4a0cf939)` → as recorded before the merge, after lane tip b4a0cf939 [tree cbcaa1316835] (2026-11-23T01:37:43Z)
## Log
- 2026-11-23T00:57:16Z created
- 2026-11-23T00:57:20Z set priority=urgent
- 2026-11-23T00:57:51Z steer: also red on trunk per T-6020's builder: test_suite_hygiene SuiteHygiene.test_inherited_test_methods_run_only_where_the_docstring_says_reruns (test_which, test_cloned_config, 4 test_ship_waits_for_ship classes); include it
- 2026-11-23T01:05:28Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6067.builder.md
- 2026-11-23T01:05:39Z focused
- 2026-11-23T01:05:39Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-23T01:10:31Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-23T01:11:41Z lane pilot: not queued: T-6067 is not a finished lane waiting on a merge (commits, a clean tree); fm lane list says what it waits on
- 2026-11-23T01:13:05Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-23T01:13:05Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-23T01:20:29Z land: parked: conflicts with foreman/build: plugin/tests/test_relate.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-11-23T01:21:40Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-23T01:36:47Z merged worktree-agent-ab57396bd32ec4e2c in merge train
- 2026-11-23T01:38:05Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T01:38:11Z done
- 2026-11-23T01:38:11Z land: close commit pending
- 2026-11-23T01:49:50Z committed 62cdc0799 (1 file)
- 2026-11-23T01:49:51Z land: close committed
- 2026-11-23T01:49:51Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ab57396bd32ec4e2c
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5888 [FIX S, active, 2 steps] Trunk red: test_core.LazyPatterns (module-level patterns compiled at import in fmguard.py:6678, 6729, 6981 and hooks.py:4494-4499) and te…
- T-5553 [FIX M, active, 4 steps] Trunk red in four more places: test_core.LazyPatterns (hooks.py:7514 _REVIEW_BRIEF compiled at import, from T-5516), test_map_room (MASTE…
- T-5506 [FIX M, done, 3 steps] Trunk is red in five places, which makes every lane's run noisy and starts bisects:… — lesson: A red trunk class that every builder notices…
- decision 2026-11-19: T-5365: a train's confirm after a lane is left out reruns only the red names (and flaky ones) and the other gates whole, no longer every test the le…
## Close fields
CHANGELOG: Trunk's four reds are green again: core and hooks patterns compile lazily, the plan-clock Stub carries watch_steps and args, the ship fixture's helper is no longer named test_*, and train._lane_own reads --is-ancestor by exit code (T-6067).
TITLE: Fix trunk reds: lazy patterns, plan-clock Stub, ship fixture helper, ancestor exit code (T-6067)
LESSON: A stub of a run goes stale each time _drive reads a new attribute; and a new module-level pattern needs c.lazy the day it lands.
NUMBERS: none: a red-to-green repair, no metric
DOCS: none: no behaviour change
LENSES: cost: no new per-call work, patterns compile once on first use, less import time x ~100 agents; error: a bad pattern raises at first use, and test_lazy_every_deferred_pattern_still_compiles checks each one; races: none; test: test_core.LazyPatterns.test_lazy_importing_the_hook_modules_compiles_no_module_level_pattern fails without the change; input: none untrusted, the patterns are constants
## Measurements
none: a red-to-green repair, no metric
## Lessons
- A stub of a run goes stale each time _drive reads a new attribute; and a new module-level pattern needs c.lazy the day it lands.
## Files touched
- plugin/tests/test_ship_waits_for_ship.py
- plugin/tests/test_plan_clock.py
- plugin/lib/sampo/train.py
- .fm-scratch/edits.json
- plugin/lib/sampo/core.py
- plugin/lib/sampo/hooks.py
- plugin/tests/test_relate.py
- CHANGELOG.md
- docs/map/ops-1.md
- plugin/lib/sampo/ambient.py
- plugin/lib/sampo/auditrun.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/lanepilot.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/live.py
- plugin/lib/sampo/pilotsig.py
- plugin/lib/sampo/release.py
- plugin/lib/sampo/selfcheck.py
- plugin/lib/sampo/selfgate.py
- plugin/tests/run.py
- plugin/tests/test_audit_run.py
- plugin/tests/test_bench_family.py
- plugin/tests/test_evolve.py
- plugin/tests/test_hooks.py
- plugin/tests/test_lane_brief.py
- plugin/tests/test_lanepilot.py
- plugin/tests/test_lanepilot_trigger.py
- plugin/tests/test_lanes.py
- plugin/tests/test_live.py
- plugin/tests/test_release.py
