---
id: T-3689
type: SECURITY
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T18:29:22Z
updated: 2026-11-08T07:09:47Z
base: 151f5383fc27b42b06329f42ac8b05fc53c1a677
base_tree: 15a84d3fb9c9bfbcc27d369b674d93e35aee3151
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-07T18:32:35Z
plan0_scope: []
builder_returned: 2026-11-07T18:44:55Z
lane_stop: merged 2026-11-07T19:29:48Z
lane_verified: 4309f5f38549bb86d07cf211592b97089ef12a17
inferred_deps: [T-3683]
inferred_why: T-3683: named in its request
group: pipe-to-python data exception
verified: strong
---
# Ward: the pipe-shell data exception's python[0-9.]* pattern matches python2, where…
## Raw request
> Ward: the pipe-shell data exception's python[0-9.]* pattern matches python2, where input() runs stdin as code; refuse python2 (or any python whose major version isn't 3) in _reads_pipe_as_data, and check __import__('x') names in the planted-module check (T-3683 builder's notes)
## Interpretation
The pipe-shell data exception (_reads_pipe_as_data, _proved_py) accepts any python[0-9.]* name, so python2 and python2.7 pass; Python 2's input() evaluates stdin as code, so a CODE proved as data there could run the download. Accept only interpreters whose name says major version 3. Also make sure computed and constant-string imports (__import__, importlib.import_module) can't slip past the planted-module check.
## Assumptions (confidence)
## Acceptance criteria
- [x] curl | python2, python2.7 or plain python (any name not saying major version 3) -c with a proved CODE is pipe-shell; python3 and python3.N stay allowed — verify with `nice -n 19 python3 plugin/tests/run.py test_guard.FrictionFalseBlocks`
- [x] __import__('json') (constant or computed), importlib.import_module and a planted json.py beside __import__ code all fail the data proof — verify with `nice -n 19 python3 plugin/tests/run.py test_guard.FrictionFalseBlocks`
- [x] guard suites stay green — verify with `nice -n 19 python3 plugin/tests/run.py test_guard test_guard_evasions test_guard_hardening test_guard_pipes test_pass4`
## Non-goals
No PATH, alias or function resolution of python3 itself (a python3 that is really Python 2 stays trusted by name, as before); no pypy; no change to _shadowed.
## Approach (options → choice → why)
Options. 1: accept only names matching python3 or python3.N in _proved_py; refuse plain python and every other name (python2, python2.7). Likely: python2 closed, no existing test pipes into plain python, the refusal hint now says python3. Fails if users often type plain python. 2: as 1 but resolve plain python through shutil.which and realpath. Fails: the hook inherits the Claude Code process PATH while the Bash tool shell sources the user rc files, so it would guess; the guard resolves nothing on PATH elsewhere, only realpath of named paths (_real_fm). 3: probe python for sys.version_info from the hook, cached. Fails: the guard would run a program it is judging (a planted python on PATH runs at hook time) and pays a process per hook call. 4: count __import__ and import_module constant names in _shadowed. Dead code: _open_targets already refuses any name or string starting with two underscores (so __import__, constant or computed) and any import outside _PY_PURE (so importlib), and every _PY_PURE module is stdlib, already in the sys.stdlib_module_names set _shadowed checks; pin it with tests instead. Choice: 1 plus tests pinning 4 (85%): the guard judges interpreters by name, and an unknown version is refused, not guessed.
## Risks and rollback
## Execution prompt
## Steps
1. [x] red tests in test_guard FrictionFalseBlocks: python2/python2.7/python refused, python3/python3.14 allowed, __import__ and importlib fail the proof
2. [x] _proved_py accepts only python3(.N) names; pipe-shell hint says python3
3. [x] run the guard suites
## Resume here
## Docs impact
none: the diff touches only plugin/lib/fmguard.py and plugin/tests/test_guard.py.
## Verification evidence
- (step 1) `nice -n 19 python3 plugin/tests/run.py test_guard.FrictionFalseBlocks.test_only_a_python_named_for_major_version_3_reads_as_data` → ✗ exit 1 · Ran 1 tests in 40.5s (1 jobs, 16 at a time; slowest: FrictionFalseBlocks 1s) / FAILED (1 classes: test_guard.FrictionFalseBlocks) [ran] [tree 8e49508942af] [world 2f1906870a] (2026-11-07T18:37:25Z)
- (step 2) `nice -n 19 python3 plugin/tests/run.py test_guard.FrictionFalseBlocks` → exit 0 · Ran 0 tests in 5.7s (0 jobs, 16 at a time; slowest: ); 6 more green in the cache / OK [ran] [tree ffe3bbcd688a] [world 2f1906870a] (2026-11-07T18:38:01Z)
- (step 3) `nice -n 19 python3 plugin/tests/run.py test_guard test_guard_evasions test_guard_hardening test_guard_pipes test_pass4` → exit 0 · Ran 388 tests in 186.7s (109 jobs, 16 at a time; slowest: Mutation 91s, GuardAgainstBash 90s, Oracle 32s); 1 more green in the cache / OK [ran] [tree ffe3bbcd688a] [world 2f1906870a] (2026-11-07T18:41:11Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_doctor test_guard test_guard_diff test_left_out test_models test_redefinitions test_rename_aliases test_rename_scan test_settings_scopes test_suite_hygiene && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 181 tests across 6 files. [42.49s] [ran] [tree ffe3bbcd688a] [world 2f1906870a] (2026-11-07T18:44:34Z)
- (audit self) `Read the merged diff (4309f5f38^1..4309f5f38: plugin/lib/fmguard.py, plugin/tests/test_guard.py): _proved_py now needs re.fullmatch(r'python3(?:\.\d+)?') on the program's basename, so python2, python2.7, plain python, python3., python33 and python4 fail the proof and stay pipe-shell, python3, python3.14, /usr/bin/python3 and python3 -I pass; the hint says python3 -c. The __import__ and importlib half of the request needed no code change and the new test pins it (g._open_targets returns None for constant and computed __import__, importlib.import_module, and a non-stdlib import; a planted json.py or yaml.py beside __import__ is blocked). Evidence: FrictionFalseBlocks red then green, 388 guard tests OK.` → no issues [tree 281b9f00f686] (2026-11-08T04:23:24Z)
- (audit adversary) `The change only narrows what the guard allows. Tried to keep a python2 or ambiguous python in the data exception: a wrapper (env, nice) is stripped before the name check and x.argv must equal the stripped argv so no wrapper survives; a path form is judged by basename and /usr/bin/python or python2.7 are refused; two pipelines on one line (python3 then python2) refuse because every other python on the line must also pass _proved_py; a python3 that really is Python 2 by PATH stays trusted by name, which the brief lists as a non-goal.` → no issues [tree 281b9f00f686] (2026-11-08T04:23:24Z)
- (ac 1) `nice -n 19 python3 plugin/tests/run.py test_guard.FrictionFalseBlocks` → exit 0 · Ran 0 tests in 1.0s (0 jobs, 16 at a time; slowest: ); 7 more green in the cache / OK [ran] [tree 40460265b547] [world 3c28630d6b] (2026-11-08T07:06:49Z)
- (ac 2) `nice -n 19 python3 plugin/tests/run.py test_guard.FrictionFalseBlocks` → exit 0 · Ran 0 tests in 1.0s (0 jobs, 16 at a time; slowest: ); 7 more green in the cache / OK [ran] [tree 40460265b547] [world 3c28630d6b] (2026-11-08T07:06:49Z)
- (ac 3) `nice -n 19 python3 plugin/tests/run.py test_guard test_guard_evasions test_guard_hardening test_guard_pipes test_pass4` → exit 0 · Ran 58 tests in 14.8s (15 jobs, 16 at a time; slowest: Mutation 11s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 4s, GuardAgainstBash.test_every_form_that_runs_a_dangerous_ [ran] [tree 40460265b547] [world 3c28630d6b] (2026-11-08T07:06:49Z)
- (step 1) `nice -n 19 python3 plugin/tests/run.py test_guard.FrictionFalseBlocks.test_only_a_python_named_for_major_version_3_reads_as_data` → exit 0 · Ran 1 tests in 1.1s (1 jobs, 16 at a time; slowest: FrictionFalseBlocks 0s) / OK [ran] [tree 40460265b547] [world 3c28630d6b] (2026-11-08T07:06:49Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 0 unproven [ran] [tree 40460265b547] [world 3c28630d6b] (2026-11-08T07:06:49Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 66cc97fbd)` → as recorded before the merge, after lane tip 66cc97fbd [tree 40460265b547] (2026-11-08T07:06:49Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 66cc97fbd)` → as recorded before the merge, after lane tip 66cc97fbd [tree 40460265b547] (2026-11-08T07:06:49Z)
## Log
- 2026-11-07T18:29:22Z created
- 2026-11-07T18:32:10Z planned: it has criteria and steps
- 2026-11-07T18:32:33Z set approved=True
- 2026-11-07T18:32:35Z focused
- 2026-11-07T18:32:35Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-07T19:29:48Z merged worktree-agent-a87af3c30b93568b6 in merge train
- 2026-11-07T19:36:13Z verified: the full suite is green on 1d69bffb5, which contains 4309f5f38
- 2026-11-08T07:09:41Z done
- 2026-11-08T07:09:47Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a87af3c30b93568b6
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-0369 [FIX M, done, 2 steps] Guard: pin the pipe proof's strictness (premise of a self-improvement finding was false) — lesson: Before widening a guard from a friction …
- T-3683 [FIX S, active, 3 steps] Ward: curl … | python3 -I -c CODE is refused as pipe-shell though -I (isolated: no…
- research T-0344-review: Verdict: changes needed.** I had no shell, so these are traced by reading `plugin/lib/fmguard.py` and the tests. I did not run any command. [stal…
- decision 2026-11-03: [revisited: The rename's guard step comes first] [check: python3 plugin/tests/run.py test_guard_sampo] The rename's guard step comes first: Ward ref…
- similar past tasks were M: consider --tier M
- the similar finished task took 2 steps
## Close fields
CHANGELOG: Ward now treats only python3 and python3.N as safe for `curl … | python -c` data pipes, so python2 (whose input() runs piped text as code) and an ambiguous plain python stay refused. (T-3689)
TITLE: Ward: only python3 reads a download as data in curl | python -c (T-3689)
LESSON: When a guard exception keys on a program name, match the exact safe names with fullmatch, not a loose family pattern that also admits an older, unsafe version.
NUMBERS: none: a security tightening, not a performance change; evidence is test_guard.FrictionFalseBlocks red then green and 388 guard tests OK.
DOCS: none: the diff touches only plugin/lib/fmguard.py and plugin/tests/test_guard.py.
## Measurements
none: a security tightening, not a performance change; evidence is test_guard.FrictionFalseBlocks red then green and 388 guard tests OK.
## Lessons
- When a guard exception keys on a program name, match the exact safe names with fullmatch, not a loose family pattern that also admits an older, unsafe version.
## Plan gaps
- failed first: step 1 red tests in test_guard FrictionFalseBlocks: python2/python2.7/python refused, python3/python3.14 a…
## Files touched
- plugin/tests/test_guard.py
- plugin/lib/fmguard.py
