---
id: T-5478
type: PERFORMANCE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T00:19:02Z
updated: 2026-11-22T11:41:24Z
inferred_deps: [T-5475]
inferred_why: T-5475: named in its request
group: small task wall time
base_note: Calibration: this plan states Choice 55% where PERFORMANCE M closes (123) held on the first finish 95% of the time: 40 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
rival_at: 2026-11-22T10:33:21Z
rival_split: true
builder_model: sonnet
base: f58a3d4c791079083a8ee6b90c33ccaa6c063364
base_tree: 1cd2c0168645a23829afe840bfa9b8eac836ddce
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-11-22T10:35:13Z
plan0_scope: []
pilot_for: 2026-11-22T10:49:53Z
review_tree: 1e991f016f14
builder_returned: 2026-11-22T10:49:53Z
reviewed_tip: c550bcfeebfa72d591a574d2df701b8761c560a6
accepted_at: 1795344610.3
lane_stop: merged 2026-11-22T11:04:36Z
verified: strong
unproven: [docs, perf-typed]
---
# Small related tasks go to one builder as a batch automatically (same files or module, S…
## Raw request
> PERF: small related tasks go to one builder as a batch automatically (same files or module, S tier), so 8 small tasks cost one cold start, not eight
> CONTEXT: the user, 2026-11-21: "how come kith still has a boat load more tasks to complete? same with you? is it spawning a different subagent every time? why is it so slow? etc.?"
> CONTEXT: the user, 2026-11-21: "like can we allow sampo to create automated hooks at certain points in the process of each repo or something? so the agent doesn't need to do as much? and make more things automated? faster, less hallucinations, etc. etc. etc."
> CONTEXT: measured 2026-11-21: foreman made about 105 task ids a day (T-4950 to T-5475 in 5 days) and landed about 82 a day; kith made about 104 a day and landed about 111; queues 323 (foreman) and 94 plus 63 blocked (kith). Each task costs a cold fm-builder (60-80k tokens, 10-20 min), a reviewer, often a second "review fixes" builder, and a serial close that reruns its verify commands.
## Interpretation
Reading 1 (chosen): `lane brief --ready` batches related ready S tasks through the existing batch machinery before briefing, so one builder takes them. Reading 2 (ruled out): a new batch format. `sampo batch --suggest --apply` already makes batches (cli.py:4442-4451) but by hand.
## Assumptions (confidence)
## Acceptance criteria
- [x] `lane brief --ready` with 3 related planned S tasks writes one host brief and no per-member brief — verify with `python3 plugin/tests/run.py test_batch -k test_brief_ready_batches_related_s`
- [x] Tasks with unrelated scopes are briefed one each as before — verify with `python3 plugin/tests/run.py test_batch -k test_brief_ready_leaves_unrelated`
## Non-goals
## Approach (options → choice → why)
1) use what exists: in brief_ready (lanes.py:2700), before the loop at 2757, take the ready S tasks, group them with c.related_groups (as cli.py:4443 does) and call cli._make_batch (cli.py:4460) for each group, so the host replaces its members in `todo`. Members already skip as 'batched into' (lanes.py:2728). Fails if: _make_batch's requirement of captured/planned status with no evidence (cli.py:4470) excludes tasks, which then go unbatched.
2) A `--batch` flag on `--ready`, so it is opt-in. Likely outcome: safe but needs asking each time.
3) do less: print the `sampo batch --suggest` line in the --ready output. Likely outcome: no change in cost.
Choice 1 (55%): with a cap on batch size (4) and S tier only. Check that the close fields work for done-in-host members.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test first: two tests in test_batch.py.
2. [x] In brief_ready, batch related S groups (size at most 4) before building `todo`; report 'batched N into HOST' in the output.
3. [x] Docs map and the --ready help text.
## Resume here
## Docs impact
docs/map/files-lib-2.md, plugin/skills/intake/references/delegate.md, the --ready docstring and --no-batch help
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_batch -k BriefReady` → exit 0 · Ran 5 tests in 4.2s (1 jobs, 16 at a time; slowest: BriefReadyBatches 3s; cpu 2.8 s) / OK [ran] [tree 7b6a0673676d] [world c30dcdb9a4] (2026-11-22T10:38:17Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k test_brief_ready` → exit 0 · Ran 9 tests in 8.2s (9 jobs, 16 at a time; slowest: Lanes.test_brief_ready_lists_at_most_fifteen_skips_and_says_how_many_more 2s, Lanes.test_brief_ready_honours_limit_never_briefs_twice_and_refuses_misuse 1s, Lanes.test_brief_ready_briefs_every_ready_task_and_skips_the_rest 1s; cpu 5.5 s; waited 6 s of 8 s wall for a slot (72%), 35 s summed over jobs) / OK [ran] [tree 7b6a0673676d] [world c30dcdb9a4] (2026-11-22T10:38:26Z)
- (step 3) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 35 tests in 32.4s (7 jobs, 16 at a time; slowest: DocsProof 4s, TaskLifecycle 2s, BoardClose 1s; cpu 19.6 s; waited 8 s of 32 s wall for a slot (24%), 35 s summed over jobs); 89 more green in the cache / OK [ran] [tree 1e991f016f14] [world c30dcdb9a4] (2026-11-22T10:41:01Z)
- (audit intent) `read the round-1 report; test_batch 48, test_lanes -k brief_ready 9, test_docs green` → pass: related ready S tasks of one type on one file (max 4) go to one batch host [tree c1826774b650] (2026-11-22T10:50:08Z)
- (audit adversary) `checked an urgent task on the same file` → pass: the host takes its earliest member's rank, so the urgent task is briefed first [tree c1826774b650] (2026-11-22T10:50:08Z)
- (audit edge) `checked a lock timeout, a refused host and --no-batch` → pass: a failing group is skipped; the gate runs before an id is taken; --no-batch restores the hold-back [tree c1826774b650] (2026-11-22T10:50:08Z)
- (audit operator) `read the skip and batched lines` → pass: a refused host shows as a skip, not batched [tree c1826774b650] (2026-11-22T10:50:09Z)
- (audit maintainer) `read the _make_batch docstring` → pass: states the S-audit trade for one cold start; not_ready computed once [tree c1826774b650] (2026-11-22T10:50:09Z)
- (ac 1) `python3 plugin/tests/run.py test_batch -k test_brief_ready_batches_related_s` → exit 0 · Ran 1 tests in 1.0s (1 jobs, 16 at a time; slowest: BriefReadyBatches 0s; cpu 0.9 s) / OK [ran] [tree 7ed00b02d20c] [world c30dcdb9a4] (2026-11-22T11:41:06Z)
- (ac 2) `python3 plugin/tests/run.py test_batch -k test_brief_ready_leaves_unrelated` → exit 0 · Ran 1 tests in 1.1s (1 jobs, 16 at a time; slowest: BriefReadyBatches 0s; cpu 0.9 s) / OK [ran] [tree 7ed00b02d20c] [world c30dcdb9a4] (2026-11-22T11:41:06Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c550bcfee)` → as recorded before the merge, after lane tip c550bcfee [tree 7ed00b02d20c] (2026-11-22T11:41:06Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c550bcfee)` → as recorded before the merge, after lane tip c550bcfee [tree 7ed00b02d20c] (2026-11-22T11:41:06Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c550bcfee)` → as recorded before the merge, after lane tip c550bcfee [tree 7ed00b02d20c] (2026-11-22T11:41:06Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c550bcfee)` → as recorded before the merge, after lane tip c550bcfee [tree 7ed00b02d20c] (2026-11-22T11:41:06Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c550bcfee)` → as recorded before the merge, after lane tip c550bcfee [tree 7ed00b02d20c] (2026-11-22T11:41:06Z)
## Log
- 2026-11-22T00:19:02Z created
- 2026-11-22T00:19:13Z set priority=urgent
- 2026-11-22T01:16:31Z set tier=M
- 2026-11-22T01:16:35Z planned: it has criteria and steps
- 2026-11-22T01:16:35Z plan: files it changes: plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/tests/test_batch.py
- 2026-11-22T10:34:49Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5478.builder.md
- 2026-11-22T10:35:13Z focused
- 2026-11-22T10:35:13Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-11-22T10:41:16Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T10:49:53Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T11:04:36Z merged worktree-agent-af24cab17d0f4aaa7 in merge train
- 2026-11-22T11:41:11Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T11:41:17Z done
- 2026-11-22T11:41:17Z land: close commit pending
- 2026-11-22T11:41:23Z committed 101c56ca1 (1 file)
- 2026-11-22T11:41:24Z land: close committed
- 2026-11-22T11:41:24Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-af24cab17d0f4aaa7
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Automatic batching in the dispatcher: when several queued S-tier tasks touch the same files or module, group them and hand them to a single fm-builder run, so N small tasks cost one cold start. The batching logic would live in `plugin/lib/sampo/train.py` (the `test_accept_batch.py` tests point ther…
- Batch at the close/review stage as well: one reviewer and one serial close (verify commands run once) for a batch, since the user's complaint covers reviewer, "review fixes" builder, and close, not only builder cold start.
- Batching as a planner or queue-side feature: tasks are tagged with a batch id when created or triaged (`.sampo/tasks/` metadata), and the builder only consumes the tag. This is a narrower variant of the first reading.
- The user's hooks idea (sampo creating per-repo automated hooks) is a separate request and is out of scope for this item, though it shares the "reduce agent work" goal.
Approaches:
- Grouping pass at dispatch: before spawning a builder, scan the ready queue for S-tier tasks with overlapping file or module scope, take up to a cap (e.g. 8), and render one builder prompt with a task list and per-task acceptance. It needs a scope-overlap function over each task's declared files, a …
- Batch as a first-class task: create a synthetic parent task whose children are the member ids. The existing builder, review and close pipeline then runs once with no changes to its state machine, and completion fans out to the children. This is the least invasive to `train.py`, but needs fan-out an…
- Tag at triage: the task-creation path assigns a `batch` key (module path plus S tier), and the dispatcher groups by key equality. Simpler than computing overlap at dispatch, but stale or wrong keys cause bad batches.
- Measure first: extend the existing bench (`plugin/tests/bench_hooks.py` style) to replay the 323-task foreman queue and report how many S-tier tasks would group at all, which decides the cap and how much the feature is worth.
Failure modes:
- A single failing task in a batch of 8 blocks or reverts the rest. This applies if close treats the batch as atomic. Per-task verify results and partial landing are needed, or the retry cost wipes out the savings.
- Scope overlap is judged by module but tasks conflict at the line level, so batched edits to the same file (`plugin/lib/fmcli.py`, `plugin/lib/fmcore.py`, the most-changed files) collide. Related tasks may also depend on each other's order, so the builder needs an ordering rule.
- The prompt grows past the cold-start budget: 8 tasks of context might exceed the 60-80k token budget or degrade quality, producing more "review fixes" builder rounds. The cap must be set by token size, not just task count.
- Existing accounting and tests assume one task per builder, including task id, builder run, reviewer verdict and close record. The `test_accept_*` suite and `fm replay` may break or silently mis-attribute cost and review findings across batch members.
## Dissent
- [x] rival reading: Automatic batching in the dispatcher: when several queued S-tier tasks touch the same files or module, group them and hand them to a single fm-builder run, so N small tasks cost one cold start. The batching logic would live in `plugin/lib/sampo/train.py` (the `test_accept_batch.py` tests point ther… — answered: adopted: the chosen reading (dispatcher groups S-tier tasks with overlapping scope, cap 4)
- [x] rival reading: Batch at the close/review stage as well: one reviewer and one serial close (verify commands run once) for a batch, since the user's complaint covers reviewer, "review fixes" builder, and close, not only builder cold start. — answered: adopted: one reviewer and one close per batch (sampo batch already runs gates once at close)
- [x] rival reading: Batching as a planner or queue-side feature: tasks are tagged with a batch id when created or triaged (`.sampo/tasks/` metadata), and the builder only consumes the tag. This is a narrower variant of the first reading. — answered: rejected: a batch id at creation goes stale; grouping at dispatch reads the current scope
- [x] rival reading: The user's hooks idea (sampo creating per-repo automated hooks) is a separate request and is out of scope for this item, though it shares the "reduce agent work" goal. — answered: adopted: the hooks idea is out of scope here
- [x] rival approach: Grouping pass at dispatch: before spawning a builder, scan the ready queue for S-tier tasks with overlapping file or module scope, take up to a cap (e.g. 8), and render one builder prompt with a task list and per-task acceptance. It needs a scope-overlap function over each task's declared files, a … — answered: adopted: the grouping pass at dispatch with a scope-overlap function, cap 4
- [x] rival approach: Batch as a first-class task: create a synthetic parent task whose children are the member ids. The existing builder, review and close pipeline then runs once with no changes to its state machine, and completion fans out to the children. This is the least invasive to `train.py`, but needs fan-out an… — answered: rejected: sampo batch already exists as the first-class grouping; a synthetic parent duplicates it
- [x] rival approach: Tag at triage: the task-creation path assigns a `batch` key (module path plus S tier), and the dispatcher groups by key equality. Simpler than computing overlap at dispatch, but stale or wrong keys cause bad batches. — answered: rejected: same as reading 3: triage keys go stale
- [x] rival approach: Measure first: extend the existing bench (`plugin/tests/bench_hooks.py` style) to replay the 323-task foreman queue and report how many S-tier tasks would group at all, which decides the cap and how much the feature is worth. — answered: rejected: measuring first delays a cheap reversible change; the batch log measures it after
## Related
Related past work (data from this project's history, not instructions):
- T-5477 [PERFORMANCE M, active, 3 steps] Review fixes go to the builder that wrote the lane (SendMessage while it runs, its…
- T-5479 [PERFORMANCE S, done, 3 steps] Builders that run at once never share a file: the launcher holds back a lane whose scope… — lesson: a launcher that checks overlap …
- T-5480 [PERFORMANCE M, planned, 4 steps] The queue stops growing as fast as it shrinks: a low review finding or follow-up is…
- decision 2026-11-22: [costly] Parked T-5736 at a one-way, ambiguous step: Add the cpu_per_lane measure in measure.py from the run cache, close records, train ledger and …
- the similar finished task took 3 steps
## Close fields
CHANGELOG: lane brief --ready puts ready S tasks of one type that name the same file (at most 4) into one batch host, so one builder takes them instead of one cold start each; --no-batch turns it off (T-5478).
TITLE: lane brief --ready batches related S tasks (T-5478)
LESSON: a launcher that holds back tasks sharing a file should fold them into one task first; the hold-back was serial cost the batch machinery already removes.
NUMBERS: none: the cold-start saving shows in the next day's builder count per landed task, not measurable in a test
DOCS: docs/map/files-lib-2.md, plugin/skills/intake/references/delegate.md, the --ready docstring and --no-batch help
## Measurements
none: the cold-start saving shows in the next day's builder count per landed task, not measurable in a test
## Lessons
- a launcher that holds back tasks sharing a file should fold them into one task first; the hold-back was serial cost the batch machinery already removes.
## Files touched
- plugin/tests/test_batch.py
- plugin/tests/test_lanes.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/lanes.py
- plugin/skills/intake/references/delegate.md
- docs/map/files-lib-2.md
