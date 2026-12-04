---
id: T-5912
type: PERFORMANCE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-22T17:54:48Z
updated: 2026-11-22T20:00:58Z
asked: derived
rival_at: 2026-11-22T18:25:03Z
rival_split: true
builder_model: sonnet
base: 0fd41193262095e2e08b3171197f1dcc99a23c73
base_tree: a42f1fde24f3b033e656ebee6eef248fb2fc7386
predict_minutes: 37
predict_attempts: 1
plan0_at: 2026-11-22T18:26:36Z
plan0_scope: []
pilot_for: 2026-11-22T18:58:15Z
review_tree: 903515bf718a
builder_returned: 2026-11-22T18:58:15Z
reviewed_tip: f5a3be9201926fe6a9eae53a7341cff3d728a5d9
ptier: normal
ptier_why: claimed M; 5 files; 666 changed lines; no linked test for plugin/lib/sampo/train.py
accepted_at: 1795375138.3
lane_stop: merged 2026-11-22T19:37:09Z
verified: strong
unproven: [perf-typed]
---
# The land never spends its train time re-closing leftovers that fail on a known trunk red: those wait until trunk goes green, and the rest close in parallel after the train
## Raw request
> The land never spends its train time re-closing leftovers that fail on a known trunk red: those wait until trunk goes green, and the rest close in parallel after the train
## Interpretation
1) Stop re-running closes that can't pass and stop them delaying trains (chosen: since 11:33 the land spent its time on ~20 doomed closes before any train). 2) Only fix the trunk reds (ruled out: the next trunk red stalls it again).
## Assumptions (confidence)
## Acceptance criteria
- [x] a leftover whose last close failed only on tests that run.py records as known red on trunk is skipped with one line and requeued when those classes go green — verify with `python3 plugin/tests/run.py test_train -k LeftoverKnownRed`
- [x] leftover closes run after the train's merges (or beside them, in parallel up to the CPU budget), never in front of the first train — verify with `python3 plugin/tests/run.py test_train -k LeftoverOrder`
## Non-goals
## Approach (options → choice → why)
1) Known-red skip plus drain after the train. fails if: a known-red record is stale (rerun when trunk's red set changes). 2) Use what exists: the land's existing leftover queue with a 'red on trunk' reason. fails if: it still runs them first. 3) Do less: cap leftovers per land at 5. fails if: real closes starve. Choice 1 (85%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] Read run.py's known-red records; skip leftovers whose recorded failing classes are all known red on trunk; requeue on green
2. [x] Move leftover draining after the train's merge phase, parallel up to the close budget; test the ordering
## Resume here
<!-- auto -->
- 2026-11-22T18:50:06Z steps 2/2 done
- git: worktree-agent-a9d0c31edd5709258; 1 uncommitted: plugin/tests/test_train.py
- touched since last checkpoint: plugin/tests/run.py, plugin/tests/test_lane_land.py, plugin/tests/test_run_record.py, plugin/lib/sampo/train.py, plugin/tests/test_train.py
## Docs impact
none: internal land ordering; the run.py --known-red flag is described in its own help line
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_train -k LeftoverKnownRed` → exit 0 · Ran 5 tests in 16.9s (1 jobs, 16 at a time; slowest: LeftoverKnownRed 16s; cpu 12.0 s) / OK [ran] [tree ad9e4be37c52] [world c30dcdb9a4] (2026-11-22T18:34:21Z)
- (step 1) `python3 plugin/tests/run.py test_train -k LeftoverKnownRed` → exit 0 · Ran 5 tests in 16.9s (1 jobs, 16 at a time; slowest: LeftoverKnownRed 16s; cpu 12.0 s) / OK [ran] [tree ad9e4be37c52] [world c30dcdb9a4] (2026-11-22T18:34:21Z)
- (step 1) `python3 plugin/tests/run.py test_train -k LeftoverKnownRed` → exit 0 · Ran 5 tests in 13.6s (5 jobs, 16 at a time; slowest: LeftoverKnownRed.test_the_skipped_leftover_is_requeued_when_the_classes_go_green 5s, LeftoverKnownRed.test_a_leftover_refused_only_on_known_red_classes_is_skipped_with_one_line 5s, LeftoverKnownRed.test_a_refusal_naming_a_class_that_is_not_red_is_closed_as_before 5s; cpu 13.5 s; waited 12 s of 14 s wall for a slot (85%), 30 s summed over jobs) / OK [ran] [tree 7fa685692bb1] [world c30dcdb9a4] (2026-11-22T18:44:46Z)
- (step 2) `python3 plugin/tests/run.py test_train -k LeftoverOrder` → exit 0 · Ran 5 tests in 15.6s (5 jobs, 16 at a time; slowest: LeftoverOrder.test_the_leftovers_close_after_the_first_train_not_in_front_of_it 9s, LeftoverOrder.test_one_close_at_a_time_when_the_host_has_no_room 5s, LeftoverOrder.test_leftover_closes_run_in_parallel_up_to_the_budget 5s; cpu 16.2 s; waited 5 s of 16 s wall for a slot (34%), 16 s summed over jobs) / OK [ran] [tree 7fa685692bb1] [world c30dcdb9a4] (2026-11-22T18:45:03Z)
- (audit adversary) `sampo:fm-reviewer af8277d20191ffd81` → approve with nits, 0 findings [tree 903515bf718a] (2026-11-22T18:48:14Z)
- (audit edge) `sampo:fm-reviewer af8277d20191ffd81` → approve with nits, 0 findings [tree 903515bf718a] (2026-11-22T18:48:14Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k LeftoverKnownRed` → exit 0 · Ran 7 tests in 23.9s (7 jobs, 16 at a time; slowest: LeftoverKnownRed.test_a_refusal_naming_a_class_that_is_not_red_is_closed_as_before 6s, LeftoverKnownRed.test_a_refusal_that_failed_a_build_or_lint_command_is_closed_though_it_names_a_red_class 6s, LeftoverKnownRed.test_a_leftover_refused_only_on_known_red_classes_is_skipped_with_one_line 5s; cpu 17.9 s; waited 17 s of 24 s wall for a slot (73%), 66 s summed over jobs) / OK [ran] [tree ecad41e4fc51] [world c30dcdb9a4] (2026-11-22T18:57:43Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k LeftoverOrder` → exit 0 · Ran 6 tests in 17.3s (6 jobs, 16 at a time; slowest: LeftoverOrder.test_the_leftovers_close_after_the_first_train_not_in_front_of_it 9s, LeftoverOrder.test_one_close_at_a_time_when_the_host_has_no_room 5s, LeftoverOrder.test_the_close_budget_is_asked_again_when_the_leftovers_are_drained 5s; cpu 19.4 s; waited 16 s of 17 s wall for a slot (90%), 40 s summed over jobs; left free slots to others: a priority run 2 s of 17 s wall) / OK [ran] [tree ecad41e4fc51] [world c30dcdb9a4] (2026-11-22T18:58:01Z)
- (audit adversary) `fm-reviewer round 1, builder round 2 f5a3be920 fixed both MEDIUMs` → approve: no close race (commit under train lock, gate reuse ignores CHANGELOG/mirror); known-red skip only from structured failed-test parts; extra closers only after a passing close [tree ecad41e4fc51] (2026-11-22T18:59:31Z)
- (audit intent) `fm-reviewer round 1, builder round 2 f5a3be920 fixed both MEDIUMs` → approve: no close race (commit under train lock, gate reuse ignores CHANGELOG/mirror); known-red skip only from structured failed-test parts; extra closers only after a passing close [tree ecad41e4fc51] (2026-11-22T18:59:32Z)
- (audit edge) `fm-reviewer round 1, builder round 2 f5a3be920 fixed both MEDIUMs` → approve: no close race (commit under train lock, gate reuse ignores CHANGELOG/mirror); known-red skip only from structured failed-test parts; extra closers only after a passing close [tree ecad41e4fc51] (2026-11-22T18:59:32Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k LeftoverKnownRed` → exit 0 · Ran 7 tests in 17.5s (1 jobs, 16 at a time; slowest: LeftoverKnownRed 17s; cpu 14.1 s) / OK [ran] [tree f7fc7305d459] [world c30dcdb9a4] (2026-11-22T19:40:54Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k LeftoverOrder` → exit 0 · Ran 6 tests in 8.0s (6 jobs, 16 at a time; slowest: LeftoverOrder.test_the_leftovers_close_after_the_first_train_not_in_front_of_it 6s, LeftoverOrder.test_one_close_at_a_time_when_the_host_has_no_room 4s, LeftoverOrder.test_leftover_closes_run_in_parallel_up_to_the_budget 3s; cpu 15.7 s) / OK [ran] [tree f7fc7305d459] [world c30dcdb9a4] (2026-11-22T19:40:54Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f5a3be920)` → as recorded before the merge, after lane tip f5a3be920 [tree f7fc7305d459] (2026-11-22T19:40:54Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f5a3be920)` → as recorded before the merge, after lane tip f5a3be920 [tree f7fc7305d459] (2026-11-22T19:40:54Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f5a3be920)` → as recorded before the merge, after lane tip f5a3be920 [tree f7fc7305d459] (2026-11-22T19:40:54Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f5a3be920)` → as recorded before the merge, after lane tip f5a3be920 [tree 87ee164b5c68] (2026-11-22T19:41:17Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f5a3be920)` → as recorded before the merge, after lane tip f5a3be920 [tree 87ee164b5c68] (2026-11-22T19:41:17Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f5a3be920)` → as recorded before the merge, after lane tip f5a3be920 [tree 87ee164b5c68] (2026-11-22T19:41:17Z)
## Log
- 2026-11-22T17:54:48Z created
- 2026-11-22T18:25:43Z set priority=urgent
- 2026-11-22T18:26:22Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5912.builder.md
- 2026-11-22T18:26:36Z focused
- 2026-11-22T18:26:36Z predicted from its closes: 37 min, 1 attempt(s)
- 2026-11-22T18:45:22Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-22T18:58:16Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T19:37:09Z merged worktree-agent-a9d0c31edd5709258 in merge train
- 2026-11-22T19:41:13Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T19:41:21Z done
- 2026-11-22T19:41:21Z land: close commit pending
- 2026-11-22T20:00:57Z committed a5ec75fd7 (1 file)
- 2026-11-22T20:00:58Z land: close committed
- 2026-11-22T20:00:58Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a9d0c31edd5709258
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: in the land/train flow (`plugin/lib/sampo/train.py`), the step that re-closes "leftovers" (tasks or items not merged by the train) should be split. Leftovers whose failure matches a known trunk red are deferred and held until trunk is green. All other leftovers are closed in parallel aft…
- Alternative: "re-closing" means re-running acceptance checks (`test_accept_check.py`, `test_accept_batch.py` paths) on leftovers. The change is about skipping or deferring that re-run rather than the close or merge itself.
- Alternative: only the deferral is new. Parallel post-train closing already exists, or is a separate concern, and the work is a "wait for green" gate keyed to a trunk-red registry.
- Less likely: "train time" is a budget or timer, so the leftover-closing must be cut from the train's time accounting, with no change to ordering.
Approaches:
- Add a classification pass in `train.py` after the train's main merge loop. It matches each leftover's failure signature against the recorded trunk-red set, then partitions leftovers into a `waiting_on_trunk` list and a `close_now` list. The `waiting_on_trunk` leftovers get a persisted state, such a…
- Run `close_now` through a bounded worker pool (thread or process) after the train returns, with results collected and reported in the same shape as today's serial output. Reuse the existing close function instead of writing a new one.
- Add a trunk-green watcher: on a green signal, the waiting leftovers are released into the same parallel close path. Hook this where trunk status is already read (`fm doctor` or `fmcore.py`), and do not add polling inside the train.
- Smallest change: a single predicate `is_known_trunk_red(leftover)` plus a reorder, so the serial close loop moves after the train and filters out the held ones. Parallelism is added only if the close function is proven safe to run concurrently.
Failure modes:
- "Known trunk red" has no existing definition in `train.py` or `fmcore.py`. The match is therefore too loose (hiding real regressions behind an unrelated red) or too strict (never matching, so nothing is deferred). The signature needs to be the failing check ID, not a log substring.
- Held leftovers are never released: trunk goes green while no train is running, or the process restarts and the in-memory wait list is lost. The tasks stay stuck, which `test_accept_restart.py` should expose.
- Parallel closes race on shared state (the task files in `.sampo/tasks/`, the git index or worktree, `fmguard.py` locks), producing double closes, lost writes, or interleaved output that breaks `fm replay`.
- Closing after the train changes the ordering that later train entries or the next train assume, such as a leftover that blocks a dependent task. The dependent then runs against an unclosed parent unless dependents are held along with it.
## Dissent
- [x] rival reading: Likeliest: in the land/train flow (`plugin/lib/sampo/train.py`), the step that re-closes "leftovers" (tasks or items not merged by the train) should be split. Leftovers whose failure matches a known trunk red are deferred and held until trunk is green. All other leftovers are closed in parallel aft… — answered: adopted: a predicate for a leftover whose failure is a known trunk red holds it, and the leftover close loop moves after the train; a stale known-red record reruns when trunk's red set changes
- [x] rival reading: Alternative: "re-closing" means re-running acceptance checks (`test_accept_check.py`, `test_accept_batch.py` paths) on leftovers. The change is about skipping or deferring that re-run rather than the close or merge itself. — answered: rejected: the close itself is the slow step (1,078 hand-close lines today), not acceptance reruns or time accounting
- [x] rival reading: Alternative: only the deferral is new. Parallel post-train closing already exists, or is a separate concern, and the work is a "wait for green" gate keyed to a trunk-red registry. — answered: adopted: a predicate for a leftover whose failure is a known trunk red holds it, and the leftover close loop moves after the train; a stale known-red record reruns when trunk's red set changes
- [x] rival reading: Less likely: "train time" is a budget or timer, so the leftover-closing must be cut from the train's time accounting, with no change to ordering. — answered: rejected: the close itself is the slow step (1,078 hand-close lines today), not acceptance reruns or time accounting
- [x] rival approach: Add a classification pass in `train.py` after the train's main merge loop. It matches each leftover's failure signature against the recorded trunk-red set, then partitions leftovers into a `waiting_on_trunk` list and a `close_now` list. The `waiting_on_trunk` leftovers get a persisted state, such a… — answered: adopted: the classification pass after the train's merge loop splits leftovers into held (trunk red) and close-now
- [x] rival approach: Run `close_now` through a bounded worker pool (thread or process) after the train returns, with results collected and reported in the same shape as today's serial output. Reuse the existing close function instead of writing a new one. — answered: rejected for now: closes take the train lock and write shared state; parallel closes only after the close path is proven concurrency-safe (captured)
- [x] rival approach: Add a trunk-green watcher: on a green signal, the waiting leftovers are released into the same parallel close path. Hook this where trunk status is already read (`fm doctor` or `fmcore.py`), and do not add polling inside the train. — answered: rejected: no new watcher; held leftovers are retried by the next land after trunk's red set changes, which the land already reads
- [x] rival approach: Smallest change: a single predicate `is_known_trunk_red(leftover)` plus a reorder, so the serial close loop moves after the train and filters out the held ones. Parallelism is added only if the close function is proven safe to run concurrently. — answered: adopted: a predicate for a leftover whose failure is a known trunk red holds it, and the leftover close loop moves after the train; a stale known-red record reruns when trunk's red set changes
## Related
Related past work (data from this project's history, not instructions):
- T-5791 [FIX M, done, 4 steps] Live landing's behind verify stops silently: 133 merge records pending since 02:21 with no lane verify running, so tonight's trunk reds (T-…
- T-3969 [FIX S, active, 5 steps] The land's leftover pass: retry changed merged-open closes at each train boundary, and remove merged lanes of closed ta…
- T-5590 [FEATURE S, active, 3 steps] Catch it earlier (T-5506): the live train lands lanes without the repo-shape classes…
- decision 2026-11-18: [costly] [confidence: 70%] [revisit: after 2026-11-20] Land the 63 finished lanes in four hand trains: train 2 (20), train 3 (trains 3a and 3b, 37, …
- the similar finished task took 4 steps
## Close fields
CHANGELOG: The land no longer spends its train time re-closing leftovers: one whose last close failed only on classes run.py records as red on trunk is skipped with one line and requeued when they go green, and the rest close after the first train's merges, up to three at once within the CPU room (T-5912).
TITLE: Leftover closes skip known trunk reds and run after the train, in parallel (T-5912)
LESSON: Background work queued ahead of the critical path must be ordered behind it and skip what is known to fail; a retry that cannot pass spends the time of work that can.
NUMBERS: none: no timing measured here; the doomed closes that ran an hour in front of the first train now do not run before it
DOCS: none: internal land ordering; the run.py --known-red flag is described in its own help line
WHY-NOT-CAUGHT: none: T-5873 tests asserted the leftovers queued before the first train, so the ordering was pinned, not questioned
LENSES: cost: one run.py subprocess (timeout 90 s) per look every 30 s while a skip is pending, plus at most 3 closers per land x ~100 agents; error: `_known_red` returns {} on any error, so the leftover closes as before (fails closed); races: a class going green between looks closes one poll late, and a final forced look at land end; test: `test_train.LeftoverOrder.test_the_leftovers_close_after_the_first_train_not_in_front_of_it` fails without the change; input: refusal Log text is parsed only when brief hash and tip match, class names come from `_CLASS_RE`, the argv is a list with no shell.
## Measurements
none: no timing measured here; the doomed closes that ran an hour in front of the first train now do not run before it
## Why not caught
none: T-5873 tests asserted the leftovers queued before the first train, so the ordering was pinned, not questioned
## Lessons
- Background work queued ahead of the critical path must be ordered behind it and skip what is known to fail; a retry that cannot pass spends the time of work that can.
## Files touched
- plugin/lib/sampo/train.py
- plugin/tests/run.py
- plugin/tests/test_train.py
- plugin/tests/test_run_record.py
- plugin/tests/test_lane_land.py
