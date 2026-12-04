---
id: T-6166
type: SECURITY
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-23T04:17:31Z
updated: 2026-11-23T05:04:50Z
asked: derived
builder_model: haiku
base: ac31fc85a5809dbbe82d1b655f897595cba8e5a8
base_tree: 3ed8c7688949872b51dd27cafe55076b54bdadfc
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-11-23T04:18:26Z
plan0_scope: []
pilot_for: 2026-11-23T04:39:47Z
pilot_done_for: 2026-11-23T04:39:47Z
pilot_done_tip: e4d26bf280de209b818ab05f9f01359f9e030ba0
pilot_outcome: exception
review_tree: f3264cce0914
changes_asked: ac995f04e6b6d59aa
changes_asked_at: 2026-11-23T04:29:36Z
changes_asked_tree: f3264cce0914
builder_returned: 2026-11-23T04:39:47Z
reviewed_tip: e4d26bf280de209b818ab05f9f01359f9e030ba0
ptier: risky
ptier_why: SECURITY; sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard.py, os.system(, 1 left out; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard.py
accepted_tip: e4d26bf280de209b818ab05f9f01359f9e030ba0
accepted_at: 1795408857.7
lane_stop: merged 2026-11-23T04:50:27Z
verified: strong
unproven: [docs]
---
# Interpreter-code writes outside a confined lane, or into Claude Code settings, are refused: the guard's interpreter-write scan keeps only _GUARDED_BY_PATH and drops the confine category, so a builder's python -c open(path,'w') can write outside its lane
## Raw request
> Interpreter-code writes outside a confined lane, or into Claude Code settings, are refused: the guard's interpreter-write scan keeps only _GUARDED_BY_PATH and drops the confine category, so a builder's python -c open(path,'w') can write outside its lane
## Interpretation
An adversary review of T-5960 found that the guard's interpreter-write scan (fmguard.py near line 7056) keeps only the _GUARDED_BY_PATH categories (core, state-direct, credentials, plugin, brief). It drops confine, so a builder confined to its lane, whether launched as an Agent or headless, can write outside the lane with interpreter code (python3 -c "open('/elsewhere','w')"). That includes another repository and the user's Claude Code settings file. The same filter appears at four more sites (near 7890, 7923, 9583, 9605). Reading 1 (chosen): when the session is confined (ctx.confine set), the filter also keeps confine and the settings category at every interpreter-scan site. An unconfined session keeps today's verdicts, so the self-change gate's replay of real commands does not move for the lead. Reading 2: run every interpreter command in a confined session through a sandbox instead. Ruled out here: the sandbox is T-5960's layer for headless runs, and Agent builders still need the guard.
## Assumptions (confidence)
## Acceptance criteria
- [x] from a confined lane session, python -c writes (open w or a, Path.write_text, shutil.copy, os.replace) to the main checkout, another repo and the user's Claude Code settings file are refused at all five interpreter-scan sites; the same writes inside the lane pass; a read-only script naming those paths passes; an unconfined session keeps today's verdicts — verify with `python3 plugin/tests/run.py test_guard -k InterpreterConfine`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: classify_write's categories, ctx.confine, the five interpreter-scan sites, the guard's case corpus and the self-change gate's replay. It fails if confined sessions' read-only scripts that merely name an outside path start being refused; the scan only runs where a write API is found, and the tests include a read-only script naming outside paths. 2) A denylist of interpreter write calls. It fails because there are too many write APIs, and the existing scan already finds them. 3) Do less: fix only the 7056 site. It fails because the other four sites keep the same escape. Choice 1 (80%).
## Risks and rollback
A wider filter can refuse a confined builder's legitimate in-lane script if lane paths are misclassified; the tests pin in-lane writes passing. Unconfined sessions are untouched, so the lead's commands and the self-change replay keep today's verdicts. Rollback: one commit.
## Execution prompt
## Steps
1. [x] test-first: InterpreterConfine red on trunk (each site, inside and outside the lane, read-only script, unconfined control)
2. [x] fmguard: keep confine and the settings category in the interpreter filter when ctx.confine is set, at every site
3. [x] docs/map line; the guard's case corpus gets the new cases
## Resume here
<!-- auto -->
- 2026-11-23T04:37:15Z step 1/3: test-first: InterpreterConfine red on trunk (each site, inside and outside the lane, read-only script, unconfined control)
- git: worktree-agent-a36ba5f471bc5381d; 2 uncommitted: plugin/lib/fmguard.py, plugin/tests/test_guard.py
- touched since last checkpoint: plugin/tests/test_guard.py, plugin/lib/fmguard.py, .fm-scratch/bench.py
## Docs impact
docs/map/files-lib-5.md (fmguard confined interpreter writes line)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_guard -k InterpreterConfine` → ✗ exit 1 · Ran 5 tests in 5.2s (1 jobs, 16 at a time; slowest: InterpreterConfine 0s; cpu 4.8 s) / FAILED (1 classes: test_guard.InterpreterConfine) [ran] [tree 44fdabef4ffb] [world c30dcdb9a4] (2026-11-23T04:19:55Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k InterpreterConfine` → ✗ exit 1 · ====================================================================== / FAIL: test_interpreter_writes_outside_the_lane_are_refused_in_a_confined_session (test_guard.InterpreterConfine.test_interpreter_writes_outside_the_lane_are_refused_in_a_confined_session) (target='elsewhere in home', cmd='python3 -c " [ran] [tree 44fdabef4ffb] [world c30dcdb9a4] (2026-11-23T04:20:01Z)
- (step 2) `python3 plugin/tests/run.py test_guard -k InterpreterConfine` → exit 0 · Ran 5 tests in 1.9s (1 jobs, 16 at a time; slowest: InterpreterConfine 0s; cpu 1.6 s) / OK [ran] [tree 5114a298cfcc] [world c30dcdb9a4] (2026-11-23T04:20:33Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k InterpreterConfine` → exit 0 · Ran 5 tests in 1.9s (1 jobs, 16 at a time; slowest: InterpreterConfine 0s; cpu 1.5 s) / OK [ran] [tree cd84bda46f05] [world c30dcdb9a4] (2026-11-23T04:20:52Z)
- (step 3) `python3 plugin/tests/run.py test_guard -k InterpreterConfine` → exit 0 · Ran 5 tests in 1.9s (1 jobs, 16 at a time; slowest: InterpreterConfine 0s; cpu 1.5 s) / OK [ran] [tree cd84bda46f05] [world c30dcdb9a4] (2026-11-23T04:20:52Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k InterpreterConfine` → ✗ exit 1 · ====================================================================== / FAIL: test_interpreter_writes_outside_the_lane_are_refused_in_a_confined_session (test_guard.InterpreterConfine.test_interpreter_writes_outside_the_lane_are_refused_in_a_confined_ses [ran] [tree be62fb0b43bc] [world c30dcdb9a4] (2026-11-23T04:20:58Z)
- (step 3) `python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 27 tests in 20.8s (8 jobs, 16 at a time; slowest: DocsProof 4s, TaskLifecycle 1s, BoardClose 1s; cpu 17.8 s; waited 5 s of 21 s wall for a slot (24%), 25 s summed over jobs); 120 more green in the cache / OK [ran] [tree f3264cce0914] [world c30dcdb9a4] (2026-11-23T04:24:40Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k InterpreterConfine` → ✗ exit 1 · ====================================================================== / FAIL: test_the_os_and_pathlib_write_calls_ou [ran] [tree 798a8ed68e82] [world c30dcdb9a4] (2026-11-23T04:31:26Z)
- (step 2) `python3 plugin/tests/run.py test_guard` → exit 0 · Ran 866 tests in 194.6s (260 jobs, 16 at a time; slowest: ScriptReadSpeed 29s, Mutation 20s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 17s; cpu 409.8 s; waited 160 s of 195 s wall for a slot (82%), 1964 s summed over jobs; left free slots to others: a priority run 31 s of 195 s wall) / OK [ran] [tree 85c70517d124] [world c30dcdb9a4] (2026-11-23T04:37:14Z)
- (step 2) `python3 plugin/tests/run.py test_guard_evasions test_guard_cases` → exit 0 · Ran 0 tests in 11.7s (0 jobs, 16 at a time; slowest: ; cpu 10.7 s); 62 more green in the cache / OK [ran] [tree 85c70517d124] [world c30dcdb9a4] (2026-11-23T04:38:04Z)
- (step 3) `python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 105 tests in 43.8s (31 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 6s, DocsProof 3s, DocsImpactResolve 3s; cpu 37.6 s; waited 20 s of 44 s wall for a slot (45%), 214 s summed over jobs; left free slots to others: a priority run 8 s of 44 s wall); 42 more green in the cache / OK [ran] [tree 85c70517d124] [world c30dcdb9a4] (2026-11-23T04:38:52Z)
- (step 3) `python3 plugin/tests/run.py test_run -k EnvClassified` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: EnvClassified 0s; cpu 1.2 s) / OK [ran] [tree 85c70517d124] [world c30dcdb9a4] (2026-11-23T04:38:54Z)
- (audit adversary) `fm-reviewer adversary pass (Haiku) over the five _path_kept sites, then a fix round sweeping the text-gate escapes` → five sites correct; text-gate escapes (os.truncate, symlink, mkdir, os.open flags, zipfile, sqlite3, shell strings from interpreters, node/ruby/perl/awk) now refused when confined, unconfined verdicts unchanged, 866 test_guard OK [tree 85c70517d124] (2026-11-23T04:40:55Z)
- (audit intent) `read the diff against the plan` → confine kept only when ctx.confine is set; criteria met [tree 85c70517d124] (2026-11-23T04:40:55Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k InterpreterConfine` → exit 0 · Ran 14 tests in 1.5s (1 jobs, 16 at a time; slowest: InterpreterConfine 1s; cpu 1.4 s) / OK [ran] [tree e0295f67d5ab] [world c30dcdb9a4] (2026-11-23T04:50:38Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e4d26bf28)` → as recorded before the merge, after lane tip e4d26bf28 [tree e0295f67d5ab] (2026-11-23T04:50:38Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e4d26bf28)` → as recorded before the merge, after lane tip e4d26bf28 [tree e0295f67d5ab] (2026-11-23T04:50:38Z)
## Log
- 2026-11-23T04:17:31Z created
- 2026-11-23T04:17:48Z set priority=urgent
- 2026-11-23T04:18:16Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6166.builder.md
- 2026-11-23T04:18:26Z focused
- 2026-11-23T04:18:26Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-11-23T04:25:36Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-23T04:25:36Z lane pilot: a git attributes file names a driver: .gitattributes sets merge=sampo-map, which the git config defines (git would run it in the pilot's own calls)
- 2026-11-23T04:33:52Z includes T-6171: The gate at 7043-7045 could key on `ctx.confine` as its own task. The `os.truncate`…
- 2026-11-23T04:39:47Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-23T04:39:48Z lane pilot: a git attributes file names a driver: .gitattributes sets merge=sampo-map, which the git config defines (git would run it in the pilot's own calls)
- 2026-11-23T04:50:27Z merged worktree-agent-a36ba5f471bc5381d in merge train
- 2026-11-23T04:50:45Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T04:50:54Z done
- 2026-11-23T04:50:54Z land: close commit pending
- 2026-11-23T05:04:49Z committed e86d81343 (1 file)
- 2026-11-23T05:04:50Z land: close committed
- 2026-11-23T05:04:50Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a36ba5f471bc5381d
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2742 [FEATURE L, done, 9 steps] Rename Foreman to Sampo (SAMPO.md): sampo CLI, Smith, Rune, Moons, Louhi, Underworld and Ward, with every old name kept as an alias; a …
- T-5715 [PERFORMANCE M, active, 3 steps] Close and accept audits read the process tier
- T-4785 [SECURITY M, done, 1 steps] Sampo check rm is not guarded against a builder session in a lane (fmguard.py:8132… — lesson: Every path that moves a trunk must call …
- decision 2026-11-22: T-5547 round 6 converges on two variable classes: a Sampo-specific state variable set in assignment shape anywhere in the command text (quotes, bodi…
- similar finished tasks took 1–9 steps
## Close fields
CHANGELOG: The guard refuses interpreter code that writes outside a builder's lane (python -c open, write_text, shutil.copy, os.replace), as the shell's own writes are (T-6166).
TITLE: Interpreter-code writes outside a confined lane are refused (T-6166)
LESSON: A scan that filters findings by a fixed category set silently drops session-scoped categories; keep the per-session ones whenever the session has them.
NUMBERS: none: guard verdicts change only in confined sessions; InterpreterConfine goes from 44 failing subtests to 0.
DOCS: docs/map/files-lib-5.md (fmguard confined interpreter writes line)
WHY-NOT-CAUGHT: the interpreter and awk tests ran only unconfined, so no test named a confined session's outside write.
LENSES: cost: one tuple concat per scan, negligible; error: unknown categories keep the existing verdict, confined writes fail closed; races: none, ctx is read once; test: test_interpreter_writes_outside_the_lane_are_refused_in_a_confined_session fails without the change; input: command text and paths are only classified, never executed.
## Measurements
none: guard verdicts change only in confined sessions; InterpreterConfine goes from 44 failing subtests to 0.
## Why not caught
the interpreter and awk tests ran only unconfined, so no test named a confined session's outside write.
## Lessons
- A scan that filters findings by a fixed category set silently drops session-scoped categories; keep the per-session ones whenever the session has them.
## Plan gaps
- failed first: step 1 test-first: InterpreterConfine red on trunk (each site, inside and outside the lane, read-only scri…
## Files touched
- plugin/tests/test_guard.py
- plugin/lib/fmguard.py
- docs/map/files-lib-5.md
- .fm-scratch/bench.py
