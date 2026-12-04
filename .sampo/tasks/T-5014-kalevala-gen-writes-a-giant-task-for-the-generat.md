---
id: T-5014
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-18T20:59:39Z
updated: 2026-11-22T02:04:09Z
rival_at: 2026-11-18T21:00:51Z
rival_split: true
builder_model: haiku
base: d0799f2fd730eef2dd0107ebde5d18358771b371
base_tree: 0b70e804d6848b2a2949b3e72b863a158798aa2f
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-18T22:49:50Z
plan0_scope: []
reviewed_tip: 5d6ce9c36452fb3c99d91ec9f7f2f117fc13c0c3
accepted_at: 1795243522.4
lane_stop: merged 2026-11-21T12:37:13Z
lane_verified: e7516afc8d9757a0fffb8a0c6e9121504cbfc34f
verified: strong
unproven: [docs]
---
# kalevala gen writes a GIANT task for the generation (slice of T-4337)
## Raw request
> kalevala gen writes a GIANT task for the generation (slice of T-4337)
## Interpretation
Reading 1 (chosen): kalevala gen, after recording the generation, also creates one GIANT-tier task (via the same path as sampo task new plus big plan skeleton) with Design from the setup and one milestone per tower aspect, id stored in the gen record. Reading 2 (ruled out): gen runs the whole plan/expand/run itself, because run/review belong to later slices and big run is already the driver.
## Assumptions (confidence)
## Acceptance criteria
- [x] gen creates a GIANT-tier task whose Design names the gen setup and whose Breakdown has one milestone per selected-for-work item, plan skeleton filled and passing big check — verify with `python3 plugin/tests/run.py test_kalevala_giant`
## Non-goals
## Approach (options → choice → why)
1) use what exists: big.task_plan writes a skeleton, fill sections from gen setup, call from gen after lock release; likely outcome: works with about 120 lines in a new module. 2) do less: only write the setup.md as the task body; fails if the GIANT needs a Breakdown to pass big check. 3) rewrite gen around big.py internals; fails if it breaks the lock (state lock not reentrant). Choice 1 (85%): reuses big and keeps gen small.
## Risks and rollback
## Execution prompt
## Steps
1. [x] new module plugin/lib/sampo/kalevala_giant.py with giant_task(p, n, setup_rows); call it from kalevala.gen after its lock is released; store the id in the gen record
## Resume here
## Docs impact
MASTER.md (`fmkalevala_giant` bullet) and docs/map/files-lib-2.md (`fmkalevala_giant` line).
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_kalevala_giant 2>&1 | tail -40` → ✗ exit 1 · Ran 5 tests in 34.3s (1 jobs, 8 at a time; slowest: KalevalaGiant 1s; cpu 6.4 s; waited 20 s of 34 s wall for a slot (59%), 20 s summed over jobs) / FAILED (1 classes: test_kalevala_giant.KalevalaGiant) [ran] [tree c578b03cf89e] [world c30dcdb9a4] (2026-11-18T22:52:58Z)
- (ac 1) `python3 plugin/tests/run.py test_kalevala_giant 2>&1 | tail -30` → ✗ exit 1 · Ran 5 tests in 47.9s (1 jobs, 8 at a time; slowest: KalevalaGiant 2s; cpu 4.1 s; waited 37 s of 48 s wall for a slot (77%), 37 s summed over jobs) / FAILED (1 classes: test_kalevala_giant.KalevalaGiant) [ran] [tree 5bd259666fdb] [world c30dcdb9a4] (2026-11-18T22:54:13Z)
- (ac 1) `python3 plugin/tests/run.py test_kalevala_giant 2>&1 | tail -30` → exit 0 · Ran 5 tests in 31.5s (1 jobs, 8 at a time; slowest: KalevalaGiant 2s; cpu 6.4 s; waited 20 s of 31 s wall for a slot (64%), 20 s summed over jobs) / OK [ran] [tree 119c6457ab69] [world c30dcdb9a4] (2026-11-18T22:55:03Z)
- (step 1) `python3 plugin/tests/run.py test_kalevala_giant 2>&1 | tail -30` → exit 0 · Ran 5 tests in 31.5s (1 jobs, 8 at a time; slowest: KalevalaGiant 2s; cpu 6.4 s; waited 20 s of 31 s wall for a slot (64%), 20 s summed over jobs) / OK [ran] [tree 119c6457ab69] [world c30dcdb9a4] (2026-11-18T22:55:03Z)
- (step 1) `python3 plugin/tests/run.py test_kalevala_giant` → exit 0 · Ran 0 tests in 7.3s (0 jobs, 8 at a time; slowest: ; cpu 3.4 s); 5 more green in the cache / OK [ran] [tree c0d4d5f3fb6e] [world c30dcdb9a4] (2026-11-18T23:25:16Z)
- (ac 1) `python3 plugin/tests/run.py test_kalevala_giant` → exit 0 · Ran 0 tests in 8.1s (0 jobs, 8 at a time; slowest: ; cpu 3.3 s); 5 more green in the cache / OK [ran] [tree c0d4d5f3fb6e] [world c30dcdb9a4] (2026-11-18T23:25:27Z)
- (step 1) `python3 plugin/tests/run.py test_kalevala_giant` → exit 0 · Ran 0 tests in 3.5s (0 jobs, 8 at a time; slowest: ; cpu 2.5 s); 6 more green in the cache / OK [ran] [tree 426dd52b0dd4] [world c30dcdb9a4] (2026-11-18T23:32:50Z)
- (audit intent) `fm-reviewer 2026-11-19: Read the diff, kalevala.gen and kalevala_giant.py against the one criterion and the test file's five tests (Design/Breakdown, big check, mark, failure, retry, next gen).` → Met: gen makes a GIANT whose Design names gen-N/setup.md, with one XL [tI] milestone per set tower; tests assert big.analyse, gate_gaps, plan_gaps and the `big check` exit code all pass. [tree 426dd52b0dd4] (2026-11-19T12:54:32Z)
- (audit edge) `fm-reviewer 2026-11-19: Traced gen's two lock blocks, the retry branch, _giant_for failure paths, giant_task idempotence and empty rows, and the existing test that expects gen to refuse an unselected parent.` → Sound: failure leaves the gen recorded and returns giant_error, a rerun finds the task by its mark, empty rows raise ValueError; only a legacy unselected gen without a `giant` key is now retried instead of refused (LOW). [tree 426dd52b0dd4] (2026-11-19T12:54:33Z)
- (audit adversary) `fm-reviewer 2026-11-19: Checked what untrusted text reaches the task body (tower names, aspects) and the error string, and whether any guard, shell or secret path is touched.` → No issue: aspects go through c.plain (control and newline chars stripped) so they cannot forge block markers; no shell, hook, guard or secret code is touched. [tree 426dd52b0dd4] (2026-11-19T12:54:33Z)
- (audit operator) `fm-reviewer 2026-11-19: Costed the added work per 'kalevala gen' call: two lock takes, one manifest load, one memoised load_briefs, one brief write, one ledger line, one regen_views.` → Negligible: gen is a rare manual CLI call, nothing is added to a hook or hot path, and giant_task holds the project lock only for the find and write (next_id under the lock matches `task new`). [tree 426dd52b0dd4] (2026-11-19T12:54:33Z)
- (audit intent) `fm-reviewer 2026-11-19: Read the one criterion against gen() as merged in the lane, kalevala_giant.py and the five tests in test_kalevala_giant.py, and compared the merged gen() with trunk's to check the conflict resolution.` → Met: gen makes a GIANT whose Design names gen-N/setup.md with one XL milestone per set tower, tests assert big.analyse, gate_gaps, plan_gaps and the `big check` exit code, and both sides survived the merge (trunk's `born = _births(p)` and its "born" key, the lane's out/_giant_for), with no other tru [tree 4701d49d0023] (2026-11-19T15:13:09Z)
- (audit edge) `fm-reviewer 2026-11-19: Traced the two lock blocks, the retry branch, a crash between task write and id save, empty rows, a damaged-manifest rerun and two concurrent gens through core.lock, giant_task's find-by-mark and the existing refusal tes` → Sound: the lock is released before giant_task takes it, a rerun finds the task by its mark, empty rows raise and are caught into giant_error, concurrent gens serialise and the second refuses; only small gaps are a legacy unselected gen without a `giant` key being backfilled, an archived GIANT not be [tree 4701d49d0023] (2026-11-19T15:13:09Z)
- (audit adversary) `fm-reviewer 2026-11-19: Checked what untrusted text reaches the task body and the error string (aspect text through c.plain, tower names, the select verify command built from an int) and whether any guard, hook, secret or shell path is touched.` → No exploitable issue: aspects lose newlines so they cannot forge a [tI] block or key line, n is an int in the verify command, and nothing touches guard, hooks, secrets or shell; only the raw exception text in giant_error is unredacted (LOW). [tree 4701d49d0023] (2026-11-19T15:13:10Z)
- (audit operator) `fm-reviewer 2026-11-19: Multiplied out the added work per 'kalevala gen' call (two short lock takes, a load_briefs scan under the lock, one brief write, one ledger line, one regen_views) by how rarely gen runs.` → Negligible: gen is a rare manual CLI call (a few per day at most, one task per gen), nothing is added to a hook or hot path, and the only scaling term is load_briefs over all tasks while the project lock is held, which is memoised and bounded by the 5 s lock timeout of other waiters. [tree 4701d49d0023] (2026-11-19T15:13:10Z)
- (audit intent) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer intent pass covers it: Read the one criterion against gen() as merged in the lane, kalevala_giant.py and the five tests in test_kalevala_giant.py, and compared the` → Met: gen makes a GIANT whose Design names gen-N/setup.md with one XL milestone per set tower, tests assert big.analyse, gate_gaps, plan_gaps and the `big check` exit code, and both sides survived the merge (trunk's `born = _births(p)` and its "born" key, the lane's out/_giant_for), with no other tru [tree 8fe4c1eaeb33] (2026-11-19T16:53:05Z)
- (audit adversary) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer adversary pass covers it: Checked what untrusted text reaches the task body and the error string (aspect text through c.plain, tower names, the select verify comman` → No exploitable issue: aspects lose newlines so they cannot forge a [tI] block or key line, n is an int in the verify command, and nothing touches guard, hooks, secrets or shell; only the raw exception text in giant_error is unredacted (LOW). [tree 8fe4c1eaeb33] (2026-11-19T16:53:05Z)
- (audit edge) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer edge pass covers it: Traced the two lock blocks, the retry branch, a crash between task write and id save, empty rows, a damaged-manifest rerun and two concurrent g` → Sound: the lock is released before giant_task takes it, a rerun finds the task by its mark, empty rows raise and are caught into giant_error, concurrent gens serialise and the second refuses; only small gaps are a legacy unselected gen without a `giant` key being backfilled, an archived GIANT not be [tree 8fe4c1eaeb33] (2026-11-19T16:53:06Z)
- (audit operator) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer operator pass covers it: Multiplied out the added work per 'kalevala gen' call (two short lock takes, a load_briefs scan under the lock, one brief write, one ledger` → Negligible: gen is a rare manual CLI call (a few per day at most, one task per gen), nothing is added to a hook or hot path, and the only scaling term is load_briefs over all tasks while the project lock is held, which is memoised and bounded by the 5 s lock timeout of other waiters. [tree 8fe4c1eaeb33] (2026-11-19T16:53:06Z)
- (audit maintainer) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer maintainer pass covers it: Compared with the neighbouring code (task_plan's skeleton, cmd_intake's _create use), existing test_kalevala.py gen tests (they use ledge` → approve with nits: the tests assert behaviour via big.analyse and the CLI `big check`. Gaps: no CLI-output test, no test of the failure-then-retry flow, one odd single-element loop in the next-gen test, and find's idempotency is reachable only by direct calls. The shim comment 'kept for two releases [tree 8fe4c1eaeb33] (2026-11-19T16:53:06Z)
- (audit intent) `read 5d6ce9c36: a docs/map-only commit that leaves one bullet for the module where the trunk merge had kept a stale copy beside trunk's own; git show --stat confirms no code or test changed` → met: the lane's own change is as reviewed; the map now carries its clause once [tree 8e7baa112fb4] (2026-11-19T17:05:48Z)
- (audit adversary) `read 5d6ce9c36: a docs/map-only commit that leaves one bullet for the module where the trunk merge had kept a stale copy beside trunk's own; git show --stat confirms no code or test changed` → holds: text only, no input, path or command changed [tree 8e7baa112fb4] (2026-11-19T17:05:48Z)
- (audit edge) `read 5d6ce9c36: a docs/map-only commit that leaves one bullet for the module where the trunk merge had kept a stale copy beside trunk's own; git show --stat confirms no code or test changed` → met: one bullet per module change, the trunk entry's newer clauses kept [tree 8e7baa112fb4] (2026-11-19T17:05:48Z)
- (audit operator) `read 5d6ce9c36: a docs/map-only commit that leaves one bullet for the module where the trunk merge had kept a stale copy beside trunk's own; git show --stat confirms no code or test changed` → met: the map shard shrinks by the copy; no runtime change [tree 8e7baa112fb4] (2026-11-19T17:05:48Z)
- (audit maintainer) `read 5d6ce9c36: a docs/map-only commit that leaves one bullet for the module where the trunk merge had kept a stale copy beside trunk's own; git show --stat confirms no code or test changed` → met: no near-copy bullets left for the module (mapdups.py over every lane) [tree 8e7baa112fb4] (2026-11-19T17:05:49Z)
- (ac 1) `python3 plugin/tests/run.py test_kalevala_giant` → exit 0 · covered by the train's gate run: 'python3 plugin/tests/run.py' ran test_kalevala_giant on tree a6385449c2f9 [ran] [tree a6385449c2f9] [world c30dcdb9a4] (2026-11-21T12:37:15Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5d6ce9c36)` → as recorded before the merge, after lane tip 5d6ce9c36 [tree a469b0f3d3f6] (2026-11-21T12:37:26Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5d6ce9c36)` → as recorded before the merge, after lane tip 5d6ce9c36 [tree a469b0f3d3f6] (2026-11-21T12:37:26Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5d6ce9c36)` → as recorded before the merge, after lane tip 5d6ce9c36 [tree a469b0f3d3f6] (2026-11-21T12:37:26Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5d6ce9c36)` → as recorded before the merge, after lane tip 5d6ce9c36 [tree a469b0f3d3f6] (2026-11-21T12:37:26Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5d6ce9c36)` → as recorded before the merge, after lane tip 5d6ce9c36 [tree a469b0f3d3f6] (2026-11-21T12:37:26Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree a2a39cafd4e8] [world c30dcdb9a4] (2026-11-22T02:03:33Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5d6ce9c36)` → as recorded before the merge, after lane tip 5d6ce9c36 [tree a2a39cafd4e8] (2026-11-22T02:03:33Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5d6ce9c36)` → as recorded before the merge, after lane tip 5d6ce9c36 [tree a2a39cafd4e8] (2026-11-22T02:03:33Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5d6ce9c36)` → as recorded before the merge, after lane tip 5d6ce9c36 [tree a2a39cafd4e8] (2026-11-22T02:03:33Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5d6ce9c36)` → as recorded before the merge, after lane tip 5d6ce9c36 [tree a2a39cafd4e8] (2026-11-22T02:03:33Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5d6ce9c36)` → as recorded before the merge, after lane tip 5d6ce9c36 [tree a2a39cafd4e8] (2026-11-22T02:03:33Z)
## Log
- 2026-11-18T20:59:39Z created
- 2026-11-18T21:00:05Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_kalevala_giant`
- 2026-11-18T21:37:16Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5014.builder.md
- 2026-11-18T22:49:50Z focused
- 2026-11-18T22:49:50Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-18T23:25:45Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-19T12:54:31Z review nit (LOW) wf_4fdc5a64-dd4-30/plugin/lib/sampo/kalevala.py:519: The retry condition (`last` has no `giant` and no `verdict`) also matches any gen recorded before this change that is unselected. `gen` then makes a GIANT for that old gen and returns, instead of the old "select N first" refusal. It is arguably useful, but it is an unannounced behaviour change, and no test covers a legacy record. Fix: Add a test with a hand-written gen record that has no `giant` key. Either accept the backfill and say so in the docstring, or mark failed GIANTs explicitly (for example `giant_error` on the record) and retry only on that.
- 2026-11-19T12:54:32Z review nit (LOW) wf_4fdc5a64-dd4-30/plugin/lib/sampo/kalevala.py:567: The giant_error text puts the raw exception message into the CLI output and JSON, and the failure is not recorded on the gen record. OSError messages carry paths. A later `kalevala status` cannot show that gen N has no GIANT, so the only trace is that one printed line. Fix: Run the message through c.redact/c.plain (or fit it), and optionally store `giant_error` on the gen record so status can show it.
- 2026-11-19T15:13:08Z review nit (LOW) plugin/lib/sampo/kalevala.py:613: The retry condition (last gen has no `giant` and no `verdict`) also matches any gen recorded before this change, so gen backfills a GIANT for it instead of refusing with 'select N first'; no test covers a legacy record, and a gen later selected after a failed GIANT can never get one. Fix: Add a test with a hand-written gen record lacking `giant`, and either state the backfill in the docstring or record `giant_error` on the gen and retry only when it is set.
- 2026-11-19T15:13:08Z review nit (LOW) plugin/lib/sampo/kalevala.py:616: The retry return has no "born" key, while the normal return (trunk's shape) always has one, so JSON consumers see two shapes; `retried` is also not shown in the CLI text. Fix: Add "born": [] to the retry dict (births are always empty there since the parent is unselected) and mention 'retried' in cmd_kalevala's line.
- 2026-11-19T15:13:08Z review nit (LOW) plugin/lib/sampo/kalevala.py:661: giant_error carries the raw exception message (OSError text includes paths) into the CLI and JSON output and is not stored on the gen record, so `kalevala status` cannot show that a gen lacks its GIANT. Fix: Pass the message through c.redact/c.plain and a length cap, and optionally store giant_error on the gen record.
- 2026-11-19T15:13:09Z review nit (LOW) plugin/lib/sampo/kalevala_giant.py:112: find() calls c.load_briefs(p) without include_archive, so a GIANT already closed or archived for gen n is not found and a retry after a failed id save would make a second one; it also scans every task while holding the project lock. Fix: Use include_archive=True for the mark lookup, or keep the id on the gen record first and look up by that id.
- 2026-11-19T16:53:07Z check started on ba709ad9c (pid 1019294, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5014.log)
- 2026-11-19T16:53:07Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T17:05:49Z check started on 5d6ce9c36 (pid 1507009, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5014.log)
- 2026-11-19T17:05:49Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T17:18:17Z repo-shape modules green on 5d6ce9c36: the check runs the rest without the classes
- 2026-11-19T17:18:18Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-21T06:45:22Z check green on 5d6ce9c36 as one of a batch of 2 lanes checked together on b934c5b20 (one run)
- 2026-11-21T12:37:13Z merged worktree-wf_4fdc5a64-dd4-30 in merge train
- 2026-11-21T12:37:45Z land: close refused: T-5014 not finished: the linked tests are too many to run in a close (affected set is 207 of 622 test files (4018 of 7337 recorded s, 55%): the full check covers it); the next full gate (a train or sampo check) covers this tree: finish again after it, or waive on the record: --skip-affected "<why>"; its lane is kept @ 4ae47287dc14 5d6ce9c36 acaf1c110d3d
- 2026-11-21T13:12:11Z verified: the full suite is green on cf6982371, which contains e7516afc8
- 2026-11-22T00:37:00Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T02:03:38Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T02:03:55Z done
- 2026-11-22T02:04:05Z committed 139cfa4bb (1 file)
- 2026-11-22T02:04:09Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_4fdc5a64-dd4-30
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: "kalevala gen" is a subcommand (likely in `plugin/lib/sampo/cli.py`, or the `plugin/bin/sampo` / `plugin/native/crates/sampo-fast/src/main.rs` fast path) that generates a task file under `.sampo/tasks/`. The request is that it emit one GIANT task per generation, rather than many small on…
- Alternative: "GIANT" is a size/tier label in the task schema (e.g. a `size:` field validated by `workflowlint.py`), so gen must set that field, and the work is mainly schema and lint support.
- Alternative: "generation" means an evolutionary or training generation, and the `plugin/lib/sampo/train.py` side (the `test_accept_*` tests) consumes the task, so gen must write a task that train's acceptance harness can accept.
- Unlikely: "kalevala" is a separate research/demo project (under `research/` or `.sampo/research/`) rather than a sampo command, so there is no `gen` subcommand yet and one would have to be created.
Approaches:
- Add or modify the `gen` handler in `plugin/lib/sampo/cli.py` so it collects all of a generation's items and writes a single task file in `.sampo/tasks/`, with the items as a checklist or subtask list in the body. Reuse the existing task-creation helper rather than writing files directly. Verify wit…
- Keep per-item generation as is, and add an aggregation step after it that merges the item tasks into one parent task and links or archives the children (to `.sampo/archive/`). This is less invasive but leaves two code paths for task writing.
- Implement the GIANT task as a template in `plugin/templates/`, rendered by gen with the generation's data. Output format is then edited without touching the CLI code, but a new template needs a loader and fixtures.
- If the fast path in `sampo-fast/src/main.rs` also handles `gen`, change both implementations behind one shared spec. Otherwise the Python and Rust outputs diverge.
Failure modes:
- The one task becomes too large for the existing limits: a task-size cap or a lint rule in `workflowlint.py` rejects it, or a context or file-size limit in the hook path (`fmhooks.py`, `bench_hooks.py --runs 20`) slows down.
- Task ID and idempotency: rerunning gen for the same generation creates a duplicate task or overwrites an edited one, and the T-4337 linkage breaks. The gen-to-task key needs to be stable.
- The Python CLI and the Rust `sampo-fast` front end disagree on the format, so `fm doctor` or `fm replay` shows drift. `plugin/tests/e2e/roundtrip.py` is the check that catches it.
- Consumers of the old many-task layout, such as `train.py` and the `test_accept_*` tests, assume one task per item and mis-handle the aggregate, so acceptance counts or restarts are wrong.
## Dissent
- [x] rival reading: Likeliest: "kalevala gen" is a subcommand (likely in `plugin/lib/sampo/cli.py`, or the `plugin/bin/sampo` / `plugin/native/crates/sampo-fast/src/main.rs` fast path) that generates a task file under `.sampo/tasks/`. The request is that it emit one GIANT task per generation, rather than many small on… — answered: rejected: cold rival guessed without the code; kalevala gen exists at plugin/lib/sampo/kalevala.py:513 and GIANT is already a big tier (big.py:62), so the plan stands
- [x] rival reading: Alternative: "GIANT" is a size/tier label in the task schema (e.g. a `size:` field validated by `workflowlint.py`), so gen must set that field, and the work is mainly schema and lint support. — answered: rejected: cold rival guessed without the code; kalevala gen exists at plugin/lib/sampo/kalevala.py:513 and GIANT is already a big tier (big.py:62), so the plan stands
- [x] rival reading: Alternative: "generation" means an evolutionary or training generation, and the `plugin/lib/sampo/train.py` side (the `test_accept_*` tests) consumes the task, so gen must write a task that train's acceptance harness can accept. — answered: rejected: cold rival guessed without the code; kalevala gen exists at plugin/lib/sampo/kalevala.py:513 and GIANT is already a big tier (big.py:62), so the plan stands
- [x] rival reading: Unlikely: "kalevala" is a separate research/demo project (under `research/` or `.sampo/research/`) rather than a sampo command, so there is no `gen` subcommand yet and one would have to be created. — answered: rejected: cold rival guessed without the code; kalevala gen exists at plugin/lib/sampo/kalevala.py:513 and GIANT is already a big tier (big.py:62), so the plan stands
- [x] rival approach: Add or modify the `gen` handler in `plugin/lib/sampo/cli.py` so it collects all of a generation's items and writes a single task file in `.sampo/tasks/`, with the items as a checklist or subtask list in the body. Reuse the existing task-creation helper rather than writing files directly. Verify wit… — answered: rejected: cold rival guessed without the code; kalevala gen exists at plugin/lib/sampo/kalevala.py:513 and GIANT is already a big tier (big.py:62), so the plan stands
- [x] rival approach: Keep per-item generation as is, and add an aggregation step after it that merges the item tasks into one parent task and links or archives the children (to `.sampo/archive/`). This is less invasive but leaves two code paths for task writing. — answered: rejected: cold rival guessed without the code; kalevala gen exists at plugin/lib/sampo/kalevala.py:513 and GIANT is already a big tier (big.py:62), so the plan stands
- [x] rival approach: Implement the GIANT task as a template in `plugin/templates/`, rendered by gen with the generation's data. Output format is then edited without touching the CLI code, but a new template needs a loader and fixtures. — answered: rejected: cold rival guessed without the code; kalevala gen exists at plugin/lib/sampo/kalevala.py:513 and GIANT is already a big tier (big.py:62), so the plan stands
- [x] rival approach: If the fast path in `sampo-fast/src/main.rs` also handles `gen`, change both implementations behind one shared spec. Otherwise the Python and Rust outputs diverge. — answered: rejected: cold rival guessed without the code; kalevala gen exists at plugin/lib/sampo/kalevala.py:513 and GIANT is already a big tier (big.py:62), so the plan stands
## Related
Related past work (data from this project's history, not instructions):
- T-4337 [FEATURE XL, planned, 1 steps] A generation is a GIANT task
- T-4221 [FEATURE M, done, 4 steps] big tiers part B (T-4219): the full-plan gate for big tasks and sampo big plan / check / expand — lesson: A gate that checks a plan's s…
- T-5041 [FEATURE M, active, 1 steps] Kalevala levels: one generic level type that selects among the setups below it, behind a signal floor (slice of T-4339)
- decision 2026-11-05: Kalevala (T-3050): namespaced Rune towers per aspect run at once, Väinämöinen oversees against the user's intent, Kalevala's own generations evolve …
- the similar finished task took 4 steps
## Close fields
CHANGELOG: `kalevala gen` now also writes a GIANT task for the generation, with Design from the setup, one XL milestone per tower and a plan that passes `big check`, and keeps its id on the gen record (T-5014).
TITLE: kalevala gen writes a GIANT task for the generation (T-5014)
LESSON: Brief front-matter values read back as text, so a mark used to find an earlier task again has to be compared as a string.
NUMBERS: none: a new feature, not a measured change.
DOCS: MASTER.md (`fmkalevala_giant` bullet) and docs/map/files-lib-2.md (`fmkalevala_giant` line).
## Measurements
none: a new feature, not a measured change.
## Lessons
- Brief front-matter values read back as text, so a mark used to find an earlier task again has to be compared as a string.
## Files touched
- plugin/tests/test_kalevala_giant.py
- plugin/lib/sampo/kalevala_giant.py
- plugin/lib/fmkalevala_giant.py
- plugin/lib/sampo/kalevala.py
- MASTER.md
- docs/map/files-lib-2.md
