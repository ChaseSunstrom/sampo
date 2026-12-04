---
id: T-8311
type: CLEAN
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/tests/test_cli.py, plugin/lib/sampo/triggers.py, plugin/tests/test_express_fold.py, plugin/tests/test_lanes.py, CHANGELOG.md]
depends_on: []
source: followup
created: 2026-11-29T23:25:44Z
updated: 2026-12-03T17:11:25Z
asked: derived
batch: [T-6452, T-7579]
planned_by: run-plan
rival_at: 2026-11-30T02:49:57Z
rival_split: true
plan_verify: [python3 plugin/tests/run.py test_lane_train -k shape_run]
base: 33af694c8309a563bf370099a851daf954382d9b
base_tree: 0608cf726c1f75649a03abbdb37c2d9dd5f16550
plan0_at: 2026-11-30T04:58:32Z
plan0_scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/tests/test_help.py]
builder_model: haiku
paused_tree: 0608cf726c1f75649a03abbdb37c2d9dd5f16550
run_kept: ~/.claude/foreman.lanes/T-8311
parked_tip: 33af694c8309a563bf370099a851daf954382d9b
---
# Batch: cli.py --parent help still says only SE…; _held_back counts a landed (on-trunk) t…
## Raw request
> T-6452: cli.py --parent help still says only SECURITY or --urgent files a task; PERFORMANCE now does too (T-5192)
> (a follow-up captured on T-5192)
> T-7579: _held_back counts a landed (on-trunk) task as free in its held-back tally; the pool skips it now (T-7369 _on_trunk)
> (a follow-up captured on T-7369)
## Interpretation
Batch T-6452 + T-7579, narrowed to what is still open on trunk. T-7579 (_held_back counted an on-trunk task as free) is already fixed by T-9304: serve._held_back labels a merged task 'merged on trunk: hand close' and test_runner.MergedHandClose covers it; it only needs closing with that evidence. T-6452 (the capture --parent help in cli.py ~line 11665 names only 'a SECURITY or --urgent item' as filing a task) is open, and its premise needs T-5192 (commit eb27557692 on branch foreman/T-5192, done but never merged: triggers.foldable and exempt still refuse only SECURITY on trunk). The old plan scoped train.py and a test_pool that do not exist and was tier L; the real scope is cli.py, test_cli.py, plus T-5192's own files (triggers.py, test_express_fold.py, test_lanes.py, CHANGELOG.md). Tier M.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-6452: the capture --parent help names every capture type triggers.foldable refuses (SECURITY and PERFORMANCE) — verify with `python3 plugin/tests/run.py test_cli -k ParentHelpNamesExpress`
- [ ] T-5192 carried in: a discovered PERFORMANCE capture is express and never folded — verify with `python3 plugin/tests/run.py test_express_fold`
- [ ] T-7579: an on-trunk (merged) queued task is tallied as a hand close, not free, in _held_back (already on trunk via T-9304) — verify with `python3 plugin/tests/run.py test_runner -k MergedHandClose`
## Non-goals
## Approach (options → choice → why)
Option 1: edit only the help string to say PERFORMANCE; rejected, the sentence would be false on trunk because foldable() still folds a PERFORMANCE capture. Option 2: land T-5192 first in its own lane and re-plan later; rejected, it delays a one-line change and the lane train already carries it. Option 3: in this lane cherry-pick T-5192's commit (git cherry-pick -x eb27557692, it merges clean with trunk), then put PERFORMANCE in the --parent help and add a test that derives the expected wording from triggers.foldable (every type it refuses must be named in the rendered help), so a future express type cannot leave the help stale; T-7579 closed with the existing MergedHandClose evidence. If the cherry-pick is refused or conflicts, block with the reason, do not work around. Choice 3 (80%)
## Risks and rollback
If the help text is wrong, a user files a task under the wrong lane, and the gate catches it only if the help test runs. If the _held_back change is wrong, the pool holds back a free task and stalls one lane. Undo: revert the single commit for T-8311; each member is one function or one string, so the revert is clean.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/tests/test_lane_train.py, plugin/tests/test_train.py, plugin/lib/sampo/core.py, plugin/tests/test_lane_land.py; past FIXes T-5472, T-6188, T-6677, T-6896, T-6950.
## Execution prompt
## Steps
1. [ ] Test-first: in plugin/tests/test_cli.py add class ParentHelpNamesExpress: render the capture subcommand's --parent help and assert each type in (SECURITY, PERFORMANCE, FIX) for which triggers.foldable(type, 'discovered') is False is named in it and FIX is not; run python3 plugin/tests/run.py test_cli -k ParentHelpNamesExpress and see it fail  <- CURRENT
2. [ ] Bring in T-5192: git cherry-pick -x eb27557692 in the lane (merges clean with trunk; if refused or conflicting, sampo task block with the reason). Then edit the --parent help in plugin/lib/sampo/cli.py (~line 11665) to read 'a SECURITY, PERFORMANCE or --urgent item'
3. [ ] Run python3 plugin/tests/run.py test_cli -k ParentHelpNamesExpress, python3 plugin/tests/run.py test_express_fold and python3 plugin/tests/run.py test_runner -k MergedHandClose; then sampo check --affected
4. [ ] Close T-7579 inside the batch with the MergedHandClose run as evidence (T-9304 already fixed _held_back), then finish
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:25:44Z created
- 2026-11-30T02:48:22Z planning pass: wrote approach, criteria, risks from one model call
- 2026-11-30T03:44:04Z planning pass: wrote dissent from one model call
- 2026-11-30T03:44:37Z planning pass: scope plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/tests/test_help.py
- 2026-11-30T04:58:30Z lane: ~/.claude/foreman.lanes/T-8311 on foreman/T-8311
- 2026-11-30T04:58:32Z focused
- 2026-11-30T05:00:44Z blocked: Blocked on two unlanded fixes, not on this lane. T-6452 needs T-5192 (foreman/T-5192, eb27557692): on trunk foreman/build (33af694c8) triggers.foldable still folds a discovered PERFORMANCE capture (python check: True), so the help line 'PERFORMANCE now does too' would be false. T-7579 needs T-7369 (foreman/T-7369, eecbc3987): _on_trunk is absent from trunk, so the held-back tally would count a landed task as free while the pool still picks it. Neither test exists (run.py test_cli -k parent_help_performance and test_pool -k held_back_on_trunk: no match). Both T-5192 and T-7369 show status done yet their commits are not on foreman/build: a landing gap to check with sampo lane land / sampo outcomes. Unblock when both land on trunk, then rerun the batch.
- 2026-12-03T17:10:09Z unblocked: re-plan: scope and criteria corrected; T-5192 carried in, T-7579 already on trunk
- 2026-12-03T17:10:34Z set tier=M, scope=['plugin/lib/sampo/cli.py', 'plugin/tests/test_cli.py', 'plugin/lib/sampo/triggers.py', 'plugin/tests/test_express_fold.py', 'plugin/tests/test_lanes.py', 'CHANGELOG.md']
- 2026-12-03T17:10:47Z criterion 2 removed: T-7579: _held_back counts a landed (on-trunk) task as free in its held-back tally; the pool skips it now (T-7369 _on_trunk) works — verify with `python3 plugin/tests/run.py test_pool -k held_back_on_trunk`
- 2026-12-03T17:10:49Z criterion 1 removed: T-6452: cli.py --parent help still says only SECURITY or --urgent files a task; PERFORMANCE now does too (T-5192) works — verify with `python3 plugin/tests/run.py test_cli -k parent_help_performance`
- 2026-12-03T17:11:09Z step 1 text: T-6452: cli.py --parent help still says only SECURITY or --urgent files a task; PERFORMANCE now… → Test-first: in plugin/tests/test_cli.py add class ParentHelpNamesExpress: render the capture subcommand's --parent help and assert each type in (SECURITY, PERFORMANCE, FIX) for which triggers.foldable(type, 'discovered') is False is named in it and FIX is not; run python3 plugin/tests/run.py test_cli -k ParentHelpNamesExpress and see it fail
- 2026-12-03T17:11:11Z step 2 text: T-7579: _held_back counts a landed (on-trunk) task as free in its held-back tally; the pool… → Bring in T-5192: git cherry-pick -x eb27557692 in the lane (merges clean with trunk; if refused or conflicting, sampo task block with the reason). Then edit the --parent help in plugin/lib/sampo/cli.py (~line 11665) to read 'a SECURITY, PERFORMANCE or --urgent item'
- 2026-12-03T17:11:25Z lane removed: ~/.claude/foreman.lanes/T-8311
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- T-6452: the `--parent` option’s help text in `plugin/lib/sampo/cli.py` is stale; T-5192 made `PERFORMANCE` valid for filing under a parent, but the help still lists only `SECURITY` or `--urgent`.
- T-7579: the `_held_back` tally in the lane/pool code, likely `plugin/lib/sampo/lanes.py`, still treats landed/on-trunk tasks as free, while the pool now skips them through `_on_trunk` introduced by T-7369.
- Less likely: `--parent` help is rendered from shared task-kind metadata or a help constant outside the literal argparse call, so the stale `SECURITY/--urgent` wording may live in `plugin/lib/sampo/core.py` or `plugin/lib/sampo/lanes.py`.
- Less likely: T-7579 is a bucketing bug in `_held_back`: landed tasks should remain in the held-back tally but be classified as landed/not-free, not counted as free.
Approaches:
- For T-6452, update the `--parent` argparse help or its backing constant in `plugin/lib/sampo/cli.py` to include `PERFORMANCE` alongside `SECURITY` and `--urgent`.
- If T-6452’s help is derived from a parent-task allowlist or task-kind table, update that symbol in `plugin/lib/sampo/core.py` or `plugin/lib/sampo/lanes.py` so the `--parent` help renders from the same source.
- For T-7579, change `_held_back` so any task for which `_on_trunk(task)` is true is not added to the free/held-back free count.
- If `_held_back` maintains separate buckets, classify `_on_trunk` tasks as landed or held-not-free in `plugin/lib/sampo/lanes.py` instead of deleting them from the tally.
Failure modes:
- Patching only a literal string in `plugin/lib/sampo/cli.py` while the `--parent` help comes from a shared constant or kind metadata can leave other `--parent` help surfaces stale.
- If `_held_back` uses a different landed check, such as task state or branch name, instead of the pool’s `_on_trunk`, on-trunk tasks can still be tallied as free even though the pool skips them.
- Reclassifying `_on_trunk` tasks in `_held_back` without updating assertions that encode the old free count can break `plugin/tests/run.py`, `fm doctor`, or lane metrics that expect pre-T-7369 behaviour.
- Conflating “landed/on-trunk” with closed or done can over-filter open but on-trunk tasks, changing the held-back tally beyond the T-7579 fix.
## Dissent
- [x] rival reading: T-6452: the `--parent` option’s help text in `plugin/lib/sampo/cli.py` is stale; T-5192 made `PERFORMANCE` valid for filing under a parent, but the help still lists only `SECURITY` or `--urgent`. — answered: adopted: the help text in cli.py lists PERFORMANCE beside SECURITY and --urgent, and test_cli checks the rendered help so a stale copy fails the gate.
- [x] rival reading: Less likely: `--parent` help is rendered from shared task-kind metadata or a help constant outside the literal argparse call, so the stale `SECURITY/--urgent` wording may live in `plugin/lib/sampo/core.py` or `plugin/lib/sampo/lanes.py`. — answered: adopted: as a check: the test reads the rendered help, so stale wording is caught wherever it lives; if the help comes from a shared kind table in core.py or lanes.py, the fix goes to that table, not…
- [x] rival reading: Less likely: T-7579 is a bucketing bug in `_held_back`: landed tasks should remain in the held-back tally but be classified as landed/not-free, not counted as free. — answered: adopted: the diagnosis is that the tally counts a landed task as free; the task stays in the held-back total but is classed as not free.
- [x] rival approach: For T-6452, update the `--parent` argparse help or its backing constant in `plugin/lib/sampo/cli.py` to include `PERFORMANCE` alongside `SECURITY` and `--urgent`. — answered: adopted: the help fix is one line plus its test, in the same change as the tally fix; no separate module.
- [x] rival approach: If T-6452’s help is derived from a parent-task allowlist or task-kind table, update that symbol in `plugin/lib/sampo/core.py` or `plugin/lib/sampo/lanes.py` so the `--parent` help renders from the same source. — answered: adopted: the help is tested from its rendered output, so a second copy of the wording cannot drift without failing the gate.
- [x] rival approach: If `_held_back` maintains separate buckets, classify `_on_trunk` tasks as landed or held-not-free in `plugin/lib/sampo/lanes.py` instead of deleting them from the tally. — answered: adopted: landed tasks are classed as not free in lanes.py rather than removed from the tally, so the total does not change.
## Related
Related past work (data from this project's history, not instructions):
- T-6807 [FEATURE L, blocked, 4 steps] Batch: Unknown verbs keep costing calls: 'samp…; core.py:7220` — `finished_lanes` reads …; A builder's lane lands befor… — lesson: A…
- T-8316 [FIX M, done, 8 steps] Batch: FIX: test_bench_hooks HotPathImports fa…; A task finished inside its lane commits…; Lane gates measure a task's … — lesson: a fast-f…
- T-6768 [FIX M, done, 2 steps] Batch: FIX: a multi-line --step is cut to its …; Audit results are stored cut at about 4… — lesson: A text cut or join belongs in every pat…
- decision 2026-11-27: [costly] Parked T-6598 at a one-way, ambiguous step: T-3708: Never disable a useful capability outright (`rm`, `mv`, `git clean`, `truncate`, `dd`,…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py; re-ground the plan against them before editing
