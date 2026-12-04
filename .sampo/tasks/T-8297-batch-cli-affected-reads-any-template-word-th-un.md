---
id: T-8297
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/tests/test_affected_rules.py, plugin/tests/test_gitattributes_union.py, plugin/lib/sampo/train.py, plugin/tests/test_lanes.py]
depends_on: []
source: discovered
created: 2026-11-29T23:25:27Z
updated: 2026-11-30T10:05:14Z
asked: derived
batch: [T-5944, T-7832]
planned_by: run-plan
plan_verify: [sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*']
base: 34294c63a201d01bf6d53116b8bea773c210946b
base_tree: b52618e87b0e226e8f5298867d4951354f6ed104
predict_minutes: 23
predict_attempts: 1
plan0_at: 2026-11-30T08:35:25Z
plan0_scope: [plugin/lib/sampo/cli.py, plugin/tests/test_affected_rules.py, plugin/tests/test_gitattributes_union.py]
builder_model: haiku
review_tree: 9b94c3788671
changes_asked: aefecc6fdbd677fd3
changes_asked_at: 2026-11-30T09:09:17Z
changes_asked_tree: bcb9fcb51eb2
ptier: normal
ptier_why: claimed M; 195 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py
verified: strong
unproven: [meaning]
builder_returned: 2026-11-30T09:31:43Z
returned_tip: bf3ec6255c1381ea06a18d2e41905f4c236dc6e6
deferred_to: T-8760
deferred_tree: 9b94c3788671
reviewed_tip: 2759f6a23801dcc237acc81558f79b6f29f933e8
accepted_tip: 2759f6a23801dcc237acc81558f79b6f29f933e8
accepted_at: 1796031490.4
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-30T10:03:58Z
---
# Batch: cli.affected reads any template word th…; Union count check sees only top-level n…
## Raw request
> T-5944: cli.affected reads any template word that names an existing file as the runner (home, _runner_takes_class_ids), so an absolute path in an affected template (e.g. a mark file) silently drops every test: only the template's first runner token should count
> T-7832: Union count check sees only top-level names: a method or nested def added at one spot that repeats a method already in a class elsewhere in the same file passes _insertion_union and Python shadows it silently; extend the duplicate check into class bodies (from T-5937's audit)
## Interpretation
Reading 1: do T-5944, T-7832 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8297. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-5944: cli.affected reads any template word that names an existing file as the runner (home,… works — verify with `python3 plugin/tests/run.py test_lanes -k AffectedFirstRunnerToken`
- [x] T-7832: Union count check sees only top-level names: a method or nested def added at one spot… works — verify with `python3 plugin/tests/run.py test_lanes -k UnionCountClassBodies`
## Non-goals
## Approach (options → choice → why)
1. use what exists: reuse cli.affected's existing template parse and _runner_takes_class_ids, restrict the runner to the template's first token, and extend the _insertion_union walk with ast into class bodies; fails if: a template legitimately puts the runner after a wrapper token, and the first-token rule drops it. 2. do less: fix only the top-level template token (T-5944) and leave class bodies to T-5937's audit; likely outcome: T-7832 stays open and Python keeps shadowing a repeated method silently. 3. separate ast linter: run the class-body check as its own pass; fails if: it duplicates the union check and the two disagree on nested defs. Choice 1 (70%): both members sit on the same parse path, so one change covers both; the wrapper-token risk gets a failing test written first.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/tests/test_audit.py, plugin/lib/sampo/core.py, plugin/tests/test_lanes.py, plugin/lib/sampo/train.py; past FIXes T-6188, T-6677, T-6723, T-6768, T-6896.
## Execution prompt
## Steps
1. [x] T-5944: cli.affected reads any template word that names an existing file as the runner (home,…
2. [x] T-7832: Union count check sees only top-level names: a method or nested def added at one spot…
## Resume here
<!-- auto -->
- 2026-11-30T09:04:56Z steps 2/2 done
- git: foreman/T-8297; 3 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/tests/test_lanes.py
- touched since last checkpoint: plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/tests/test_lanes.py
## Docs impact
none: internal fix to the affected runner pick and the union's duplicate check; no user-facing doc describes either
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanes -k AffectedFirstRunnerToken` → exit 0 · Ran 2 tests in 2.3s (1 jobs, 16 at a time; slowest: AffectedFirstRunnerToken 1s; cpu 1.7 s) / OK [ran] [tree d1282c601d8b] [world c30dcdb9a4] (2026-11-30T08:51:07Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k UnionCountClassBodies` → exit 0 · Ran 2 tests in 1.9s (1 jobs, 16 at a time; slowest: UnionCountClassBodies 0s; cpu 1.4 s) / OK [ran] [tree d1282c601d8b] [world c30dcdb9a4] (2026-11-30T08:51:10Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k AffectedFirstRunnerToken` → exit 0 · Ran 2 tests in 2.4s (1 jobs, 16 at a time; slowest: AffectedFirstRunnerToken 1s; cpu 1.8 s) / OK [ran] [tree bcb9fcb51eb2] [world c30dcdb9a4] (2026-11-30T09:05:44Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k UnionCountClassBodies` → exit 0 · Ran 4 tests in 1.8s (1 jobs, 16 at a time; slowest: UnionCountClassBodies 0s; cpu 1.4 s) / OK [ran] [tree bcb9fcb51eb2] [world c30dcdb9a4] (2026-11-30T09:05:47Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k AffectedFirstRunnerToken` → exit 0 · Ran 4 tests in 1.8s (1 jobs, 16 at a time; slowest: AffectedFirstRunnerToken 1s; cpu 1.6 s) / OK [ran] [tree 74f3e853b6dc] [world c30dcdb9a4] (2026-11-30T09:30:23Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k UnionCountClassBodies` → exit 0 · Ran 6 tests in 1.4s (1 jobs, 16 at a time; slowest: UnionCountClassBodies 0s; cpu 1.3 s) / OK [ran] [tree 74f3e853b6dc] [world c30dcdb9a4] (2026-11-30T09:30:25Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k AffectedFirstRunnerToken` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T09:30:23Z [ran] [tree 74f3e853b6dc] [world c30dcdb9a4] (2026-11-30T09:30:54Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k UnionCountClassBodies` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T09:30:25Z [ran] [tree 74f3e853b6dc] [world c30dcdb9a4] (2026-11-30T09:30:54Z)
- (audit intent) `fm-reviewer pass (intent, adversary, edge) on the diff; 4 MEDIUM findings fixed test-first (binary interpreter as runner; placeholder in quotes; second property setter; deep expression); regression run 895 tests, only the 5 classes already red on trunk` → MEDIUM project-local interpreter (.venv/bin/python) picked as runner fixed: binary files are not runners, test_a_binary_interpreter_inside_the_project_is_not_the_runner; the docstring now states the class rule [tree 74f3e853b6dc] (2026-11-30T09:30:54Z)
- (audit adversary) `fm-reviewer pass (intent, adversary, edge) on the diff; 4 MEDIUM findings fixed test-first (binary interpreter as runner; placeholder in quotes; second property setter; deep expression); regression run 895 tests, only the 5 classes already red on trunk` → MEDIUM second @x.setter silently replaced the first fixed (accessor keys), test_a_second_property_setter_beside_the_first_is_refused; the first setter still unions, existing test green [tree 74f3e853b6dc] (2026-11-30T09:30:54Z)
- (audit edge) `fm-reviewer pass (intent, adversary, edge) on the diff; 4 MEDIUM findings fixed test-first (binary interpreter as runner; placeholder in quotes; second property setter; deep expression); regression run 895 tests, only the 5 classes already red on trunk` → MEDIUM placeholder inside quotes raised ValueError fixed (balanced fallback), test_a_placeholder_inside_quotes_does_not_raise; LOW RecursionError in the class walk now None, test_an_expression_too_deep_to_walk_is_no_class_count [tree 74f3e853b6dc] (2026-11-30T09:30:54Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k AffectedFirstRunnerToken` → exit 0 · Ran 4 tests in 1.9s (1 jobs, 16 at a time; slowest: AffectedFirstRunnerToken 1s; cpu 1.7 s) / OK [ran] [tree be3c45de6a13c4c3adc53abdc05ba17a20eef819] [world c30dcdb9a4] (2026-11-30T09:31:49Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k UnionCountClassBodies` → exit 0 · Ran 6 tests in 1.7s (1 jobs, 16 at a time; slowest: UnionCountClassBodies 0s; cpu 1.4 s) / OK [ran] [tree be3c45de6a13c4c3adc53abdc05ba17a20eef819] [world c30dcdb9a4] (2026-11-30T09:31:49Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree be3c45de6a13] (2026-11-30T09:35:06Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree be3c45de6a13] (2026-11-30T09:35:07Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 9b94c3788671] (2026-11-30T09:38:07Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 9b94c3788671] (2026-11-30T09:38:07Z)
- (audit adversary) `fm audit run (findings deferred to T-8760)` → ok [tree 9b94c3788671] (2026-11-30T09:38:08Z)
## Log
- 2026-11-29T23:25:27Z created
- 2026-11-30T08:34:58Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T08:35:20Z planning pass: scope plugin/lib/sampo/cli.py, plugin/tests/test_affected_rules.py, plugin/tests/test_gitattributes_union.py
- 2026-11-30T08:35:23Z lane: ~/.claude/foreman.lanes/T-8297 on foreman/T-8297
- 2026-11-30T08:35:25Z focused
- 2026-11-30T08:35:25Z predicted from its closes: 23 min, 1 attempt(s)
- 2026-11-30T08:38:14Z set scope=['plugin/lib/sampo/cli.py', 'plugin/tests/test_affected_rules.py', 'plugin/tests/test_gitattributes_union.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_lanes.py']
- 2026-11-30T08:38:16Z scope widened: train.py holds _insertion_union (T-7832's union check is there) and the AC tests named by the criteria run in test_lanes (run.py takes the module name, so -k finds them there only)
- 2026-11-30T09:04:41Z review (fm-reviewer, one pass): fixed the runner scan to the words before {names}; counted def bodies; exempted @x.setter/getter/deleter and @overload; kept the class-name check per class, as the top-level check is. Left: shlex ValueError on an unbalanced template quote in home() (pre-existing, same as trunk)
- 2026-11-30T09:31:13Z done
- 2026-11-30T09:31:28Z committed 058e4cc325 (4 files)
- 2026-11-30T09:31:43Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T10:03:58Z merged foreman/T-8297 in merge train
- 2026-11-30T10:05:14Z lane removed: ~/.claude/foreman.lanes/T-8297
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6768 [FIX M, done, 2 steps] Batch: FIX: a multi-line --step is cut to its …; Audit results are stored cut at about 4… — lesson: A text cut or join belongs in every pat…
- T-8437 [FIX M, blocked, 2 steps] Batch: The intent audit reviewer still Reads t…; Builders and fixers cannot read their b…
- T-6622 [FIX M, blocked, 8 steps] Batch: test_bench_hooks Modules (T-3139) is fl…; - plugin/tests/test_lane_land.py:27 set…; test_board_verbs release_che…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- the similar finished task took 2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_baseline_close.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/cli.py; re-ground the plan against them before editing
## Measurements
_class_bound: one extra AST walk per conflicted .py union on the land/train path (not a hook); about 244 ms on cli.py (982 KB), measured before the single-parse change; unconflicted merges unchanged
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- a runner pick must skip binaries and handle a placeholder inside quotes; a repeated property setter replaces the first silently, so count each accessor
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/train.py
