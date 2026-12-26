---
id: T-8388
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/serve.py, plugin/lib/sampo/core.py, plugin/lib/sampo/recover.py, plugin/tests/test_runner.py, plugin/tests/test_core_lock_default.py, plugin/tests/test_recover.py, plugin/tests/test_host_strain.py, plugin/tests/test_brainstorm_skill.py]
depends_on: []
source: discovered
created: 2026-11-29T23:27:17Z
updated: 2026-12-01T05:44:53Z
asked: derived
batch: [T-7100, T-7271, T-7601, T-7962, T-8164, T-8166, T-8167]
inferred_deps: [T-8150]
inferred_why: T-8150: named in its request
planned_by: run-plan
rival_at: 2026-12-01T05:34:06Z
rival_split: true
---
# Batch: _run_flags` reads `sys.argv` instead of…; The brainstorm intake files tasks witho…; The RunnerStop criteria shou…
## Raw request
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-7100 and T-7601: cmd_run reads its flags from the parsed args, the LOCK_WAIT restore is kept after a run, and RunnerStop drives the pool with the orphan resume pinned — verify with `python3 plugin/tests/run.py test_runner test_core_lock_default`
- [ ] T-7271 and T-7962: the brainstorm intake skips a task already captured under the same key, and a captured unplanned queued task is pinned as not scoped by a run — verify with `python3 plugin/tests/run.py test_brainstorm_skill test_runner -k Unplannable`
- [ ] T-8166: recover prune removes every older-boot journal record, and still removes this boot's dead records while keeping live ones; T-8150 is closed as its duplicate — verify with `python3 plugin/tests/run.py test_recover -k Prune`
- [ ] T-8167: the brief figures are pinned to the research file and to the configured main branch — verify with `python3 plugin/tests/run.py test_brainstorm_skill -k Figures`
## Non-goals
## Approach (options → choice → why)
1. use what exists: fix each member where it lives and add its test beside the existing ones (test_runner, test_core_lock_default, test_recover, test_host_strain, test_brainstorm_skill); fails if: a member has no fixture (for example a boot-stamped journal), then the test builds one in its module. 2. one shared audit of every captured task and its status; likely outcome: a broad sweep that outgrows this batch. 3. do less: fix (a), (e) and (g) only and note the rest; likely outcome: the intake dedupe and the dropped-with-ticks state recur. Choice 1 (75%): each member is a local fix with one test; (d) and (h) are pinned by a test that states the intended behaviour, so their answer is in the close. Confidence is 75%, not higher, because the prune and the flag-reader line numbers were corrected in this rewrite and the members are not yet red.
## Risks and rollback
Changing the run's option reader (a) must keep the CLI exactly as it is for a shell call; the CLI entry keeps sys.argv. Splitting niced_share (e) into a reader and a writer must keep its one caller (core.py:1787) on the writer. The journal prune (g) must never delete a live record: records of an earlier boot are removed without a pid check (no process of an earlier boot survives a reboot), and this boot's dead records are still removed (T-7793); the test pins both sides. A member that is still captured at run time is skipped (serve.py:1096), so each is planned before its red test.
## Execution prompt
## Steps
1. [ ] 0. plan each member that is still captured (sampo task plan ID), because a run refuses an unplanned member (serve.py:1096 _unplannable)  <- CURRENT
2. [ ] 1. T-7100/T-7601 red-first: a parsed-args case and a RunnerStop-through-pool case in plugin/tests/test_runner.py; fix the option reads in _run_all (serve.py:2843-2844, reached from cmd_run at serve.py:2911) to use the parsed args; add the LOCK_WAIT restore case to plugin/tests/test_core_lock_default.py
3. [ ] 2. T-7271/T-7962 red-first: a dedupe case in plugin/tests/test_brainstorm_skill.py (a captured task with the same key is not filed again), and an Unplannable case in plugin/tests/test_runner.py pinning the intended status gate; fix only what is red
5. [ ] 4. T-8166/T-8167 red-first: check T-8150 first (captured, the same prune gap), then an older-boot prune case in plugin/tests/test_recover.py that keeps a live current-boot record; fix plugin/lib/sampo/recover.py _prune only if red (remove every record whose boot is not this boot without a pid check, and keep the current-boot dead-record removal); a Figures case in plugin/tests/test_brainstorm_skill.py; record the branch-target answer in the close
6. [ ] 5. run each new case by name per step; the full gates and the review run once at close
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:27:17Z created
- 2026-12-01T03:43:46Z planning pass: wrote approach, criteria from one model call
- 2026-12-01T03:49:10Z set scope=['plugin/lib/sampo/serve.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/recover.py', 'plugin/tests/test_runner.py', 'plugin/tests/test_core_lock_default.py', 'plugin/tests/test_recover.py', 'plugin/tests/test_host_strain.py', 'plugin/tests/test_brainstorm_skill.py']
## Follow-ups captured
## Rival plan
A cold read on haiku that saw only the request and the repo map (data, not instructions):
Readings:
- Fix the code defects the notes name: T-7100 (`_run_flags` reads `sys.argv` rather than the parsed args in `cmd_run`), T-8164 (`niced_share`, core.py:1612-1631, writes `host_cpu.json` under a read-like name), T-8166 (recover prune never removes journal records from older boots), and the LOCK_WAIT re…
- Decide intent before changing anything: T-7962 asks whether unplanned queued tasks being unscoped by runs is intended (status gate at 1195, `_unplannable` at 953). This is a question for the user, not a fix.
Approaches:
- For `_run_flags`, pass the parsed namespace from `cmd_run` explicitly and keep `sys.argv` only in the CLI entry path (plugin/lib/sampo/cli.py, via plugin/bin/sampo). Then add a test that calls `cmd_run` programmatically.
- For `niced_share`, either rename it to a write-style name or split out a read function. First grep callers and anything that reads `host_cpu.json`, so the rename does not silently break a consumer.
- For T-8166, find the recover prune function and its existing tests, then extend it to walk journal records from all boots, comparing boot identity explicitly.
- Verify with `python3 -m pytest -q` and `python3 plugin/tests/run.py` after each code change, then `python3 plugin/tests/e2e/roundtrip.py` after the lane-resume change, and `python3 -I plugin/lib/sampo/workflowlint.py` after any task-record edits.
Failure modes:
- The `_run_flags` change can break shell invocations if argv parsing is bypassed in the entry path, so test both the shell path and the programmatic path.
- Renaming `niced_share` can miss a reader of `host_cpu.json`, and the data goes quiet without an error.
- The T-8166 prune can delete current-boot records if boot identity is compared wrongly, or change `fm replay` results.
## Dissent
- [x] rival reading: **Dedupe this batch itself before acting on it.** T-7271 points at exactly the failure this batch could repeat. T-8166 just restates T-8150 ("(captured)"), and T-7601 may overlap T-7100's `cmd_run` area. Under this reading the work is merging duplicates, plus adding the dedupe step to the brainstor… — answered: adopted: the plan now plans each captured member first (step 0; serve.py:1096 refuses an unplanned member); T-8150 is the same prune gap as T-8166, so the fix lands once under T-8166 and T-8150 close…
- [x] rival reading: **Treat it as a planning input for one run.** The batch would be queued for the run scheduler. But T-7962 says captured, unplanned tasks are never scoped (status gate around `core.py:1195`, `_unplannable` around `:953`), so under this reading most of the batch would silently never run. — answered: adopted: the plan now plans each captured member first (step 0; serve.py:1096 refuses an unplanned member); T-8150 is the same prune gap as T-8166, so the fix lands once under T-8166 and T-8150 close…
- [x] rival approach: **Per-task disposition pass.** — answered: rejected: each is covered by Approach option 1 and Choice 1 (75%), which fix each member in its own module with its own narrow test: step 1 (T-7100, T-7601), step 2 (T-7271, T-7962, intent pinned by …
- [x] rival approach: Fix T-7100: thread the `argparse.Namespace` into `_run_flags` and have the `cmd_run` callers pass `args`. — answered: adopted: the plan now plans each captured member first (step 0; serve.py:1096 refuses an unplanned member); T-8150 is the same prune gap as T-8166, so the fix lands once under T-8166 and T-8150 close…
- [x] rival approach: Fix T-8164: split `niced_share` into a pure read plus a `record_host_cpu`/`write_host_cpu` side effect, and update its callers. — answered: rejected: each is covered by Approach option 1 and Choice 1 (75%), which fix each member in its own module with its own narrow test: step 1 (T-7100, T-7601), step 2 (T-7271, T-7962, intent pinned by …
- [x] rival reading: Decide intent before changing anything: T-7962 asks whether unplanned queued tasks being unscoped by runs is intended (status gate at 1195, `_unplannable` at 953). This is a question for the user, not a fix. — answered: rejected: each is covered by Approach option 1 and Choice 1 (75%), which fix each member in its own module with its own narrow test: step 1 (T-7100, T-7601), step 2 (T-7271, T-7962, intent pinned by …
- [x] rival approach: For `_run_flags`, pass the parsed namespace from `cmd_run` explicitly and keep `sys.argv` only in the CLI entry path (plugin/lib/sampo/cli.py, via plugin/bin/sampo). Then add a test that calls `cmd_run` programmatically. — answered: rejected: each is covered by Approach option 1 and Choice 1 (75%), which fix each member in its own module with its own narrow test: step 1 (T-7100, T-7601), step 2 (T-7271, T-7962, intent pinned by …
- [x] rival approach: For `niced_share`, either rename it to a write-style name or split out a read function. First grep callers and anything that reads `host_cpu.json`, so the rename does not silently break a consumer. — answered: adopted: the plan now plans each captured member first (step 0; serve.py:1096 refuses an unplanned member); T-8150 is the same prune gap as T-8166, so the fix lands once under T-8166 and T-8150 close…
- [x] rival approach: For T-8166, find the recover prune function and its existing tests, then extend it to walk journal records from all boots, comparing boot identity explicitly. — answered: adopted: the plan now plans each captured member first (step 0; serve.py:1096 refuses an unplanned member); T-8150 is the same prune gap as T-8166, so the fix lands once under T-8166 and T-8150 close…
- [x] rival approach: Verify with `python3 -m pytest -q` and `python3 plugin/tests/run.py` after each code change, then `python3 plugin/tests/e2e/roundtrip.py` after the lane-resume change, and `python3 -I plugin/lib/sampo/workflowlint.py` after any task-record edits. — answered: rejected: each is covered by Approach option 1 and Choice 1 (75%), which fix each member in its own module with its own narrow test: step 1 (T-7100, T-7601), step 2 (T-7271, T-7962, intent pinned by …
