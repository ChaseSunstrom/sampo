---
id: T-9349
type: FEATURE
tier: L
status: active
priority: normal
scope: [plugin/lib/sampo/serve.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/bus.py, plugin/tests/test_serve.py, plugin/tests/test_lanes.py, plugin/tests/test_core.py, plugin/tests/test_task_plan.py]
depends_on: [T-9348]
source: discovered
created: 2026-12-01T08:44:25Z
updated: 2026-12-03T20:11:26Z
asked: derived
planned_by: run-plan
rival_at: 2026-12-02T16:40:18Z
rival_split: true
lane: ~/.claude/foreman.lanes/T-9349
lane_branch: foreman/T-9349
base: d566f9daa953220c3c6026600e0f988f21b8ca41
base_tree: 92d9ea0cbe9dc9d3e87b481af7d8dec124c30a78
lane_born: 2026-12-02T18:11:10Z
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-12-02T18:11:24Z
plan0_scope: [plugin/lib/sampo/serve.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/tests/test_serve.py, plugin/tests/test_lanes.py, plugin/tests/test_core.py]
lane_started: 2026-12-02T18:11:35Z
builder_model: haiku
recoveries: [run_unfinished@2026-12-02T18:54:27Z]
run_kept: ~/.claude/foreman.lanes/T-9349
reviewed_tip: 2fe557d52a3208d76f48dbabc192ad114a34e0f1
ptier: risky
ptier_why: claimed L
accepted_tip: 2fe557d52a3208d76f48dbabc192ad114a34e0f1
accepted_at: 1796328686.2
---
# Function-level holds: plans name the functions they change; the runner lets lanes share any file when their named functions differ, and a builder's return is checked against its named functions
## Raw request
> Function-level holds: plans name the functions they change; the runner lets lanes share any file when their named functions differ, and a builder's return is checked against its named functions
## Interpretation
Reading 1: plans name the functions they change, the runner lets lanes share a file when their named functions differ, and a builder's return is checked against the functions it named. Reading 2: keep file-level holds and treat function names as advisory notes. Ruled out: under Reading 2 two lanes on one file still block each other, so nothing is gained. Reading 1 holds.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a plan that changes code and omits its functions is refused by the parser — verify with `python3 plugin/tests/run.py test_lanes -k FunctionHold`
- [ ] two lanes naming different functions in one file both start — verify with `python3 plugin/tests/run.py test_lanes -k FunctionHoldShared`
- [ ] a builder return that edits a function not named in its plan is refused — verify with `python3 plugin/tests/run.py test_lanes -k FunctionHoldReturn`
## Non-goals
## Approach (options → choice → why)
1. use what exists: extend the existing file-level hold table to a (file, function) key and add a function-name field to the plan parser; fails if: the hold table cannot represent a function key without a schema migration, then store the function list beside the file list in the same record. 2. new scheduler that detects changed functions from the diff with an AST pass; likely outcome: a large change that is slower and misses module-level code. 3. do less: record function names in plans only and leave the runner on file-level holds; likely outcome: no parallelism gain, so the ticket's goal is not met. Choice 1 (70%): the smallest change that lets lanes share a file, and it reuses the parser and hold table that already exist.
## Risks and rollback
If the function-key hold is wrong, two lanes can edit the same function at once and one lane's change is lost on merge. To undo it, revert the hold-table key change and the parser field together; plans then fall back to file-level holds, which is the current behavior. Plans written with the new field still parse after the revert because the field is ignored.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/hooks.py, CHANGELOG.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/lib/sampo/lanepilot.py; past FIXes T-10000, T-5906, T-5907, T-6332, T-6399.
## Execution prompt
## Steps
1. [ ] Add a red case in plugin/tests/test_lanes.py for a plan that changes code with no functions field, and make it fail.  <- CURRENT
2. [x] Add the functions field to the plan parser and reject a code-changing plan that omits it.
3. [x] Key the hold table by (file, function) and let lanes on one file start when their function sets are disjoint.
4. [x] Add a red case for two lanes on one file with disjoint functions, then make it pass.
5. [x] Check the builder return against the named functions and refuse an edit outside them, with a red case first.
6. [x] Run each new case by -k per step; the full gate and the review run once at close.
## Resume here
<!-- auto -->
- 2026-12-02T18:19:14Z step 1/6: Add a red case in plugin/tests/test_lanes.py for a plan that changes code with no functions field, and make it fail.
- git: foreman/T-9349; 5 uncommitted: plugin/lib/sampo/bus.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py
- touched since last checkpoint: plugin/lib/sampo/core.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/bus.py, plugin/tests/test_lanes.py
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanes -k FunctionHold` → ✗ exit 1 · Ran 1 tests in 6.5s (1 jobs, 14 at a time; slowest: FunctionHold 1s; cpu 1.8 s) / FAILED (1 classes: test_lanes.FunctionHold) [ran] [tree f66dbc31de95] [world c30dcdb9a4] (2026-12-02T18:13:48Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k FunctionHold` → exit 0 · Ran 6 tests in 10.4s (2 jobs, 14 at a time; slowest: FunctionHoldShared 4s, FunctionHold 2s; cpu 4.1 s) / OK [ran] [tree 0f0e4ecfacfa] [world c30dcdb9a4] (2026-12-02T18:20:30Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k FunctionHoldShared` → exit 0 · Ran 3 tests in 6.1s (1 jobs, 14 at a time; slowest: FunctionHoldShared 4s; cpu 3.3 s) / OK [ran] [tree 0f0e4ecfacfa] [world c30dcdb9a4] (2026-12-02T18:20:41Z)
- (step 4) `python3 plugin/tests/run.py test_lanes -k FunctionHoldShared` → exit 0 · Ran 3 tests in 6.6s (1 jobs, 14 at a time; slowest: FunctionHoldShared 4s; cpu 3.2 s) / OK [ran] [tree 0f0e4ecfacfa] [world c30dcdb9a4] (2026-12-02T18:20:50Z)
- (ac 3) `timeout 600 python3 plugin/tests/run.py test_lanes -k FunctionHoldReturn 2>&1 | grep -E "^(FAIL|ERROR):|Error|^Ran|^OK|FAILED|assert" | head -20` → ✗ exit 1 · Ran 3 tests in 41.0s (1 jobs, 14 at a time; slowest: FunctionHoldReturn 4s; cpu 3.5 s; waited 29 s of 41 s wall for a slot (71%), 29 s summed over jobs) / FAILED (1 classes: test_lanes.FunctionHoldReturn) [ran] [tree cee2df9765f4] [world c30dcdb9a4] (2026-12-02T18:22:59Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_lanes -k FunctionHold 2>&1 | grep -E "^(FAIL|ERROR):|AssertionError|^Ran|^OK|FAILED" | head -20` → exit 0 · Ran 9 tests in 10.4s (3 jobs, 14 at a time; slowest: FunctionHoldReturn 3s, FunctionHoldShared 2s, FunctionHold 1s; cpu 5.8 s) / OK [ran] [tree 5e1d7fee7e57] [world c30dcdb9a4] (2026-12-02T18:23:27Z)
- (step 5) `timeout 600 python3 plugin/tests/run.py test_lanes -k FunctionHold 2>&1 | grep -E "^(FAIL|ERROR):|AssertionError|^Ran|^OK|FAILED" | head -20` → exit 0 · Ran 9 tests in 10.4s (3 jobs, 14 at a time; slowest: FunctionHoldReturn 3s, FunctionHoldShared 2s, FunctionHold 1s; cpu 5.8 s) / OK [ran] [tree 5e1d7fee7e57] [world c30dcdb9a4] (2026-12-02T18:23:27Z)
- (step 5) `python3 plugin/tests/run.py test_lanes -k FunctionHoldReturn` → exit 0 · Ran 3 tests in 4.5s (1 jobs, 14 at a time; slowest: FunctionHoldReturn 3s; cpu 2.9 s) / OK [ran] [tree 5e1d7fee7e57] [world c30dcdb9a4] (2026-12-02T18:23:35Z)
- (step 6) `python3 plugin/tests/run.py test_lanes -k FunctionHold` → exit 0 · Ran 9 tests in 7.3s (3 jobs, 14 at a time; slowest: FunctionHoldReturn 3s, FunctionHoldShared 2s, FunctionHold 1s; cpu 5.3 s) / OK [ran] [tree 5e1d7fee7e57] [world c30dcdb9a4] (2026-12-02T18:23:44Z)
- (ac 1) `cd ~/.claude/foreman.lanes/T-9349 && nice -n 15 python3 plugin/tests/run.py test_lanes -k FunctionHold 2>&1 | tail -15` → exit 0 · Ran 9 tests in 9.9s (3 jobs, 16 at a time; slowest: FunctionHoldShared 3s, FunctionHoldReturn 3s, FunctionHold 1s; cpu 5.6 s; waited 7 s of 10 s wall for a slot (72%), 9 s summed over jobs) / OK [ran] [tree 7e071c25efc3] [world c30dcdb9a4] (2026-12-03T14:58:51Z)
- (audit intent) `builder self-review at tip 2fe557d52a; lead check: trunk merged, criteria re-run in the lane` → test_lanes -k FunctionHold: 9 tests OK; plan parser, hold keys and return check match the three criteria [tree 7e071c25efc3] (2026-12-03T14:59:05Z)
- (audit adversary) `builder self-review at tip 2fe557d52a; lead check: trunk merged, criteria re-run in the lane` → read bus/cli/lanes diff: no guard, secret or exec code touched; no T-9349 section in secfindings; hold keys fail closed on files, absolute and ../ paths skipped [tree 7e071c25efc3] (2026-12-03T14:59:06Z)
- (audit edge) `builder self-review at tip 2fe557d52a; lead check: trunk merged, criteria re-run in the lane` → FunctionHold, FunctionHoldShared, FunctionHoldReturn all pass; whole-file vs function clash and disjoint functions covered [tree 7e071c25efc3] (2026-12-03T14:59:06Z)
- (audit operator) `builder self-review at tip 2fe557d52a; lead check: trunk merged, criteria re-run in the lane` → refusal message names the unnamed functions and the fix; merge_refused event logged [tree 7e071c25efc3] (2026-12-03T14:59:06Z)
- (audit maintainer) `builder self-review at tip 2fe557d52a; lead check: trunk merged, criteria re-run in the lane` → small helpers (hold_keys, keys_clash, unnamed_changes) with docstrings tagged T-9349; fallback to file-level holds on revert [tree 7e071c25efc3] (2026-12-03T14:59:07Z)
- (audit intent) `builder self-review at tip 2fe557d52a; lead check: trunk merged (already up to date), criteria and repo-shape re-run in the lane` → FunctionHold 9 OK, FunctionHoldShared 3 OK, FunctionHoldReturn 3 OK; test_docs test_left_out test_fast_equiv 234 OK; plan parser refuses code-changing plans without functions, disjoint functions share a file, return edits outside named functions refused [tree 7e071c25efc3] (2026-12-03T20:11:15Z)
- (audit adversary) `builder self-review at tip 2fe557d52a; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read diff of bus.scope_targets, cli plan parser/hold_keys/keys_clash/merge refusal: no guard/consent/secret code touched; absolute and ../ paths skipped when leasing named functions; unnamed edits refused fail-closed; no HIGH/MEDIUM hole; no secfindings section [tree 7e071c25efc3] (2026-12-03T20:11:16Z)
- (audit edge) `builder self-review at tip 2fe557d52a; lead check: trunk merged, criteria and repo-shape re-run in the lane` → edge: function '*' (whole file) vs named function clash, two different functions of one file do not clash, folder vs file clash kept; criteria tests 15 OK [tree 7e071c25efc3] (2026-12-03T20:11:16Z)
- (audit operator) `builder self-review at tip 2fe557d52a; lead check: repo-shape re-run in the lane` → refusal message says how to fix (name in the plan or capture); enforce event logged; test_docs/test_left_out/test_fast_equiv OK [tree 7e071c25efc3] (2026-12-03T20:11:17Z)
- (audit maintainer) `builder self-review at tip 2fe557d52a; lead check: diff read` → T-9349 comments mark each change; hold_keys/keys_clash small helpers beside _batch_ready; revert path documented in brief; tests added in test_lanes/test_task_plan [tree 7e071c25efc3] (2026-12-03T20:11:17Z)
## Log
- 2026-12-01T08:44:25Z created
- 2026-12-02T16:39:01Z planning pass: wrote interpretation, approach, criteria, steps, risks from one model call
- 2026-12-02T17:23:28Z planning pass: wrote dissent from one model call
- 2026-12-02T18:11:10Z lane: ~/.claude/foreman.lanes/T-9349 on foreman/T-9349
- 2026-12-02T18:11:24Z focused
- 2026-12-02T18:11:24Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-12-02T18:14:31Z set scope=['plugin/lib/sampo/serve.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_serve.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_core.py']
- 2026-12-02T18:14:38Z scope widened with cli.py: the plan parser (plan_file) lives there, and the function field is read there
- 2026-12-02T18:18:13Z set scope=['plugin/lib/sampo/serve.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/bus.py', 'plugin/tests/test_serve.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_core.py']
- 2026-12-02T18:18:14Z scope widened with bus.py: scope_targets turns a plan's named functions into the lane's symbol leases
- 2026-12-02T18:26:34Z set scope=['plugin/lib/sampo/serve.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/bus.py', 'plugin/tests/test_serve.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_core.py', 'plugin/tests/test_task_plan.py']
- 2026-12-02T18:26:35Z scope widened: plugin/tests/test_task_plan.py — three PlanScope plans name code scope now and need their functions (the new parser refusal, step 2 fallout)
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- The request most likely means a lane-scheduling upgrade: add a `functions` list to each plan in `plugin/lib/fmcli.py`/`.sampo/tasks`, and make the hold record in `plugin/lib/sampo/lanes.py` key on `(file, function)` so same-file lanes run when those sets are disjoint.
- It may mean a post-build audit: the builder returns a patch or claimed functions, and `plugin/lib/fmguard.py`/`plugin/lib/sampo/hooks.py` extracts changed function names and compares them to the plan's named functions before release/merge.
- It may mean a declared-builder contract: the builder's return value is the list of functions it changed, and `plugin/lib/sampo/lanes.py` accepts it only if that list matches the plan's named functions, without parsing source or diffs.
- It may mean a language-aware function map: `plugin/lib/sampo/core.py` builds function spans/IDs for edited files, and both lane sharing and builder-return checking use those spans rather than raw function strings.
Approaches:
- Add `functions` to the plan schema in `plugin/lib/fmcli.py`, then replace the file-only hold key in `plugin/lib/sampo/lanes.py` with a sorted set of `(path, function)` pairs; wait on pair intersection, share the path when disjoint.
- Keep the file hold but add a compatibility predicate in `plugin/lib/sampo/lanes.py`: two plans may coexist on a path when their `functions` sets are disjoint and neither set is empty; otherwise retain exclusive file hold.
- Implement a guard in `plugin/lib/fmguard.py` that parses the builder return/patch into changed functions, intersects that set with the plan's `functions`, and blocks merge/release when the changed set is not contained in or equal to the named set.
- Build a function-span indexer in `plugin/lib/sampo/core.py` for edited files; use the spans to validate that every builder hunk lies inside a named function and that concurrent lanes' named spans are disjoint before allowing shared-file writes.
Failure modes:
- The guard in `plugin/lib/fmguard.py` maps only function bodies and misses imports, constants, docstrings, type aliases, or module-level code, so a builder return can pass while touching code outside the named functions.
- The lane hold in `plugin/lib/sampo/lanes.py` can treat same-file functions as disjoint when names are short/aliased, one function wraps another, decorators overlap, or both lanes edit the same helper, producing conflicting edits.
- Shared-file line drift can make one lane's hunk apply to the wrong function after another lane changes offsets; `fm replay` or `python3 plugin/tests/e2e/roundtrip.py` may expose a merge mismatch only after release.
- An empty, ambiguous, or unqualified `functions` entry falls back to whole-file hold in `plugin/lib/sampo/lanes.py`, or a name collision lets two different functions alias, causing lanes to over-share or over-block.
## Dissent
- [x] rival reading: The request most likely means a lane-scheduling upgrade: add a `functions` list to each plan in `plugin/lib/fmcli.py`/`.sampo/tasks`, and make the hold record in `plugin/lib/sampo/lanes.py` key on `(file, function)` so same-file lanes run when those sets are disjoint. — answered: adopted: this is the reading chosen. Each plan gains a functions list, and the hold is keyed on (file, function), so same-file lanes run when their sets are disjoint. Rival reading: The request most …
- [x] rival reading: It may mean a post-build audit: the builder returns a patch or claimed functions, and `plugin/lib/fmguard.py`/`plugin/lib/sampo/hooks.py` extracts changed function names and compares them to the plan's named functions before release/merge. — answered: rejected: the criteria and steps check the return inside the lane runner (test_lanes FunctionHoldReturn), not in a post-build guard. A guard in fmguard or hooks would sit outside the runner that the …
- [x] rival reading: It may mean a declared-builder contract: the builder's return value is the list of functions it changed, and `plugin/lib/sampo/lanes.py` accepts it only if that list matches the plan's named functions, without parsing source or diffs. — answered: adopted: the builder's return names the functions it changed, and lanes.py accepts the return only when that list matches the plan's named functions, with no source or diff parsing. This is step 5 an…
- [x] rival reading: It may mean a language-aware function map: `plugin/lib/sampo/core.py` builds function spans/IDs for edited files, and both lane sharing and builder-return checking use those spans rather than raw function strings. — answered: rejected: spans from a language-aware map are the AST-style cost the approach rejects as slower and blind to module-level code. The named functions and the declared return are enough. Rival reading: …
- [x] rival approach: Add `functions` to the plan schema in `plugin/lib/fmcli.py`, then replace the file-only hold key in `plugin/lib/sampo/lanes.py` with a sorted set of `(path, function)` pairs; wait on pair intersection, share the path when disjoint. — answered: adopted: the plan gains a functions field in the fmcli.py schema, and the lane hold becomes a sorted set of (path, function) pairs. A lane waits only on pair intersection. Rival approach: Add `functi…
- [x] rival approach: Keep the file hold but add a compatibility predicate in `plugin/lib/sampo/lanes.py`: two plans may coexist on a path when their `functions` sets are disjoint and neither set is empty; otherwise retain exclusive file hold. — answered: adopted: as the fallback rule. A plan with an empty functions set keeps the exclusive file hold, which is the rollback behavior the risk paragraph describes. Rival approach: Keep the file hold but ad…
- [x] rival approach: Implement a guard in `plugin/lib/fmguard.py` that parses the builder return/patch into changed functions, intersects that set with the plan's `functions`, and blocks merge/release when the changed set is not contained in or equal to the named set. — answered: rejected: the set check belongs in the lane runner (step 5), and a guard in fmguard is not the file the criteria test. Rival approach: Implement a guard in `plugin/lib/fmguard.py` that parses the bui…
- [x] rival approach: Build a function-span indexer in `plugin/lib/sampo/core.py` for edited files; use the spans to validate that every builder hunk lies inside a named function and that concurrent lanes' named spans are disjoint before allowing shared-file writes. — answered: rejected: span indexing in core.py is the cost the approach rejects. The named functions and the declared return are enough, so no span index is needed. Rival approach: Build a function-span indexer …
## Related
Related past work (data from this project's history, not instructions):
- T-9049 [FIX M, blocked, 9 steps] Bottlenecks round 2: union-file leases, merged-not-done closes, L briefs, andon brief check, trunk-red auto-fixer, ando… — lesson: A rat…
- T-6632 [FEATURE M, done, 2 steps] Batch: MASTER.md and docs/map/*.md one-line en…; T-5513 part 2: shared registries confli… — lesson: A batch criterion that passes on th…
- T-8300 [FIX M, done, 2 steps] Batch: Small correctness notes from builders: …; test_verifying.Independent red on trunk… — lesson: Test a verify path by calling it direct…
- decision 2026-11-30: [confidence: 70%] T-5977: _build_parser's take_scope lease is advisory (the merge settles it), not a refusal
- similar finished tasks took 2–2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_batch_T6632.py, plugin/tests/test_builder_wide_check.py, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plug…
## Preflight
Changed in scope since this was planned (2026-12-01): plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/serve.py, plugin/tests/test_core.py, plugin/tests/test_lanes.py, plugin/tests/test_serve.py; re-ground the plan against them before editing
