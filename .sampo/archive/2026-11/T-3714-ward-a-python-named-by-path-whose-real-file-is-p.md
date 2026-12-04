---
id: T-3714
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-07T19:59:33Z
updated: 2026-11-09T09:57:12Z
base: 5eca25c4bf631a2a9bdd4331b18654494725cbf3
base_tree: 673f04ab6c3f87a3e243253b800af6cc1f02a9a7
lane_stop: merged 2026-11-07T23:22:30Z
lane_verified: 337e074b7d2a77f7595cef6a238ffda60d010a4e
verified: strong
---
# Ward: a python named by path whose real file is python3.N (a venv's bin/python, a uv python) counts as Python 3 for the pipe-shell data exception
## Raw request
> Ward: a python named by path whose real file is python3.N (a venv's bin/python, a uv python) counts as Python 3 for the pipe-shell data exception
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] curl -s http://127.0.0.1:1/x | VENV/bin/python -I -c 'import json,sys; print(json.load(sys.stdin))' passes when VENV/bin/python links to a python3.12, and is still refused when it links to python2.7 or is a plain file named python — verify with `python3 plugin/tests/run.py test_guard_pipes test_guard`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing tests (a temp venv-like bin/python symlink to a file named python3.12; one to python2.7; a regular file named python)
2. [x] _proved_py: a path argv[0] whose os.path.realpath basename matches python3(.N) counts as Python 3; never runs it
## Resume here
## Docs impact
## Verification evidence
- (audit self) `wrote it in the main thread, test-first; test_guard, test_guard_pipes and test_guard_latency green (383 tests)` → no issues [tree 673f04ab6c3f] (2026-11-07T21:47:05Z)
- (audit intent) `wrote it in the main thread, test-first; test_guard, test_guard_pipes and test_guard_latency green (383 tests)` → no issues [tree 673f04ab6c3f] (2026-11-07T21:47:05Z)
- `python3 plugin/tests/run.py test_guard_pipes test_guard` → ✗ exit 1 · Ran 394 tests in 572.6s (106 jobs, 16 at a time; slowest: Mutation 43s, GuardAgainstBash 29s, SnapshotForms 12s) / FAILED (10 classes: test_guard_exec_vectors.Review, test_guard.KnownVars, test_guard. (start tree + this task's tests) [ran] [tree 2e10ced241f2] [world 3c28630d6b] (2026-11-08T16:39:04Z)
- `python3 plugin/tests/run.py test_guard_pipes test_guard` → exit 0 · Ran 283 tests in 500.8s (107 jobs, 16 at a time; slowest: Mutation 25s, GuardAgainstBash.test_every_form_that_runs_a_dangerous_call_is_blocked 20s, Latency 8s; cpu 75.1 s); 141 more green in the cache [ran] [tree 2e10ced241f2] [world 3c28630d6b] (2026-11-08T16:39:04Z)
- `python3 plugin/tests/run.py test_guard -k FrictionFalseBlocks` → ✗ exit 1 · Ran 7 tests in 6.7s (1 jobs, 16 at a time; slowest: FrictionFalseBlocks 1s) / FAILED (1 classes: test_guard.FrictionFalseBlocks) (start tree + this task's tests) [ran] [tree 5c36e2e359fd] [world 3c28630d6b] (2026-11-08T17:55:16Z)
- `python3 plugin/tests/run.py test_guard -k FrictionFalseBlocks` → exit 0 · Ran 7 tests in 1.6s (1 jobs, 16 at a time; slowest: FrictionFalseBlocks 1s; cpu 1.0 s) / OK [ran] [tree 5c36e2e359fd] [world 3c28630d6b] (2026-11-08T17:55:16Z)
- (audit adversary) `read the merged diff (337e074b7): _py3_path accepts only a literal path (no shell expansion characters, quotes or spaces) whose every possible location is a file whose realpath basename is python3 or python3.N; tried a relative path with an unknown cwd (no cwds: refused), a glob or $VAR in the path (refused), a symlink named python to python3.12 (accepted, the case it is for)` → held: a file merely named python3 passed before this change too (basename match); following the link adds no new way in; the stdin-as-data proof (_py_code, _open_targets) still runs on the code [tree 07c5735bbe23] (2026-11-09T09:32:55Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_pipes test_guard` → exit 0 · Ran 80 tests in 48.9s (20 jobs, 16 at a time; slowest: Mutation 16s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 5s, GuardAgainstBash.test_every_form_that_runs_a_dangerous_ [ran] [tree 7ab6d3b26a0c] [world 3c28630d6b] (2026-11-09T09:56:49Z)
- (step 1) `python3 plugin/tests/run.py test_guard_pipes test_guard` → exit 0 · Ran 80 tests in 48.9s (20 jobs, 16 at a time; slowest: Mutation 16s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 5s, GuardAgainstBash.test_every_form_that_runs_a_dangerous_ [ran] [tree 7ab6d3b26a0c] [world 3c28630d6b] (2026-11-09T09:56:49Z)
- (step 2) `python3 plugin/tests/run.py test_guard_pipes test_guard` → exit 0 · Ran 80 tests in 48.9s (20 jobs, 16 at a time; slowest: Mutation 16s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 5s, GuardAgainstBash.test_every_form_that_runs_a_dangerous_ [ran] [tree 7ab6d3b26a0c] [world 3c28630d6b] (2026-11-09T09:56:49Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 0 unproven [ran] [tree 7ab6d3b26a0c] [world 3c28630d6b] (2026-11-09T09:56:49Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 42e77ef47)` → as recorded before the merge, after lane tip 42e77ef47 [tree 7ab6d3b26a0c] (2026-11-09T09:56:49Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 42e77ef47)` → as recorded before the merge, after lane tip 42e77ef47 [tree 7ab6d3b26a0c] (2026-11-09T09:56:49Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 42e77ef47)` → as recorded before the merge, after lane tip 42e77ef47 [tree 7ab6d3b26a0c] (2026-11-09T09:56:49Z)
## Log
- 2026-11-07T19:59:33Z created
- 2026-11-07T20:20:51Z lane: ~/.claude/foreman.lanes/T-3714 on foreman/T-3714
- 2026-11-07T23:22:30Z merged foreman/T-3714 in merge train
- 2026-11-08T00:57:33Z verified: the full suite is green on 4d3cb0cb2, which contains 337e074b7
- 2026-11-08T17:55:21Z close-prep: ran prove on test_guard FrictionFalseBlocks, red on start tree, green now
- 2026-11-08T20:40:29Z land: close refused: T-3714 not finished, nothing ran:; audit missing: adversary (security-sensitive: exec(, fetch(, http.client, sha1(, shell=True); record it in this close: --lens "adversary: <what you tried and what held>"; its lane is kept @ 897f40c5db24 42e77ef47
- 2026-11-09T02:57:12Z land: close refused: T-3714 not finished, nothing ran:; audit missing: adversary (security-sensitive: exec(, fetch(, http.client, sha1(, shell=True); record it in this close: --lens "adversary: <what you tried and what held>"; its lane is kept @ 897f40c5db24 42e77ef47
- 2026-11-09T09:22:37Z land: close refused: T-3714 not finished, nothing ran:; audit missing: adversary (security-sensitive: exec(, fetch(, http.client, sha1(, shell=True); record it in this close: --lens "adversary: <what you tried and what held>"; its lane is kept @ 897f40c5db24 42e77ef47
- 2026-11-09T09:56:59Z done
- 2026-11-09T09:57:04Z committed 3d8a90027 (1 file)
- 2026-11-09T09:57:12Z lane removed: ~/.claude/foreman.lanes/T-3714
## Follow-ups captured
## Close fields
CHANGELOG: Ward: three false refusals seen in live sessions are gone: a venv's bin/python (a path whose real file is python3.N) reads a download as data like python3 does; an f-string format spec such as {dt:.0f} is no longer read as a file named .0f; and Sampo's record-only verbs (task log, capture, …) no longer make a later cd uncertain, so a scratch-folder edit after them isn't read as an edit in the project (T-3714)
TITLE: Ward: venv pythons, f-string specs and sampo log lines no longer cause false refusals (T-3714)
LESSON: When a guard judges by a name, follow what the name points at (a symlink's real file); when it parses code, skip the parts that are formatting rather than values.
## Lessons
- When a guard judges by a name, follow what the name points at (a symlink's real file); when it parses code, skip the parts that are formatting rather than values.
