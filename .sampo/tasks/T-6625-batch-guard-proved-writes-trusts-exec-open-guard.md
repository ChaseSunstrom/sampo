---
id: T-6625
type: SECURITY
tier: M
status: active
priority: normal
scope: [plugin/lib/fmguard.py, plugin/tests/test_guard_exec_vectors.py, plugin/tests/fixtures/guard_evasions.jsonl, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-11-26T01:49:45Z
updated: 2026-12-03T20:59:51Z
asked: derived
batch: [T-3205, T-4740]
planned_by: run-plan
rival_at: 2026-11-29T14:58:25Z
rival_split: true
plan_verify: [python3 -m pytest plugin/tests/test_guard_exec_vectors.py -q, python3 -m pytest plugin/tests/test_guard_evasions.py plugin/tests/test_guard.py -q, python3 plugin/tests/run.py]
lane_branch: worktree-wf_ad56f92a-023-86
base: 6cb83238f2204ea6dea7cc00345ed47f287f7c07
base_tree: 9381bab070d3d04095d05110147c9a544f58992e
predict_minutes: 43
predict_attempts: 1
plan0_at: 2026-11-29T16:42:44Z
plan0_scope: [plugin/lib/fmguard.py, plugin/tests/test_guard_exec_vectors.py, plugin/tests/fixtures/guard_evasions.jsonl]
builder_model: haiku
review_tree: f43847bc16ad
ptier: risky
ptier_why: SECURITY; sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard_exec_values.py, plugin/tests/test_guard_exec_vectors.py; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard_exec_values.py, plugin/tests/test_guard_exec_vectors.py
verified: strong
unproven: [meaning]
pilot_tip: d7218bb8a4af2c93f4d4fa0416d131fd9bec44db
pilot_inputs: 812fb95094f8fbbd1247ecd14dacaefe73919370d1856d26179d9fea1acbf518
pilot_code: a17b29229de6
pilot_ok: []
pilot_reason: reviewed at d7218bb8a4af, changes needed: waiting for the builder's next commit
pilot_started: 1795976410
resolves: [changes_asked@2026-11-29T18:20:10Z, changes_asked@2026-11-29T18:27:11Z]
pilot_for: 2026-11-30T18:08:52Z
changes_asked: ad5acbcb0d0d153bb
changes_asked_at: 2026-12-02T00:59:33Z
changes_asked_tree: 86b225dd50ec
pilot_done_at: 2026-12-01T02:21:08Z
pilot_exc_tip: c3b5f3145b6a3a4205bb67ee78a67ce1bd990572
pilot_exc_tries: 1
pilot_exc_code: c6d3dc977504
pilot_exc_at: 2026-12-01T22:07:00Z
resolve_reported: cap
pilot_done_for: 2026-11-30T18:08:52Z
pilot_done_tip: d7218bb8a4af2c93f4d4fa0416d131fd9bec44db
pilot_outcome: exception
parked_tip: 3067b9d93f797d3318d592bda8b649af81584a7d
parked_for: T-9494
dead_ask_said: e481f370dfc1f1081c1e4c6e07358d4ae8efdebd
run_kept: ~/.claude/foreman.lanes/T-6625
resume_model: sonnet
resume_why: the lane pilot left it at 'changes needed: waiting for the builder's next commit'; the pilot's findings: reviewed at d7218bb8a4af, changes needed: waiting for the builder's next commit
builder: 2026-12-03T05:00:12Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane: ~/.claude/foreman/.claude/worktrees/wf_ad56f92a-023-86
base_note: Calibration: this plan states Choice 60% where SECURITY M closes (108) held on the first finish 95% of the time: 35 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
lane_started: 2026-12-03T06:15:49Z
reviewed_tip: 07357aea787e322d1c4b16fb5bafbe3cc3faeaa6
accepted_tip: 07357aea787e322d1c4b16fb5bafbe3cc3faeaa6
accepted_at: 1796331591.3
---
# Batch: Guard: _proved_writes trusts exec(open(…; Guard follow-ups from T-4736's review: …
## Raw request
> T-3205: guard: _proved_writes trusts exec(open(path).read()) inside a heredoc fed to python, so code read from a scratch file runs unexamined and can write anywhere (seen in T-2261's replay: a fed heredoc exec'ing a file and writing meta.json was allowed)
> T-4740: Guard follow-ups from T-4736's review: judge computed-path writes in interpreter code with a task active too; move the open() opener and positional-argument gate from a regex to the AST walk; a proc-folder secret path assembled from several variables passes the literal-text gate; builtins.open, dbm.open and io.FileIO are not seen as writers
## Interpretation
Reading 1: do T-3205, T-4740 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6625. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-3205: Guard: _proved_writes trusts exec(open(path).read()) inside a heredoc fed to python, so… works — verify with `python3 plugin/tests/run.py test_guard -k ExecOpen`
- [x] T-4740: Guard follow-ups from T-4736's review: judge computed-path writes in interpreter code… works — verify with `python3 plugin/tests/run.py test_guard -k ComputedPath`
## Non-goals
## Approach (options → choice → why)
1. use what exists: extend the existing AST walk in the guard to judge open() openers and positional arguments, and to treat exec of a file read as code to examine, so computed paths in interpreter code are judged with a task active. Likely outcome: covers the T-3205 exec-of-file case and the T-4740 AST items together, but fails if: exec of a string assembled at runtime cannot be resolved statically, so some writes stay unexamined. 2. evaluate the exec argument to learn the path before judging it: run the argument in a sandbox and check the result. Fails if: evaluating untrusted code in the guard breaks the rule against running code from scratch files and adds a new attack surface. 3. deny exec, eval and open in any heredoc fed to python while a task is active. Likely outcome: blocks the T-2261 replay pattern and any computed-path write, but breaks legitimate heredocs that other tasks rely on, and fails the normal gate runs for those tasks. 4. do less: fix only the T-3205 exec(open(path).read()) case and leave the four T-4740 items for a later batch. Likely outcome: a small diff, but builtins.open, dbm.open and io.FileIO remain unseen as writers, so the guard stays open. Choice 1 (60%): it closes the T-3205 case and most of T-4740 with the AST walk the guard already uses, without running untrusted code or banning valid heredocs. The 40% risk is runtime-built exec strings, which need a separate, explicit denial rule.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_guard_sampo.py, plugin/tests/test_guard.py, plugin/lib/sampo/hooks.py, CHANGELOG.md, plugin/tests/test_guard_overrefusal.py; past FIXes T-3538.
## Execution prompt
## Steps
1. [x] T-3205: Guard: _proved_writes trusts exec(open(path).read()) inside a heredoc fed to python, so…
2. [x] T-4740: Guard follow-ups from T-4736's review: judge computed-path writes in interpreter code…
## Resume here
<!-- auto -->
- 2026-11-30T16:53:34Z steps 2/2 done
- git: foreman/T-6625; 3 uncommitted: CHANGELOG.md, plugin/lib/fmguard.py, plugin/tests/test_guard_exec_vectors.py
- ruled out: none yet
- ruled out: the path walk (quoted path is found), the early return (has_write_arg False is the cause). Fix: per-call write set (dbm: wcn). Test bug: json.dumps({}) braces …
- ruled out: the test expectations (they pin refusals of Sampo code)
- failures met: e.g.: sampo edit; assertionerror
## Docs impact
none: guard behaviour documented in code docstrings
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_guard -k ExecOpen` → exit 0 · Ran 4 tests in 8.3s (1 jobs, 16 at a time; slowest: ExecOpenSource 0s; cpu 1.3 s; waited 6 s of 8 s wall for a slot (78%), 6 s summed over jobs) / OK [ran] [tree dbf6831f68b4] [world c30dcdb9a4] (2026-11-29T17:04:02Z)
- (step 2) `python3 plugin/tests/run.py test_guard -k ComputedPath` → exit 0 · Ran 4 tests in 2.0s (1 jobs, 16 at a time; slowest: ComputedPathWrites 0s; cpu 1.3 s) / OK [ran] [tree dbf6831f68b4] [world c30dcdb9a4] (2026-11-29T17:04:05Z)
- (step 1) `python3 plugin/tests/run.py test_guard_exec_vectors -k ExecOpen` → exit 0 · Ran 4 tests in 1.9s (1 jobs, 16 at a time; slowest: ExecOpenSource 0s; cpu 1.3 s) / OK [ran] [tree 009bfba3b344] [world c30dcdb9a4] (2026-11-29T17:39:51Z)
- (step 1) `python3 plugin/tests/run.py test_guard_exec_vectors -k AliasedExecAndOpeners` → exit 0 · Ran 7 tests in 2.0s (1 jobs, 16 at a time; slowest: AliasedExecAndOpeners 0s; cpu 1.3 s) / OK [ran] [tree 009bfba3b344] [world c30dcdb9a4] (2026-11-29T17:39:54Z)
- (step 1) `python3 plugin/tests/run.py test_guard_exec_vectors -k ExecAsValueAndSplats` → exit 0 · Ran 4 tests in 4.3s (1 jobs, 16 at a time; slowest: ExecAsValueAndSplats 0s; cpu 1.3 s) / OK [ran] [tree 009bfba3b344] [world c30dcdb9a4] (2026-11-29T17:40:00Z)
- (step 2) `python3 plugin/tests/run.py test_guard_exec_vectors -k ComputedPath` → exit 0 · Ran 4 tests in 2.2s (1 jobs, 16 at a time; slowest: ComputedPathWrites 0s; cpu 1.3 s) / OK [ran] [tree 009bfba3b344] [world c30dcdb9a4] (2026-11-29T17:40:03Z)
- (audit adversary) `second reviewer pass plus probes of each claimed bypass (shelve no flag, map(exec), __import__ builtins exec, dbm/FileIO splats, exec.__call__, [exec][0])` → fixed: all six refused or judged; controls (literal exec, re.compile value, getattr print) pass [tree 009bfba3b344] (2026-11-29T17:40:08Z)
- (audit maintainer) `second reviewer pass on the diff: from-import shadow of compile, non-literal open mode, _exec_names/_open_names structure` → from-import shadow kept refused by decision; non-literal mode kept by decision; no new maintainability defects [tree 009bfba3b344] (2026-11-29T17:40:09Z)
- (audit intent) `T-3205 and T-4740 requests checked against the change: exec of file or built code refused, open-family writes judged by AST, /proc secrets joined` → met for the requested cases; residuals logged: env-computed path, _DYNAMIC/_BY_NAME siblings, from os import remove (T-8109) [tree 009bfba3b344] (2026-11-29T17:40:28Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k ExecOpen` → exit 0 · Ran 4 tests in 2.6s (1 jobs, 16 at a time; slowest: ExecOpenSource 0s; cpu 1.3 s) / OK [ran] [tree 009bfba3b344] [world c30dcdb9a4] (2026-11-29T17:40:48Z)
- (ac 2) `python3 plugin/tests/run.py test_guard -k ComputedPath` → exit 0 · Ran 4 tests in 2.1s (1 jobs, 16 at a time; slowest: ComputedPathWrites 0s; cpu 1.3 s) / OK [ran] [tree 009bfba3b344] [world c30dcdb9a4] (2026-11-29T17:40:48Z)
- (audit intent) `second reviewer pass; probes of each claimed bypass; guard suites test_guard test_guard_pipes test_guard_exec_vectors: 257 run in-slice, only PluginChanges and DataPythonAfter red (pre-existing on trunk)` → requested T-3205 and T-4740 cases refused; residuals logged [tree 009bfba3b344] (2026-11-29T17:40:48Z)
- (audit adversary) `second reviewer pass; probes of each claimed bypass; guard suites test_guard test_guard_pipes test_guard_exec_vectors: 257 run in-slice, only PluginChanges and DataPythonAfter red (pre-existing on trunk)` → six bypasses probed, all refused now; controls pass [tree 009bfba3b344] (2026-11-29T17:40:48Z)
- (audit maintainer) `second reviewer pass; probes of each claimed bypass; guard suites test_guard test_guard_pipes test_guard_exec_vectors: 257 run in-slice, only PluginChanges and DataPythonAfter red (pre-existing on trunk)` → from-import shadow and non-literal mode kept refused by decision [tree 009bfba3b344] (2026-11-29T17:40:48Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 834c389f9094] (2026-11-29T17:53:02Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 834c389f9094] (2026-11-29T17:53:02Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 3368631b6825] (2026-11-29T18:00:19Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k ExecOpen` → exit 0 · Ran 4 tests in 7.2s (1 jobs, 16 at a time; slowest: ExecOpenSource 0s; cpu 6.5 s) / OK [ran] [tree 3368631b682551c1795cabb4df126a6588159467] [world c30dcdb9a4] (2026-11-29T18:09:34Z)
- (ac 2) `python3 plugin/tests/run.py test_guard -k ComputedPath` → exit 0 · Ran 4 tests in 1.7s (1 jobs, 16 at a time; slowest: ComputedPathWrites 0s; cpu 1.3 s) / OK [ran] [tree 3368631b682551c1795cabb4df126a6588159467] [world c30dcdb9a4] (2026-11-29T18:09:34Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree 3368631b6825] (2026-11-29T18:10:18Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k ExecOpen` → exit 0 · Ran 7 tests in 5.2s (1 jobs, 16 at a time; slowest: ExecOpenSource 0s; cpu 5.0 s) / OK [ran] [tree 7bf1b4fd9f0466423c6339bca94617ed547de259] [world c30dcdb9a4] (2026-11-29T18:13:31Z)
- (ac 2) `python3 plugin/tests/run.py test_guard -k ComputedPath` → exit 0 · Ran 4 tests in 1.2s (1 jobs, 16 at a time; slowest: ComputedPathWrites 0s; cpu 1.0 s) / OK [ran] [tree 7bf1b4fd9f0466423c6339bca94617ed547de259] [world c30dcdb9a4] (2026-11-29T18:13:31Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 7bf1b4fd9f04] (2026-11-29T18:19:55Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 7bf1b4fd9f04] (2026-11-29T18:23:27Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 7bf1b4fd9f04] (2026-11-29T18:23:27Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 7bf1b4fd9f04] (2026-11-29T18:23:27Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k ExecOpen` → exit 0 · Ran 15 tests in 2.4s (3 jobs, 16 at a time; slowest: ExecOpenValuesAndSplats 0s, ExecOpenHeredocForms 0s, ExecOpenSource 0s; cpu 1.8 s) / OK [ran] [tree 0c49e3cf045bdfc707907266f04275eff20319b1] [world c30dcdb9a4] (2026-11-29T18:38:50Z)
- (ac 2) `python3 plugin/tests/run.py test_guard -k ComputedPath` → exit 0 · Ran 15 tests in 1.9s (3 jobs, 16 at a time; slowest: ComputedPathWrites 0s, ComputedPathAliasedOpeners 0s, ComputedPathFoundByAst 0s; cpu 1.7 s) / OK [ran] [tree 0c49e3cf045bdfc707907266f04275eff20319b1] [world c30dcdb9a4] (2026-11-29T18:38:50Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 0c49e3cf045b] (2026-11-29T18:43:54Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 0c49e3cf045b] (2026-11-29T18:43:55Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 0c49e3cf045b] (2026-11-29T18:43:55Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 0c49e3cf045b] (2026-11-29T18:46:24Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 0c49e3cf045b] (2026-11-29T18:46:25Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 8e9b03a2ce52] (2026-11-29T18:55:47Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 8e9b03a2ce52] (2026-11-29T18:55:49Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 8e9b03a2ce52] (2026-11-29T18:55:49Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k ExecOpen` → exit 0 · Ran 19 tests in 61.4s (4 jobs, 16 at a time; slowest: ExecOpenHeredocForms 8s, ExecOpenSource 6s, ExecOpenValuesAndSplats 5s; cpu 9.4 s; waited 20 s of 61 s wall for a slot (33%), 68 s summed over jobs) / OK [ran] [tree 8e9b03a2ce5222142139e7757c0b6fa9d5d0fea0] [world c30dcdb9a4] (2026-11-29T19:26:48Z)
- (ac 2) `python3 plugin/tests/run.py test_guard -k ComputedPath` → exit 0 · Ran 15 tests in 68.2s (3 jobs, 16 at a time; slowest: ComputedPathFoundByAst 4s, ComputedPathWrites 4s, ComputedPathAliasedOpeners 3s; cpu 8.7 s; waited 20 s of 68 s wall for a slot (29%), 58 s summed over jobs) / OK [ran] [tree 8e9b03a2ce5222142139e7757c0b6fa9d5d0fea0] [world c30dcdb9a4] (2026-11-29T19:26:48Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 990a41550834] (2026-11-29T20:04:11Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 990a41550834] (2026-11-29T20:04:13Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree ed7b21f9b2e7] (2026-11-29T21:03:39Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree ed7b21f9b2e7] (2026-11-30T04:53:20Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree ed7b21f9b2e7] (2026-11-30T04:53:23Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree ed7b21f9b2e7] (2026-11-30T16:30:28Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree ed7b21f9b2e7] (2026-11-30T16:30:28Z)
- (audit intent) `fm-reviewer haiku pass on the round-3 diff` → ACs met; CHANGELOG bullet is user-facing, kept (decided) [tree 811800fbe7d5] (2026-11-30T17:00:14Z)
- (audit adversary) `fm-reviewer haiku pass on the round-3 diff + probes through g.check` → 2 real gaps fixed test-first: computed /proc leaf (chr pieces, input leaf) and builtins namespace read by dict.get/attrgetter/__getattribute__ [tree 811800fbe7d5] (2026-11-30T17:00:19Z)
- (audit edge) `fm-reviewer haiku pass on the round-3 diff` → cd anywhere refused every non-stdlib import: now the folders the cd reaches are searched, unreadable or missing targets still refused; /proc/<pid> listing, status, self/fd stay allowed [tree 811800fbe7d5] (2026-11-30T17:00:20Z)
- (audit operator) `fm-reviewer haiku pass on the round-3 diff` → CHANGELOG names the visible change; no config or flag change [tree 811800fbe7d5] (2026-11-30T17:00:21Z)
- (audit maintainer) `fm-reviewer haiku pass on the round-3 diff` → renamed the placeholder to _PIECE after a clash with the shell _COMPUTED regex; known _str_const/_path_text duplication left (decided earlier) [tree 811800fbe7d5] (2026-11-30T17:00:22Z)
- (step 1) `python3 plugin/tests/run.py test_guard -k ExecOpen` → exit 0 · Ran 21 tests in 2.8s (4 jobs, 16 at a time; slowest: ExecOpenRunFlagsPipesAndParses 0s, ExecOpenSource 0s, ExecOpenHeredocForms 0s; cpu 1.9 s) / OK [ran] [tree 811800fbe7d5] [world c30dcdb9a4] (2026-11-30T17:30:33Z)
- (step 2) `python3 plugin/tests/run.py test_guard -k ComputedPath` → exit 0 · Ran 15 tests in 2.5s (3 jobs, 16 at a time; slowest: ComputedPathAliasedOpeners 0s, ComputedPathWrites 0s, ComputedPathFoundByAst 0s; cpu 1.8 s) / OK [ran] [tree 811800fbe7d5] [world c30dcdb9a4] (2026-11-30T17:30:36Z)
- (audit intent) `fm-reviewer haiku pass on the final diff + probes through g.check; 3 findings fixed test-first, guard modules rerun` → both ACs verified fresh (ExecOpen 21 OK, ComputedPath 15 OK); review findings all handled [tree c46db1ffa39d] (2026-11-30T17:37:17Z)
- (audit adversary) `fm-reviewer haiku pass on the final diff + probes through g.check; 3 findings fixed test-first, guard modules rerun` → computed /proc leaf and builtins namespace read by dict.get/attrgetter/__getattribute__ now refused (red then green) [tree c46db1ffa39d] (2026-11-30T17:37:17Z)
- (audit edge) `fm-reviewer haiku pass on the final diff + probes through g.check; 3 findings fixed test-first, guard modules rerun` → a cd now searches the folders it reaches instead of refusing every non-stdlib import; listing, status and self/fd reads stay allowed [tree c46db1ffa39d] (2026-11-30T17:37:17Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k ExecOpen` → exit 0 · Ran 21 tests in 2.8s (4 jobs, 16 at a time; slowest: ExecOpenHeredocForms 0s, ExecOpenSource 0s, ExecOpenRunFlagsPipesAndParses 0s; cpu 2.0 s) / OK [ran] [tree c46db1ffa39d2b4fc56289e31f203310306e8610] [world c30dcdb9a4] (2026-11-30T18:08:59Z)
- (ac 2) `python3 plugin/tests/run.py test_guard -k ComputedPath` → exit 0 · Ran 15 tests in 1.9s (3 jobs, 16 at a time; slowest: ComputedPathAliasedOpeners 0s, ComputedPathFoundByAst 0s, ComputedPathWrites 0s; cpu 1.7 s) / OK [ran] [tree c46db1ffa39d2b4fc56289e31f203310306e8610] [world c30dcdb9a4] (2026-11-30T18:08:59Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree c46db1ffa39d] (2026-11-30T18:18:44Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree c46db1ffa39d] (2026-11-30T18:18:45Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k ExecOpen` → exit 0 · Ran 21 tests in 38.2s (4 jobs, 16 at a time; slowest: ExecOpenRunFlagsPipesAndParses 5s, ExecOpenValuesAndSplats 4s, ExecOpenSource 4s; cpu 9.3 s) / OK [ran] [tree ba54498c33aab5601d9dc32b4732d498845c5c87] [world c30dcdb9a4] (2026-11-30T18:29:32Z)
- (ac 2) `python3 plugin/tests/run.py test_guard -k ComputedPath` → exit 0 · Ran 15 tests in 52.7s (3 jobs, 16 at a time; slowest: ComputedPathAliasedOpeners 5s, ComputedPathWrites 4s, ComputedPathFoundByAst 4s; cpu 8.6 s; waited 15 s of 53 s wall for a slot (28%), 20 s summed over jobs) / OK [ran] [tree ba54498c33aab5601d9dc32b4732d498845c5c87] [world c30dcdb9a4] (2026-11-30T18:29:32Z)
- (audit intent) `builder self-review at tip 3854277eab; lead check: trunk merged, criteria and repo-shape re-run in the lane` → ExecOpen 21 OK, ComputedPath 18 OK in the lane after merging foreman/build; exec of a file read or built code, builtins.open, io.open, codecs.open, runpy, importlib exec_module all refused [tree 7a2600b0f1a4] (2026-12-03T13:22:09Z)
- (audit adversary) `builder self-review at tip 3854277eab; lead check: trunk merged, criteria and repo-shape re-run in the lane` → adversary: read the fmguard diff and probed 22 vectors through g.check (exec(open), builtins.open, joined /proc leaf, rename/copy/pathlib/io/codecs writes, runpy, spec exec_module, computed head + tail); all refused or judged; residuals os.open fd write, env or argv path, pickle allowed identically on trunk (not regressions) [tree 7a2600b0f1a4] (2026-12-03T13:22:09Z)
- (audit edge) `builder self-review at tip 3854277eab; lead check: trunk merged, criteria and repo-shape re-run in the lane` → controls pass: plain heredoc print, open of /tmp scratch file for write, literal exec; no secfindings section for T-6625 [tree 7a2600b0f1a4] (2026-12-03T13:22:09Z)
- (audit intent) `builder self-review at tip 3854277eab; lead check: trunk merged (07357aea78), criteria and repo-shape re-run in the lane` → ExecOpen 21 OK, ComputedPath 18 OK; test_docs test_left_out test_fast_equiv OK (190 ran); exec of file read or built code, builtins/io/codecs opens refused [tree 3272ca742773] (2026-12-03T20:59:41Z)
- (audit adversary) `builder self-review at tip 3854277eab; lead check: trunk merged (07357aea78), criteria and repo-shape re-run in the lane` → adversary: fmguard diff read at tip; trunk merge since the audited tip adds only a CHANGELOG line; prior 22-vector probe (exec(open), builtins.open, joined /proc leaf, runpy, computed head/tail) all refused or judged; no secfindings section for T-6625 [tree 3272ca742773] (2026-12-03T20:59:42Z)
- (audit edge) `builder self-review at tip 3854277eab; lead check: trunk merged (07357aea78), criteria and repo-shape re-run in the lane` → controls pass: plain heredoc print, scratch-file write, literal exec; edge suites green in the lane [tree 3272ca742773] (2026-12-03T20:59:42Z)
## Log
- 2026-11-26T01:49:45Z created
- 2026-11-29T14:25:12Z planning pass: fill refused: T-6625: the written plan still has a gap: option 4, 5 in Approach has no likely outcome or failure mode
- 2026-11-29T14:56:38Z planning pass: wrote approach, criteria from one model call
- 2026-11-29T15:28:08Z planning pass: fill refused: the reply has no usable dissent
- 2026-11-29T16:42:30Z planning pass: wrote dissent from one model call
- 2026-11-29T16:42:35Z planning pass: scope plugin/lib/fmguard.py, plugin/tests/test_guard_exec_vectors.py, plugin/tests/fixtures/guard_evasions.jsonl
- 2026-11-29T16:42:42Z lane: ~/.claude/foreman.lanes/T-6625 on foreman/T-6625
- 2026-11-29T16:42:44Z focused
- 2026-11-29T16:42:44Z predicted from its closes: 43 min, 1 attempt(s)
- 2026-11-29T16:49:26Z hypothesis: the four guard edits (unknown exec refusal, AST write args, computed-path early return, joined /proc literals) make the new ExecOpen/ComputedPath tests pass without reds elsewhere; ruled out: none yet
- 2026-11-29T16:49:48Z hypothesis: dbm.open flags c/n write but _opens_for_reading reads any mode without w,a,x,+; ruled out: the path walk (quoted path is found), the early return (has_write_arg False is the cause). Fix: per-call write set (dbm: wcn). Test bug: json.dumps({}) braces break str.format in GuardCase.sub
- 2026-11-29T17:12:10Z hypothesis: the reviewer's bypasses (exec via alias/from-import/getattr; FileIO opener at index 3; dbm/shelve via import alias) are closed by name resolution in _exec_names/_open_names/_open_callee; probe C/D/A/B were allowed before
- 2026-11-29T17:40:28Z scope: plugin/tests/test_guard_exec_values.py was created for the new tests, then deleted at once (out of scope); its tests moved into test_guard_exec_vectors.py; the file is not in the tree
- 2026-11-29T17:41:14Z done
- 2026-11-29T17:41:25Z committed b600cdec0e (3 files)
- 2026-11-29T18:09:23Z fm run: its session returned; the lane pilot reviews it
- 2026-11-29T18:41:05Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-11-29T18:55:55Z lane pilot: changes needed: adversary, edge after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-29T18:57:20Z lane pilot: lane pilot resolve gave up on the changes the review asked for after 2 tries (causes: unknown, unknown): the lane waits for a person
- 2026-11-29T19:26:54Z lane pilot: reviewed at 6458c45d5f88, changes needed: waiting for the builder's next commit
- 2026-11-29T20:04:16Z lane pilot: changes needed: intent, adversary, edge after 3 fix rounds (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-29T20:23:45Z hypothesis: the new run-folder import refusal (_run_folder_import) caught Sampo's own imports and any cd command; fixed by excluding _fm_target names. Ruled out: the test expectations (they pin refusals of Sampo code)
- 2026-11-29T20:32:20Z hypothesis: FrictionFalseBlocks red is _run_folder_import's core finding outranking pipe-shell for a piped download; fix: report pipe-shell when a curl/wget pipe feeds the interpreter. Verify: rerun test_guard, test_guard_exec_vectors, test_guard_overrefusal
- 2026-11-29T21:03:40Z lane pilot: changes needed: adversary, edge, operator, maintainer after 3 fix rounds (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-29T21:52:30Z lane pilot: reviewed at 9e0618d448dd, changes needed: waiting for the builder's next commit
- 2026-11-30T03:36:59Z lane pilot: reviewed at 9e0618d448dd, changes needed: waiting for the builder's next commit
- 2026-11-30T04:27:12Z lane pilot: reviewed at 9e0618d448dd, changes needed: waiting for the builder's next commit
- 2026-11-30T05:23:28Z lane pilot: reviewed at 9e0618d448dd, changes needed: waiting for the builder's next commit
- 2026-11-30T06:17:45Z lane pilot: reviewed at 9e0618d448dd, changes needed: waiting for the builder's next commit
- 2026-11-30T07:08:32Z lane pilot: reviewed at 9e0618d448dd, changes needed: waiting for the builder's next commit
- 2026-11-30T08:04:34Z lane pilot: reviewed at 9e0618d448dd, changes needed: waiting for the builder's next commit
- 2026-11-30T12:15:37Z lane pilot: reviewed at 9e0618d448dd, changes needed: waiting for the builder's next commit
- 2026-11-30T14:29:36Z lane pilot: reviewed at 9e0618d448dd, changes needed: waiting for the builder's next commit
- 2026-11-30T16:25:25Z lane pilot: reviewed at 9e0618d448dd, changes needed: waiting for the builder's next commit
- 2026-11-30T16:46:45Z hypothesis: the 16:30 HIGH/MEDIUM findings (wrapper heredoc, @ path, + tail state write, % format /proc) are closed by: fail-closed python heredoc bodies, @+ in path class, tail-join to protected roots, %/.format/join folding in _path_text; probing each now
- 2026-11-30T16:49:04Z set scope=['plugin/lib/fmguard.py', 'plugin/tests/test_guard_exec_vectors.py', 'plugin/tests/fixtures/guard_evasions.jsonl', 'CHANGELOG.md']
- 2026-11-30T16:49:05Z scope: CHANGELOG.md added — operator finding asks the T-6625 line to name the heredoc widening
- 2026-11-30T17:37:42Z done
- 2026-11-30T17:37:56Z committed 3c25dad50c (2 files)
- 2026-11-30T18:08:52Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T18:29:38Z lane pilot: reviewed at d7218bb8a4af, changes needed: waiting for the builder's next commit
- 2026-11-30T19:11:45Z blocked: the lane pilot left it at 'changes needed: waiting for the builder's next commit'; open findings: +17 more findings (sampo task show T-6625); its andon: # ANDON: T-6625 review finding "intent MEDIUM: non-stdlib import refused as core" (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane); the pilot's findings: reviewed at d7218bb8a4af, changes needed: wa (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-11-30T19:15:25Z lane pilot: reviewed at d7218bb8a4af, changes needed: waiting for the builder's next commit
- 2026-11-30T20:49:08Z lane pilot: reviewed at d7218bb8a4af, changes needed: waiting for the builder's next commit
- 2026-12-01T00:06:21Z lane pilot: reviewed at d7218bb8a4af, changes needed: waiting for the builder's next commit
- 2026-12-01T01:30:12Z lane pilot: reviewed at d7218bb8a4af, changes needed: waiting for the builder's next commit
- 2026-12-01T02:21:08Z lane pilot: reviewed at d7218bb8a4af, changes needed: waiting for the builder's next commit
- 2026-12-01T17:56:11Z unblocked: a fixer takes up the lane's open review findings now; no pilot runs for it
- 2026-12-02T00:47:58Z follow-ups settled: f-afe9cfb5 x
- 2026-12-02T00:48:00Z follow-ups settled: f-bbcef2ff x
- 2026-12-02T00:48:02Z follow-ups settled: f-d9e69280 x
- 2026-12-02T00:48:04Z follow-ups settled: f-8f533008 x
- 2026-12-02T17:16:19Z blocked: the lane pilot left it at 'changes needed: waiting for the builder's next commit'; the pilot's findings: reviewed at d7218bb8a4af, changes needed: waiting for the builder's next commit (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-03T04:59:01Z lane removed: ~/.claude/foreman.lanes/T-6625 (branch foreman/T-6625 kept: not merged)
- 2026-12-03T04:59:16Z unblocked
- 2026-12-03T05:00:12Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6625.builder.md
- 2026-12-03T06:15:12Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_ad56f92a-023-86: its start point is now this checkout's (was 192a26ae4); work done in the other is not in this diff
- 2026-12-03T06:15:12Z focused
- 2026-12-03T06:15:40Z focused
## Follow-ups captured
- [x] FIX: FIX: Guard: a python run in the same command as a write of a .py into the run folder imports it unjudged (printf 'x=1' > scratch.py && python3 -c 'import scratch'); the folder is listed once at guard time (T-6625 audit, adversary, plausibl… (f-afe9cfb5 folded) — whole text: audits/T-6625.finding-afe9cfb5.md
- [x] FIX: FIX: Guard: the refusal for cd $X && python3 -c 'import yaml' says 'which the run folder holds' when the folder is unknown; separate message (T-6625 audit, edge; test at test_guard_exec_vectors.py:2042) (f-bbcef2ff folded)
- [x] PERFORMANCE: PERF: Guard: ast.parse runs per Bash command that contains python (_python_codes, _run_folder_import); measure with test_guard_latency before and after (T-6625 audit, operator) (f-d9e69280 folded)
- [x] CLEAN: CLEAN: Guard: _str_const/_path_text and _PY_FLAG/_PY_FLAG_LOOSE duplicate helpers; the _OPENER regex stays as a text fallback, so T-4740's regex-to-AST is partial (T-6625 audit, maintainer and intent) (f-8f533008 folded)
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: T-3205 means the task-active guard, most likely in `plugin/lib/fmguard.py` and invoked from `plugin/lib/sampo/hooks.py`, must not let `_proved_writes` treat `exec(open(path).read())` inside a `python` heredoc as safe; that shape dynamically loads code from a file and is therefore unprove…
- T-4740’s “computed-path writes” means Python writer calls whose path argument is an expression, not a literal string, must also be judged when a task is active; unknown/non-literal paths should not be skipped or auto-cleared.
- “proc-folder secret path assembled from several variables passes the literal-text gate” means the current secret-path check only matches constant path text; it must catch path ASTs that mix constants such as `/proc` with computed components like `Name`, `Call`, or format values.
- “move the `open()` opener and positional-argument gate from a regex to the AST walk” means writer detection should stop pattern-matching `open(` and instead recognize calls to `open`, `builtins.open`, `dbm.open`, and `io.FileIO`, including their positional/keyword path and mode arguments.
Approaches:
- In `plugin/lib/fmguard.py`, parse the Python heredoc body into an AST and add a rule to `_proved_writes`: any `exec`, `eval`, or `compile` call whose source expression is a file read, such as `open(path).read()` or `Path(path).read_text()`, makes the command unproven under an active task, so T-2261…
- Replace the regex `open()`/positional-argument gate with an AST visitor that marks a call as a writer when the callee is `open`, `builtins.open`, `dbm.open`, or `io.FileIO`; extract the path from `args[0]` or a `file`/`path` keyword and the mode from `args[1]` or `mode`, treating `w`, `a`, `x`, `+`…
- Add a path classifier to that AST walk: return a literal path only for constant strings/bytes and constant-only expressions such as constant `BinOp`, constant f-strings, `os.path.join`, or `PurePath`/`Path` joins; otherwise return computed for any `Name`, `Call`, `Attribute`, `Subscript`, or noncon…
- Tighten the secret/proc check at the path-AST level: if the path expression contains a constant `/proc`, `/proc/self`, or another known secret path fragment, mark the path sensitive even when other components are computed, so writes to assembled proc paths go through the same active-task denial/pol…
Failure modes:
- The AST rule treats `open(path).read()` as only a read, or only flags `exec` when the source is a literal string, so `exec(open('scratch.py').read())` still appears write-free and T-2261’s later `meta.json` write passes.
- The writer detector keeps relying on the old regex or only matches `Name('open')`, so `builtins.open`, `dbm.open`, `io.FileIO`, imported aliases, keyword-argument forms, or `open(file=..., mode=...)` are missed and `_proved_writes` returns no writes.
- Computed-path classification is too permissive: `'/proc/' + str(pid) + '/...'`, `os.path.join('/proc', var, '...')`, or `f'/proc/{x}/...'` is treated as merely non-literal and dropped instead of judged, letting proc-folder secret writes bypass the gate.
- `io.FileIO` and `dbm.open` are treated as writers only when a Python string mode is present, so flag constants like `O_WRONLY | O_CREAT`, implicit modes, or flag-only calls are missed; the guard sees no writer and allows the write.
## Dissent
- [x] rival reading: Likeliest: T-3205 means the task-active guard, most likely in `plugin/lib/fmguard.py` and invoked from `plugin/lib/sampo/hooks.py`, must not let `_proved_writes` treat `exec(open(path).read())` inside a `python` heredoc as safe; that shape dynamically loads code from a file and is therefore unprove… — answered: adopted: Choice 1 already treats exec of a file read as code to examine, so the T-2261 replay is judged rather than trusted; for: rival reading: Likeliest: T-3205 means the task-active guard, most li…
- [x] rival reading: T-4740’s “computed-path writes” means Python writer calls whose path argument is an expression, not a literal string, must also be judged when a task is active; unknown/non-literal paths should not be skipped or auto-cleared. — answered: adopted: computed-path writes must be judged with a task active, and Choice 1 extends the AST walk to cover them; for: rival reading: T-4740’s “computed-path writes” means Python writer calls whose p…
- [x] rival reading: “proc-folder secret path assembled from several variables passes the literal-text gate” means the current secret-path check only matches constant path text; it must catch path ASTs that mix constants such as `/proc` with computed components like `Name`, `Call`, or format values. — answered: adopted: the path classifier and the secret-path tightening catch proc paths built from several variables; for: rival reading: “proc-folder secret path assembled from several variables passes the lit…
- [x] rival reading: “move the `open()` opener and positional-argument gate from a regex to the AST walk” means writer detection should stop pattern-matching `open(` and instead recognize calls to `open`, `builtins.open`, `dbm.open`, and `io.FileIO`, including their positional/keyword path and mode arguments. — answered: adopted: moving the opener and positional-argument gate from regex to the AST walk is Choice 1’s core change; for: rival reading: “move the `open()` opener and positional-argument gate from a regex t…
- [x] rival approach: In `plugin/lib/fmguard.py`, parse the Python heredoc body into an AST and add a rule to `_proved_writes`: any `exec`, `eval`, or `compile` call whose source expression is a file read, such as `open(path).read()` or `Path(path).read_text()`, makes the command unproven under an active task, so T-2261… — answered: adopted: this is the exec/eval/compile rule Choice 1 installs; compile is included because it also runs source, and Path(...).read_text() is covered; runtime-built exec strings stay a residual risk, …
- [x] rival approach: Replace the regex `open()`/positional-argument gate with an AST visitor that marks a call as a writer when the callee is `open`, `builtins.open`, `dbm.open`, or `io.FileIO`; extract the path from `args[0]` or a `file`/`path` keyword and the mode from `args[1]` or `mode`, treating `w`, `a`, `x`, `+`… — answered: adopted: the AST visitor is how Choice 1 detects writers, replacing the regex gate; for: rival approach: Replace the regex `open()`/positional-argument gate with an AST visitor that marks a call as a…
- [x] rival approach: Add a path classifier to that AST walk: return a literal path only for constant strings/bytes and constant-only expressions such as constant `BinOp`, constant f-strings, `os.path.join`, or `PurePath`/`Path` joins; otherwise return computed for any `Name`, `Call`, `Attribute`, `Subscript`, or noncon… — answered: adopted: non-literal paths are classified as computed and never cleared, which is the behaviour Choice 1 needs; for: rival approach: Add a path classifier to that AST walk: return a literal path only…
- [x] rival approach: Tighten the secret/proc check at the path-AST level: if the path expression contains a constant `/proc`, `/proc/self`, or another known secret path fragment, mark the path sensitive even when other components are computed, so writes to assembled proc paths go through the same active-task denial/pol… — answered: adopted: a known secret fragment marks the path sensitive even when other components are computed, so assembled proc paths hit the same denial; for: rival approach: Tighten the secret/proc check at t…
## Related
Related past work (data from this project's history, not instructions):
- T-6626 [FIX M, blocked, 8 steps] Batch: Guard over-refusal: a fed python heredo…; The edit guard reads a comparison insid…; FIX: the guard calls a read-… — lesson: a pro…
- T-6797 [CLEAN M, blocked, 2 steps] Batch: Wrapper sets outside the guard drift fr…; fastbuild.corpus and test_fast_equiv ke… — lesson: a flag after any wrapper hides the…
- T-6632 [FEATURE M, done, 2 steps] Batch: MASTER.md and docs/map/*.md one-line en…; T-5513 part 2: shared registries confli… — lesson: A batch criterion that passes on th…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_guard.py, plugin/tests/test_guard_writer_index.py, plugin/tests/test_rename_scan.py
## Preflight
Changed in scope since this was planned (2026-11-26): CHANGELOG.md, plugin/lib/fmguard.py; re-ground the plan against them before editing
## Lessons
- a check keyed on exec-call nodes misses exec used as a value or reached via builtins; judge every reference, not only calls
## Files touched
- plugin/lib/fmguard.py
- plugin/tests/test_guard_exec_values.py
- plugin/tests/test_guard_exec_vectors.py
- CHANGELOG.md
