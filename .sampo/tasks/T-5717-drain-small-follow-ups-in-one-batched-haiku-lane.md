---
id: T-5717
type: PERFORMANCE
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/triggers.py, plugin/lib/sampo/cli.py, plugin/tests/test_followup_lane.py]
depends_on: [T-5713]
source: self
created: 2026-11-22T06:36:37Z
updated: 2026-11-22T19:16:57Z
rival_at: 2026-11-22T06:37:19Z
rival_split: true
builder_model: haiku
base: b522e91d67e8397b16b0fc42ca5d9733626781d5
base_tree: 7c86cbe986dfcce436fc9aaa4803a4527edc3448
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-11-22T08:35:50Z
plan0_scope: [plugin/lib/sampo/triggers.py, plugin/lib/sampo/cli.py, plugin/tests/test_followup_lane.py]
pilot_for: 2026-11-22T11:18:29Z
review_tree: 1f7b68f10097
reviewed_tip: 4d13a72ca06da80d941c858ab5dfcb7bc4295048
accepted_at: 1795346329.5
builder_returned: 2026-11-22T11:18:29Z
lane_stop: merged 2026-11-22T19:08:26Z
lane_stop_tip: 9eb88f2365978452844993e71996efd816198a1d
ptier: risky
ptier_why: sensitive: plugin/tests/test_sessions.py
verified: strong
unproven: [docs, perf-typed]
---
# Drain small follow-ups in one batched haiku lane
## Raw request
T-5704 part e: follow-up lists (T-5107 holds three) drained in one batched lane. A drain function in triggers.py files each open follow-up as today, scores each with the process tier from the paths its text names, and makes ONE batch host of the small ones (at most 6) with the existing batch maker: tier S, harness plan drain, one criterion with a verify command, launched with sampo lane brief HOST --model haiku. Larger ones are filed alone. Called from the land settle and from sampo task follow ID --drain (a flag, no new verb).
## Interpretation
Reading 1 (chosen): the follow-ups left on a closed task (T-5107 holds three) that are small by the score are drained into one batch host that one haiku builder works, with one plan, one gate run and one commit; the rest are filed as tasks of their own as today. Reading 2: every follow-up gets its own captured task and its own lane (today's settle_follow_ups, triggers.py:1031). Ruled out: that is the cost the user named, each tiny follow-up paying a full lane.
## Assumptions (confidence)
## Acceptance criteria
- [x] A task with three follow-ups (two naming test or doc paths, one naming lib code) drains into one batch host of the two small ones (tier S, harness plan, one criterion with a verify command, no plan gaps) and files the third alone; every line is marked captured; a second drain makes nothing new; the lock path holds when the land settle calls it — verify with `python3 plugin/tests/run.py test_followup_lane`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: add triggers.drain_follow_ups(p, host) and call it from settle_follow_ups (triggers.py:1031, called at train.py:3075 when a land closes a task) and from sampo task follow ID --drain (a flag on the existing verb, triggers.py:988; no new verb). It files each open follow-up with _take (triggers.py:963) as today, scores each through c.process_tier with the paths named in its text (triggers.named_paths, triggers.py:336), and makes ONE batch host of the small ones (trivial or small, at most 6) with cli._make_batch (cli.py:4490), which already writes the two readings, a criterion and a step per member, and hands members back if the host is dropped (_settle_batch, cli.py:4541). The host is tier S, takes harness_plan=drain (the existing own-plan marker: plan_gaps skips the readings and options for it, core.py:6468), and gets one criterion with a verify command ("the tests linked to the change pass :: sampo check --affected") because a builder brief refuses a host with none (lanes.py:3176). Its brief is launched with sampo lane brief HOST --model haiku (lanes.py:3336). A follow-up that scores normal or risky, or whose text names no path, is filed alone; the drain only prints the launch line and never starts an agent. Fails if: settle_follow_ups' caller holds c.lock(p.dir) (triggers.py:1034) and _make_batch takes it again (cli.py:4494); the child confirms the lock is reentrant, or runs the batch after the lock is released, and tests that path.
2) Drain at capture time: batch follow-ups when the fold first writes them (triggers.py:547). Fails if: the parent is still open then and its close gate (triggers.follow_gaps, triggers.py:912) points at those follow-ups, so a host that closes members behind its back leaves the parent unsettled; settle time, with the parent merged, is the safe point.
3) Do less: only print the batch command (sampo batch --suggest, cli.py:4466) at close and leave the drain to a person. Fails if: nobody runs it, the follow-ups pile up (T-5107 has three), and the lane count stays one per follow-up.
Choice 1 (78%): it reuses the batch host, the harness plan marker and the follow-up settle path; the lock ordering is the one open risk and has its own test.
## Risks and rollback
Blast radius (sampo graph blast): co-changes docs/map/files-lib-4.md, plugin/lib/sampo/train.py, plugin/lib/sampo/core.py, MASTER.md, plugin/lib/sampo/lanes.py; past FIXes T-3707, T-4007, T-4015, T-4026, T-4075.
## Execution prompt
## Steps
1. [x] Write plugin/tests/test_followup_lane.py first: a task with three follow-ups, two naming test or doc paths and one naming lib code; expect one host of the two small ones with the harness plan marker and a verify command, the third filed alone, the marks, an idempotent second drain, and the call from the land settle; run it red
2. [x] Add a drain function in triggers.py using _take (triggers.py:963), named_paths (triggers.py:336), the process tier and _make_batch (cli.py:4490); set the host to tier S with harness_plan drain and one criterion 'the tests linked to the change pass :: sampo check --affected'; confirm the lock is reentrant, or run the batch once the lock is free
3. [x] Call it from settle_follow_ups (triggers.py:1031) and add the flag --drain to sampo task follow (triggers.py:988, the follow sub-parser in cli.py); print the sampo lane brief HOST --model haiku line; run the test green then sampo check --affected
## Resume here
<!-- auto -->
- 2026-11-22T08:56:12Z step 1/3: Write plugin/tests/test_followup_lane.py first: a task with three follow-ups, two naming test or doc paths and one naming lib code; expect one host of the two small ones with the harness plan marker and a verify command, the third filed alone, the marks, an idempotent second drain, and the call from the land settle; run it red
- git: worktree-agent-acb2645cd697d9e64; 0 uncommitted
- touched since last checkpoint: plugin/lib/sampo/triggers.py, plugin/tests/test_followup_lane.py, docs/map/files-lib-6.md
## Docs impact
docs/map/files-lib-6.md (the follow-up drain bullet)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_followup_lane 2>&1 | tail -15` → ✗ exit 1 · Ran 10 tests in 24.4s (3 jobs, 16 at a time; slowest: LandDrain 6s, Batching 1s, Callers 1s; cpu 10.8 s; waited 6 s of 24 s wall for a slot (26%), 8 s summed over jobs) / FAILED (3 classes: test_followup_lane.Batching, test_followup_lane.Callers, test_followup_lane.LandDrain) [ran] [tree f0b9e1ef8eee] [world c30dcdb9a4] (2026-11-22T08:38:55Z)
- (step 1) `python3 plugin/tests/run.py test_followup_lane` → ✗ exit 1 · Ran 10 tests in 47.3s (3 jobs, 16 at a time; slowest: LandDrain 4s, Batching 2s, Callers 1s; cpu 7.5 s; waited 30 s of 47 s wall for a slot (64%), 53 s summed over jobs) / FAILED (3 classes: test_followup_lane.Batching, test_followup_lane.Callers, test_followup_lane.LandDrain) [ran] [tree f0b9e1ef8eee] [world c30dcdb9a4] (2026-11-22T08:39:46Z)
- (ac 1) `python3 plugin/tests/run.py test_followup_lane 2>&1 | grep -v "^sampo lane land" | tail -40` → ✗ exit 1 · Ran 10 tests in 28.9s (3 jobs, 16 at a time; slowest: LandDrain 5s, Batching 1s, Callers 1s; cpu 18.1 s; waited 5 s of 29 s wall for a slot (18%), 6 s summed over jobs) / FAILED (1 classes: test_followup_lane.Batching) [ran] [tree bc9f19e0f081] [world c30dcdb9a4] (2026-11-22T08:41:11Z)
- (step 2) `python3 plugin/tests/run.py test_followup_lane test_batch test_land_settle test_discovered_fold` → exit 0 · Ran 94 tests in 150.5s (33 jobs, 16 at a time; slowest: Fold 9s, LandDrain 9s, SettleSteps 8s; cpu 51.3 s; waited 130 s of 151 s wall for a slot (86%), 654 s summed over jobs) / OK [ran] [tree eb3d08b096c4] [world c30dcdb9a4] (2026-11-22T08:43:53Z)
- (ac 1) `python3 plugin/tests/run.py test_followup_lane` → exit 0 · Ran 1 tests in 25.2s (1 jobs, 16 at a time; slowest: LandDrain 6s; cpu 16.3 s); 9 more green in the cache / OK [ran] [tree eb3d08b096c4] [world c30dcdb9a4] (2026-11-22T08:44:27Z)
- (step 3) `python3 plugin/tests/run.py test_followup_lane` → exit 0 · Ran 0 tests in 13.1s (0 jobs, 16 at a time; slowest: ; cpu 10.2 s); 10 more green in the cache / OK [ran] [tree eb3d08b096c4] [world c30dcdb9a4] (2026-11-22T08:44:41Z)
- (ac 1) `python3 plugin/tests/run.py test_followup_lane 2>&1 | grep -v "^sampo lane land\|^run.py" | tail -40` → exit 0 · Ran 13 tests in 34.2s (3 jobs, 16 at a time; slowest: LandDrain 8s, Batching 2s, Callers 1s; cpu 18.5 s; waited 8 s of 34 s wall for a slot (25%), 10 s summed over jobs) / OK [ran] [tree d177efdbf13d] [world c30dcdb9a4] (2026-11-22T08:53:57Z)
- (step 3) `python3 plugin/tests/run.py test_followup_lane test_discovered_fold test_batch` → exit 0 · Ran 86 tests in 92.9s (73 jobs, 16 at a time; slowest: LandDrain 6s, Sub 4s, Batching 3s; cpu 48.1 s; waited 67 s of 93 s wall for a slot (72%), 608 s summed over jobs); 7 more green in the cache / OK [ran] [tree 08b9fe402c10] [world c30dcdb9a4] (2026-11-22T08:55:53Z)
- (ac 1) `python3 plugin/tests/run.py test_followup_lane test_batch` → exit 0 · Ran 48 tests in 49.9s (33 jobs, 16 at a time; slowest: LandDrain 7s, Sub 3s, Related 2s; cpu 35.9 s; waited 30 s of 50 s wall for a slot (60%), 296 s summed over jobs); 4 more green in the cache / OK [ran] [tree 46922c919c86] [world c30dcdb9a4] (2026-11-22T08:58:06Z)
- (audit intent) `round-2 lead read of 9eb88f236 against the round-1 findings` → closed task's follow-ups drained in one pass; small ones batched under one haiku host keeping each member's own criterion [tree 46922c919c86] (2026-11-22T08:58:28Z)
- (audit adversary) `read drain_follow_ups failure path and the host gate` → an unmet member criterion keeps the host open (refusal names the member); a failure after batching rolls back and never raises from the land settle [tree 46922c919c86] (2026-11-22T08:58:29Z)
- (audit edge) `builder ran test_followup_lane test_batch (48 OK + 4 cached)` → second drain makes nothing new; at most 6 members per host [tree 46922c919c86] (2026-11-22T08:58:29Z)
- (audit operator) `gate hint read` → follow_gaps names --drain beside --done/--capture/--drop; rollback logs no batch (why) [tree 46922c919c86] (2026-11-22T08:58:29Z)
- (audit maintainer) `diff read: source-grep test and unused locked arg removed` → LandDrain runs a real land for the lock path; _undo_batch best-effort is the known residual [tree 46922c919c86] (2026-11-22T08:58:29Z)
- (ac 1) `python3 plugin/tests/run.py test_followup_lane test_batch test_left_out test_docs` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 66 s [ran] [tree 3c3ca972021e] [world c30dcdb9a4] (2026-11-22T11:14:40Z)
- (audit intent) `read the merge resolution and the report; test_followup_lane, test_batch 177 green` → pass: small follow-ups drain into one haiku batch host, each member's criterion kept [tree 3c3ca972021e] (2026-11-22T11:18:47Z)
- (audit adversary) `checked _make_batch callers after the merge` → pass: lanes.py passes tier/gate by keyword, triggers.py held=True by keyword; signature keeps all three [tree 3c3ca972021e] (2026-11-22T11:18:47Z)
- (audit edge) `checked held with gate` → pass: untested combination but held only swaps the lock for a nullcontext; gate unchanged [tree 3c3ca972021e] (2026-11-22T11:18:47Z)
- (audit operator) `ran test_left_out and test_docs after the merge` → pass: both green; LandDrain real-land test green [tree 3c3ca972021e] (2026-11-22T11:18:48Z)
- (audit maintainer) `read the merged docstring` → pass: one docstring for tier, gate and held; redundant local import dropped [tree 3c3ca972021e] (2026-11-22T11:18:48Z)
- (ac 1) `python3 plugin/tests/run.py test_followup_lane` → exit 0 · Ran 13 tests in 11.2s (3 jobs, 16 at a time; slowest: LandDrain 2s, Batching 1s, Callers 0s; cpu 9.4 s) / OK [ran] [tree 7c2ec041c8cc] [world c30dcdb9a4] (2026-11-22T19:09:12Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4d13a72ca)` → as recorded before the merge, after lane tip 4d13a72ca [tree 7c2ec041c8cc] (2026-11-22T19:09:12Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4d13a72ca)` → as recorded before the merge, after lane tip 4d13a72ca [tree 7c2ec041c8cc] (2026-11-22T19:09:12Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4d13a72ca)` → as recorded before the merge, after lane tip 4d13a72ca [tree 7c2ec041c8cc] (2026-11-22T19:09:12Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4d13a72ca)` → as recorded before the merge, after lane tip 4d13a72ca [tree 7c2ec041c8cc] (2026-11-22T19:09:12Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4d13a72ca)` → as recorded before the merge, after lane tip 4d13a72ca [tree 7c2ec041c8cc] (2026-11-22T19:09:12Z)
## Log
- 2026-11-22T06:36:37Z created
- 2026-11-22T06:36:47Z set priority=urgent
- 2026-11-22T06:37:04Z step 2 text: Add a drain function in triggers.py using _take (triggers.py:963), named_paths (triggers.py:336), the process tier and _make_batch (cli.py:4490); set the host to tier S with harness_plan drain and one criterion 'the tests linked to the change pass :: sampo check --affected'; confirm the lock is reentrant or batch after it is released → Add a drain function in triggers.py using _take (triggers.py:963), named_paths (triggers.py:336), the process tier and _make_batch (cli.py:4490); set the host to tier S with harness_plan drain and one criterion 'the tests linked to the change pass :: sampo check --affected'; confirm the lock is reentrant, or run the batch once the lock is free
- 2026-11-22T06:42:51Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5717.builder.md
- 2026-11-22T08:35:50Z focused
- 2026-11-22T08:35:50Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-11-22T08:48:11Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T08:58:19Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T11:18:30Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T11:27:46Z land: parked: conflicts with foreman/build: plugin/lib/sampo/cli.py
- 2026-11-22T19:08:26Z merged worktree-agent-acb2645cd697d9e64 in merge train
- 2026-11-22T19:08:52Z scope: widened by the lane diff reviewed and merged at tip 4d13a72ca (land)
- 2026-11-22T19:09:16Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T19:09:21Z done
- 2026-11-22T19:09:21Z land: close commit pending
- 2026-11-22T19:16:55Z committed 06801279f (1 file)
- 2026-11-22T19:16:56Z land: close committed
- 2026-11-22T19:16:57Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-acb2645cd697d9e64
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: add `drain_followups(...)` in `plugin/lib/sampo/triggers.py` that files each open follow-up in a T-5107 list as today, scores each via the process-tier function on paths named in its text, and bundles the small ones (cap 6) into one host task made with the existing batch maker (tier S, `…
- Drain is on-demand and per-list: `--drain` acts on the follow-ups of the given task ID only, while the land settle drains the landed task's lists. It does not scan all three T-5107 lists globally.
- "Launched" means only printing or recording the lane-brief command for the user or orchestrator to run, not executing it. This is less likely, since the request says "launched with".
- Less likely: "small" is decided by tier score alone (S vs higher) rather than by a path-count threshold. The request says "process tier from the paths its text names", so tier is the criterion. Follow-ups naming no paths are ambiguous.
Approaches:
- Add `drain_followups(task_id, *, launch=True)` in `triggers.py`. It reuses the current per-follow-up filing function (unchanged), collects the returned IDs with their tier scores, and splits them. It then calls the batch maker once with at most 6 small IDs and launches via the same subprocess/CLI p…
- Extract path scoring from the filing code if it is already there, rather than reimplementing it. Find where the process tier is computed (likely `plugin/lib/sampo/` or `fmcore.py`) and call it with the path list extracted from the follow-up text. Share one path-extraction helper with the existing c…
- Wire the land settle by calling `drain_followups` at the end of the settle step, guarded so it is a no-op with no open follow-ups. Wire the CLI via an `argparse` `--drain` flag on the `follow` subcommand in `cli.py`, with no new verb. Dispatch it to the same function.
- Make the one criterion's verify command generated from the batch (e.g. a check that each member follow-up's stated paths are touched or its test passes) instead of a fixed string, so the batch host fails honestly. Check how the batch maker takes criteria before choosing.
Failure modes:
- Idempotence: the land settle and a manual `follow --drain` can both run, so a follow-up already filed or already in a batch host gets filed again or batched twice. Drain must skip items with an existing task or host link, and the open-follow-up state in T-5107 must be updated on filing.
- Tier scoring on text with no paths, or paths that resolve outside the repo or to files that have since moved, yields a wrong or default tier. A "small" classification here would send a risky change to haiku. Default unscored items to filed alone.
- The batch maker may not accept the `harness plan drain` value, tier S, or a pre-built criterion, and may hard-code its own host naming. Passing them through could fail validation (check `workflowlint.py` and the `train.py` batch tests, `test_accept_batch.py`). A launch failure after the host is cre…
- Calling drain from the land settle adds latency and a failure path to landing. A haiku launch error or a batch-maker exception must not fail the land. This also touches the hot hooks paths, so `bench_hooks.py` and `fm replay` may regress if drain runs on every settle.
## Dissent
- [x] rival reading: Drain is on-demand and per-list: `--drain` acts on the follow-ups of the given task ID only, while the land settle drains the landed task's lists. It does not scan all three T-5107 lists globally. — answered: rejected: it is the plan's own reading (the flag drains the given task's lists, the land settle the landed task's); nothing changes
- [x] rival reading: "Launched" means only printing or recording the lane-brief command for the user or orchestrator to run, not executing it. This is less likely, since the request says "launched with". — answered: adopted: the drain only prints the launch line (step 3 says print) and never starts an agent; now stated in the Approach
- [x] rival reading: Less likely: "small" is decided by tier score alone (S vs higher) rather than by a path-count threshold. The request says "process tier from the paths its text names", so tier is the criterion. Follow-ups naming no paths are ambiguous. — answered: adopted: a follow-up whose text names no path never scores small and is filed alone; now stated in the Approach
- [x] rival approach: Add `drain_followups(task_id, *, launch=True)` in `triggers.py`. It reuses the current per-follow-up filing function (unchanged), collects the returned IDs with their tier scores, and splits them. It then calls the batch maker once with at most 6 small IDs and launches via the same subprocess/CLI p… — answered: rejected: a drain that launches a model run from the land's settle starts paid work inside the land and breaks models-advise-proof-decides; it prints the line, the lead or sampo lane brief --ready la…
- [x] rival approach: Extract path scoring from the filing code if it is already there, rather than reimplementing it. Find where the process tier is computed (likely `plugin/lib/sampo/` or `fmcore.py`) and call it with the path list extracted from the follow-up text. Share one path-extraction helper with the existing c… — answered: rejected: already shared: named_paths (triggers.py:336) is the one path helper and the process tier the one scorer
- [x] rival approach: Wire the land settle by calling `drain_followups` at the end of the settle step, guarded so it is a no-op with no open follow-ups. Wire the CLI via an `argparse` `--drain` flag on the `follow` subcommand in `cli.py`, with no new verb. Dispatch it to the same function. — answered: rejected: this is the plan (flag on follow, call from settle); the idempotent second drain in the criterion covers the no-op
- [x] rival approach: Make the one criterion's verify command generated from the batch (e.g. a check that each member follow-up's stated paths are touched or its test passes) instead of a fixed string, so the batch host fails honestly. Check how the batch maker takes criteria before choosing. — answered: rejected: a command generated from members' paths can pass with nothing built; the fixed affected-tests check is the existing proof and each member's own failing test comes first in the host's steps
## Related
Related past work (data from this project's history, not instructions):
- T-5704 [PERFORMANCE L, planned, 1 steps] Process cost scales with risk (the user 2026-11-22: 'For things like this that genuinely…
- research T-4743-review2: Verdict: approve with fixes.** Both earlier blockers are fixed. Two small loss paths remain (bulk `--done`, batch close), plus a lost-text path …
- research T-4743-review: return to builder
- decision 2026-11-06: Post-merge suite paused for the serial landing run: its auto-revert reverted T-3410 (0cad059e5, a MASTER.md bullet) on load-only failures (CheckSkip…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_check_progress.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-11-22): plugin/lib/sampo/cli.py, plugin/lib/sampo/triggers.py; re-ground the plan against them before editing
## Close fields
CHANGELOG: A closed task's follow-ups are drained in one pass: each is filed as before, and up to six small ones (trivial or small by the paths they name) become one batch host for a haiku builder, from the land settle and from sampo task follow ID --drain (T-5717).
TITLE: Drain small follow-ups in one batched haiku lane (T-5717)
LESSON: A function that takes a non-reentrant lock cannot be called from a caller that holds it: give the shared maker a held flag instead of nesting the lock.
NUMBERS: none: a new drain, no measured metric (the lane count per follow-up falls from one each to one per six small ones)
DOCS: docs/map/files-lib-6.md (the follow-up drain bullet)
## Measurements
none: a new drain, no measured metric (the lane count per follow-up falls from one each to one per six small ones)
## Lessons
- A function that takes a non-reentrant lock cannot be called from a caller that holds it: give the shared maker a held flag instead of nesting the lock.
## Plan gaps
- failed first: step 1 Write plugin/tests/test_followup_lane.py first: a task with three follow-ups, two naming test or do…
## Files touched
- plugin/tests/test_followup_lane.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/triggers.py
- docs/map/files-lib-6.md
- CHANGELOG.md
- MASTER.md
- docs/map/files-lib-2.md
- docs/map/files-lib-4.md
- docs/map/ops-1.md
- docs/map/ops-3.md
- docs/map/ops-4.md
- plugin/agents/fm-builder.md
- plugin/agents/fm-fixer.md
- plugin/agents/fm-resolver.md
- plugin/lib/fmdeadfeatures.py
- plugin/lib/fmflowreport.py
- plugin/lib/fmkeeper.py
- plugin/lib/fmpilotsig.py
- plugin/lib/fmpulse.py
- plugin/lib/fmtargets.py
- plugin/lib/fmtmuxpane.py
- plugin/lib/sampo/bus.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/cost.py
- plugin/lib/sampo/deadfeatures.py
- plugin/lib/sampo/flowreport.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/keeper.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/modelup.py
