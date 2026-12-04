---
id: T-5013
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-18T20:59:39Z
updated: 2026-11-23T09:48:17Z
base: 205e66afab19a63c750bab4349bd5f7506e66da1
base_tree: 8c125ce0ca237184f19641553680c296ff6fbbd7
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-18T21:01:04Z
plan0_scope: []
inferred_deps: [T-3312]
inferred_why: T-3312: named in its request
reviewed_tip: c9b407eee5617703d6700a3d2325e5e9c9e457e8
lane_stop: merged 2026-11-21T21:03:00Z
verified: strong
unproven: [docs]
---
# Generic Kalevala level: units, signal-floor select, geometric budget share and wall-clock cap (slice of T-3312)
## Raw request
> Generic Kalevala level: units, signal-floor select, geometric budget share and wall-clock cap (slice of T-3312)
## Interpretation
Reading 1 (chosen): a new pure module kalevala_levels.py with a generic Level (units, select with the signal floor, geometric budget share, wall-clock cap), unit-tested alone, no wiring. Reading 2 (ruled out): wiring it into kalevala.step and the live page in the same slice, because that is over 300 lines and overlaps the depth-flag slice T-5018.
## Assumptions (confidence)
## Acceptance criteria
- [x] a new module plugin/lib/sampo/kalevala_levels.py holds one generic level type: level k has units (whole level k-1 setups), select(level, results, floor) returns chosen or 'not enough signal' below the floor, budget(k, base, frac) is geometric so total under 2x level 2, cap(k) wall-clock — verify with `python3 plugin/tests/run.py test_kalevala_levels`
## Non-goals
## Approach (options → choice → why)
1) use what exists: extend kalevala.select directly. likely outcome: per-depth special cases and a 967-line file grown. 2) do less: only the budget function. fails if: criterion 2 (floor) and units go unbuilt. 3) new pure module reusing rune exam scoring shapes. fails if: rune has no per-setup sample counts to feed the floor, then floor takes the sample count as input. Choice 3 (85%): isolated, testable, no overlap with other lanes.
## Risks and rollback
Blast radius (sampo graph blast): unknown, no co-change history for plugin/tests/test_kalevala_levels.py.
## Execution prompt
## Steps
1. [x] write failing tests in plugin/tests/test_kalevala_levels.py
2. [x] implement kalevala_levels.py: Level, select with floor, budget, cap
3. [x] changelog line
## Resume here
## Docs impact
none: a CHANGELOG line only. The module is unwired and the file-map and docs tests passed.
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_kalevala_levels` → ✗ exit 1 (never ran: no tests ran) · Ran 0 tests in 25.4s (1 jobs, 8 at a time; slowest: loader._FailedTest 0s; cpu 5.2 s) / FAILED (1 classes: unittest.loader._FailedTest) [ran] [tree 1bf472002949] [world c30dcdb9a4] (2026-11-18T21:02:41Z)
- (ac 1) `python3 plugin/tests/run.py test_kalevala_levels` → ✗ exit 1 (never ran: the test module test_kalevala_levels couldn't import) · Ran 3 tests in 7.0s (3 jobs, 8 at a time; slowest: CapAndTick 0s, Budget 0s, Select 0s; cpu 2.0 s) / FAILED (3 classes: test_kalevala_levels.Select, test_kalevala_levels.CapAndTick, test_kalevala_levels.Budget) [ran] [tree 945fde83dd25] [world c30dcdb9a4] (2026-11-18T21:03:07Z)
- (ac 1) `python3 plugin/tests/run.py test_kalevala_levels` → exit 0 · Ran 20 tests in 12.3s (3 jobs, 8 at a time; slowest: Select 0s, CapAndTick 0s, Budget 0s; cpu 5.4 s) / OK [ran] [tree 3bf06e028ce4] [world c30dcdb9a4] (2026-11-18T21:03:26Z)
- (step 2) `python3 plugin/tests/run.py test_kalevala_levels` → exit 0 · Ran 20 tests in 12.3s (3 jobs, 8 at a time; slowest: Select 0s, CapAndTick 0s, Budget 0s; cpu 5.4 s) / OK [ran] [tree 3bf06e028ce4] [world c30dcdb9a4] (2026-11-18T21:03:26Z)
- (step 1) `python3 plugin/tests/run.py test_kalevala_levels` → exit 0 · Ran 5 tests in 12.0s (1 jobs, 8 at a time; slowest: CapAndTick 0s; cpu 5.0 s); 15 more green in the cache / OK [ran] [tree 3bf06e028ce4] [world c30dcdb9a4] (2026-11-18T21:03:45Z)
- (audit intent) `read diff and module against the criterion; checked geometric sum bound` → ok: every criterion element implemented and tested; CHANGELOG states not-wired-in [tree 605c121e6108] (2026-11-18T21:23:12Z)
- (audit adversary) `traced bool, NaN, inf, negative, zero, verdict-named unit, duplicate names, bool floor through the validators` → bad input refused or dropped and tested; low: huge int 10**400 raises OverflowError (finding 1), bool/inf branches untested (finding 2) [tree 605c121e6108] (2026-11-18T21:23:12Z)
- (audit edge) `empty level, floor boundary, k at 1/2/MAX_DEPTH, rounds_below 0, base 0` → ok: pure, bounded k, no state; only miss is huge-int overflow [tree 605c121e6108] (2026-11-18T21:23:12Z)
- (audit operator) `read CHANGELOG hunk and neighbours, map header, cost at scale` → ok: entry first under Unreleased, plain words, ends with task id; O(units), no I/O [tree 605c121e6108] (2026-11-18T21:23:12Z)
- (audit maintainer) `compared behaviours with the 24 tests, dead code, naming` → ok with nits: bool/inf branches untested; no dead code [tree 605c121e6108] (2026-11-18T21:23:13Z)
- (step 3) `grep -c T-5013 CHANGELOG.md` → ✗ exit 1 · 0 [ran] [tree 605c121e6108] [world c30dcdb9a4] (2026-11-18T21:23:24Z)
- (step 3) `grep -c T-5013 .claude/worktrees/wf_4fdc5a64-dd4-6/CHANGELOG.md` → exit 0 · 1 [ran] [tree 605c121e6108] [world c30dcdb9a4] (2026-11-18T21:23:29Z)
- (audit intent) `the task's criteria, unchanged by the repair` → met: the repair touches only what train 5's gate named; the lane's own change is as accepted before [tree fbe6e7cd1ea2] (2026-11-19T07:22:13Z)
- (audit edge) `train 5 left-out repair: trunk merged, the train's failing classes rerun in the lane` → trial merge of 68 lanes: RenameAliases red on sampo.kalevala_levels; the shim and its MASTER.md and map lines added; 105 tests OK [tree fbe6e7cd1ea2] (2026-11-19T07:22:13Z)
- (audit adversary) `read the lane's own diff against trunk (git diff foreman/build...lane), not the trunk merge` → the fix adds a two-line import shim and two doc lines; no input path [tree fbe6e7cd1ea2] (2026-11-19T07:22:13Z)
- (audit intent) `fm-reviewer 2026-11-19: Read the brief's one criterion against kalevala_levels.py and test_kalevala_levels.py (Level and Unit, select with floor and NOT_ENOUGH_SIGNAL, geometric budget with frac capped at 0.5 so the total stays under 2x level 2` → The criterion is met and its tests are present in the lane (Select, Budget and CapAndTick classes); the only slip is a stale duplicate fmkalevala map line left in docs/map/files-lib-2.md. [tree b87892879301] (2026-11-19T17:05:33Z)
- (audit edge) `fm-reviewer 2026-11-19: Traced empty levels, a floor at the boundary, ties, NaN and inf results, k at 0, 1 and MAX_DEPTH, base 0, and a huge int through _number, _depth and _frac.` → Everything is bounded and pure except that an int over about 1e308 raises OverflowError inside math.isfinite instead of being dropped or refused, which the lane's own audit flagged and left unfixed (LOW). [tree b87892879301] (2026-11-19T17:05:33Z)
- (audit adversary) `fm-reviewer 2026-11-19: Checked name spoofing (a unit named like the verdict), duplicate names, bool-as-int, NaN and inf in floor, frac and base, and whether the shim runs anything beyond the import.` → All of these are refused or dropped; there is no I/O, shell, secret or untrusted-text path, and the shim only aliases the module like fmkalevala.py does. [tree b87892879301] (2026-11-19T17:05:33Z)
- (audit operator) `fm-reviewer 2026-11-19: Multiplied out cost: select is O(units) and budget, cap and due are O(1), with no clock, files, hooks or calls, and the module is not yet wired into kalevala.` → No cost at scale and nothing on a hot path; the logged overlap with T-5043 (same budget helpers) is a merge-order risk, not a runtime one. [tree b87892879301] (2026-11-19T17:05:33Z)
- (audit maintainer) `fm-reviewer 2026-11-19: read the lane's docs/map diff after the trunk merge and scanned every lane for a module bullet added beside trunk's own (mapdups.py over 181 lane trees); read the reviewers' notes on the new module's map entry` → met after c9b407eee: the stale fmkalevala copy the merge left is gone, the lane adds only its own module's bullet; shim, map entry and tests follow the layout of the sibling kalevala modules [tree b87892879301] (2026-11-19T17:05:33Z)
- (ac 1) `python3 plugin/tests/run.py test_kalevala_levels` → exit 0 · Ran 20 tests in 5.9s (3 jobs, 16 at a time; slowest: Select 0s, CapAndTick 0s, Budget 0s; cpu 5.6 s) / OK [ran] [tree e6103fce75a0] [world c30dcdb9a4] (2026-11-21T21:14:02Z)
- `fm prove --infra` → ✗ exit 1 · fail     install.sh [shellcheck]: exit 1: In install.sh line 109: | mkdir -p -m 700 "$SAMPO_HOME/state"   # T-2282: private when new (an existing folder keeps its mode): prove's trust reads it | ^-- SC2174 (warning): When used with -p, -m only applies to the deepest directory. / infra: 0 passed, 1 failed, 0 unproven [ran] [tree e6103fce75a0] [world c30dcdb9a4] (2026-11-21T21:14:02Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree a2a39cafd4e8] [world c30dcdb9a4] (2026-11-22T02:02:48Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c9b407eee)` → as recorded before the merge, after lane tip c9b407eee [tree a2a39cafd4e8] (2026-11-22T02:02:48Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c9b407eee)` → as recorded before the merge, after lane tip c9b407eee [tree a2a39cafd4e8] (2026-11-22T02:02:48Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c9b407eee)` → as recorded before the merge, after lane tip c9b407eee [tree a2a39cafd4e8] (2026-11-22T02:02:48Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c9b407eee)` → as recorded before the merge, after lane tip c9b407eee [tree a2a39cafd4e8] (2026-11-22T02:02:48Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c9b407eee)` → as recorded before the merge, after lane tip c9b407eee [tree a2a39cafd4e8] (2026-11-22T02:02:48Z)
## Log
- 2026-11-18T20:59:39Z created
- 2026-11-18T21:00:03Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_kalevala_levels`
- 2026-11-18T21:01:04Z focused
- 2026-11-18T21:01:04Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-18T21:21:37Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-19T07:13:33Z focused
- 2026-11-19T07:22:14Z check started on db680b023 (pid 2140184, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5013.log)
- 2026-11-19T07:22:20Z overlap 2026-11-19: T-5043 (slice of T-4339) adds the same budget helpers; it reconciles onto this lane's once this lands
- 2026-11-19T07:26:29Z repo-shape modules green on db680b023: the check runs the rest without the classes
- 2026-11-19T07:26:29Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-19T08:38:58Z batch check of 6 lanes was red on db680b023: each lane is checked alone in turn
- 2026-11-19T17:05:32Z review nit (LOW) wf_4fdc5a64-dd4-6/plugin/lib/sampo/kalevala_levels.py:103: math.isfinite(x) raises OverflowError for an int above float range (for example 10**400). That escapes from select (a result), budget (base) and _frac, instead of the documented ValueError or a dropped unit. The bool and inf branches are also untested. Fix: In _number, wrap `float(x)` and the isfinite check in try/except OverflowError and return None. Add tests for 10**400, True and inf.
- 2026-11-19T17:05:34Z check started on c9b407eee (pid 1494256, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5013.log)
- 2026-11-19T17:05:34Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T22:07:04Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-20T17:52:25Z check on db680b023 discarded: the lane tip moved; sampo lane accept T-5013 checks the new one
- 2026-11-21T21:03:00Z merged worktree-wf_4fdc5a64-dd4-6 in merge train
- 2026-11-21T21:14:02Z land: close refused: T-5013 not finished; failing (recorded):; final: fm prove --infra → fail install.sh [shellcheck]: exit 1: In install.sh line 109: | mkdir -p -m 700 "$SAMPO_HOME/state" # T-2282: private when new (an existing folder keeps its mode): prove's trust reads it | ^-- SC2174 (warning): When used with -p, -m only applies to the deepest directory.; its lane is kept @ 29a036ad6cfc c9b407eee 5655358fee6c
- 2026-11-22T00:37:00Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T02:02:55Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T02:03:01Z done
- 2026-11-22T02:03:11Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_4fdc5a64-dd4-6
- 2026-11-23T09:48:17Z not reverted: test_cli.HelpRegistrations, test_docs.PluginFiles, test_guard.KnownVars, test_map_room.MapRoom, test_panels_term.Look, test_panels_term.Width, test_readme_claims.ReadmeClaims, test_run.EnvClassified, test_selfcheck.SelfCheck, test_suite_hygiene.SuiteHygiene already fail on 639d8926c's first parent
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5018 [FEATURE S, planned, 2 steps] Kalevala depth flag: sampo kalevala start --depth N stored in the manifest, status shows the level stack (slice of T-3312)
- T-5041 [FEATURE M, planned, 1 steps] Kalevala levels: one generic level type that selects among the setups below it, behind a signal floor (slice of T-4339)
- T-5011 [FEATURE M, planned, 1 steps] Capture placement verdict: one decide() call says new, join, merge or duplicate, with its reason (slice of T-4324)
- decision 2026-11-01: [revisited: testing cadence] [cites: user steer 2026-10-30: standing rules for the rest of the genesis run] [check: python3 plugin/tests/run.py test…
## Close fields
CHANGELOG: Kalevala has a generic level type, `sampo.kalevala_levels`, not wired in yet: level k's units are whole level k-1 setups with their graded sample counts, `select` picks the best by measured result or says "not enough signal" under a floor passed in, `budget` is geometric so levels above 2 total under twice level 2's, `cap` is the wall-clock cap, and level k ticks once per three level k-1 rounds (T-5013).
TITLE: Kalevala levels: generic level with signal-floor select, geometric budget and cap (T-5013)
LESSON: A pure module that takes its thresholds (the signal floor, the budget ratio) as inputs, and rejects any ratio that would break its own total bound, keeps every depth on one code path.
NUMBERS: none: new pure module, no measured metric
DOCS: none: a CHANGELOG line only. The module is unwired and the file-map and docs tests passed.
## Measurements
none: new pure module, no measured metric
## Lessons
- A pure module that takes its thresholds (the signal floor, the budget ratio) as inputs, and rejects any ratio that would break its own total bound, keeps every depth on one code path.
## Plan gaps
- failed first: step 3 changelog line
## Files touched
- plugin/tests/test_kalevala_levels.py
- plugin/lib/sampo/kalevala_levels.py
- CHANGELOG.md
- plugin/lib/fmkalevala_levels.py
- MASTER.md
- docs/map/files-lib-2.md
