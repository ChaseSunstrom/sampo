---
id: T-3683
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T17:59:24Z
updated: 2026-11-08T06:53:05Z
base: 0c99af26a92f09c0a5763c037171acbfe9cc8372
base_tree: 187c850efd8c183c35b12de52fe2f87aede06d02
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-07T18:04:31Z
plan0_scope: []
builder_returned: 2026-11-07T18:29:11Z
lane_stop: merged 2026-11-07T18:51:42Z
lane_verified: 151f5383fc27b42b06329f42ac8b05fc53c1a677
inferred_deps: [T-3673]
inferred_why: T-3673: same curl pipe-to-python data exception
group: pipe-to-python data exception
verified: strong
---
# Ward: curl … | python3 -I -c CODE is refused as pipe-shell though -I (isolated: no…
## Raw request
> Ward: curl … | python3 -I -c CODE is refused as pipe-shell though -I (isolated: no PYTHON* env, no cwd or user site on sys.path) is stricter than the bare -c the T-0344 data exception already allows, because _reads_pipe_as_data requires args[0] == '-c'; accept the flags that only narrow what python reads (-I, -E, -s, -P, -B, -u, -q, -O) before -c, never -i or -m; and check the exception inside a for/while loop body (a yeerr session's progress poll, 2026-11-07)
## Interpretation
`curl … | python3 -I -c CODE` (and -E, -IB, other flags that only narrow what python reads) is refused as pipe-shell although the T-0344 exception allows the laxer bare `-c`, because _reads_pipe_as_data requires args[0] == "-c". Fix: accept a leading run of narrowing flags before -c (I E s S P B u q O, -X importtime/utf8); with -I or -P skip the cwd shadow check (cwd is not on sys.path), with -I or -E skip the PYTHON* environment check. Never -i, -m, -W, `--`, a file or a value flag. Second: the same pipeline inside a for/while/until … do … done loop never reached the exception, since the loop words (for header, `do curl`, `done`) all counted as writers; decide it as the unrolled body would (every command on the line counts as before python) and keep the T-3673 hint honest (it said "run it as its own command" even when python's own pipeline held the writer, e.g. curl -b).
## Assumptions (confidence)
## Acceptance criteria
- [x] curl | python3 with -I -c, -IB -c, -E -c and a proved CODE is allowed; -i, -I -i, -m json.tool, -I with exec, -c after a value flag stay pipe-shell — verify with `nice -n 19 python3 plugin/tests/run.py test_guard.FrictionFalseBlocks`
- [x] the poll loop (for/while … do curl | python3 -I -c CODE; sleep N; done) decides as its unrolled body would; a writer anywhere in the loop or a redirect on done still refuses — verify with `nice -n 19 python3 plugin/tests/run.py test_guard.FrictionFalseBlocks`
- [x] guard suites stay green — verify with `nice -n 19 python3 plugin/tests/run.py test_guard test_guard_evasions test_guard_hardening test_guard_pipes test_pass4`
## Non-goals
No relaxing of the writes check under -I (a written .pth in a user-writable site-packages still runs); no -X values beyond importtime/utf8; no if/case/select bodies; no exact loop nesting.
## Approach (options → choice → why)
Flags. (a) whitelist exact words (-I, -E, -IB…): brittle for combined forms; (b) parse the leading run as clusters of no-value narrowing letters ending at -c (or a cluster ending in c), plus -X importtime|utf8: covers combined forms, refuses anything unknown; (c) strip all flags and re-check: unsafe (-i, -m, -W). Choice (b): _py_code(args) -> (letters, CODE) or None. -I/-P drop _shadowed, -I/-E drop the os.environ PYTHON* check; the writes check and the names-set-on-the-line checks stay. Loop. (1) refuse with a better message; (2) python inside a loop is preceded by every command on the line (others = all cmds), and _writes_nothing reads `do X`/`while X`/`until X` as X, a bare `done` as nothing (its redirect still counts), `for NAME in WORDS` as NAME=WORD each; (3) model loop nesting exactly. Choice (2): sound (the unrolled body puts every body command before the next python), small, stricter than (3) only for commands after the loop. Also curl -b/--cookie (reads a cookie file or string, never writes) joins the known value flags so the reported poll passes once its login (curl -c, a real writer) runs on its own; the T-3673 hint fires only when python's own pipeline writes nothing.
## Risks and rollback
## Execution prompt
## Steps
1. [x] red tests for the flags and the loop in test_guard FrictionFalseBlocks
2. [x] _py_code flag parser and loop words in _writes_nothing/_reads_pipe_as_data; honest T-3673 hint
3. [x] run the guard suites
## Resume here
<!-- auto -->
- 2026-11-07T18:21:50Z step 3/3: run the guard suites
- git: worktree-agent-a856cc1d23f885a44; 2 uncommitted: plugin/lib/fmguard.py, plugin/tests/test_guard.py
- touched since last checkpoint: plugin/lib/fmguard.py, plugin/tests/test_guard.py
## Docs impact
none: the diff touches only plugin/lib/fmguard.py and plugin/tests/test_guard.py.
## Verification evidence
- (ac 1) `nice -n 19 python3 plugin/tests/run.py test_guard.FrictionFalseBlocks 2>&1 | grep -E "FAIL|Error|arg=|flags=|env=|own=|OK|Ran|failed" | head -50` → ✗ exit 1 · failed class: test_guard.FrictionFalseBlocks / Ran 5 tests in 4.4s (1 jobs, 16 at a time; slowest: FrictionFalseBlocks 1s) [ran] [tree f184e6861c18] [world 2f1906870a] (2026-11-07T18:07:56Z)
- (ac 2) `nice -n 19 python3 plugin/tests/run.py test_guard.FrictionFalseBlocks 2>&1 | grep -E "FAIL|Error|arg=|flags=|env=|own=|OK|Ran|failed" | head -50` → ✗ exit 1 · failed class: test_guard.FrictionFalseBlocks / Ran 5 tests in 4.4s (1 jobs, 16 at a time; slowest: FrictionFalseBlocks 1s) [ran] [tree f184e6861c18] [world 2f1906870a] (2026-11-07T18:07:56Z)
- (step 1) `nice -n 19 python3 plugin/tests/run.py test_guard.FrictionFalseBlocks` → ✗ exit 1 · Ran 5 tests in 1.2s (1 jobs, 16 at a time; slowest: FrictionFalseBlocks 0s) / FAILED (1 classes: test_guard.FrictionFalseBlocks) [ran] [tree f184e6861c18] [world 2f1906870a] (2026-11-07T18:09:03Z)
- (step 2) `nice -n 19 python3 plugin/tests/run.py test_guard.FrictionFalseBlocks` → exit 0 · Ran 0 tests in 4.4s (0 jobs, 16 at a time; slowest: ); 5 more green in the cache / OK [ran] [tree dac74223f750] [world 2f1906870a] (2026-11-07T18:16:17Z)
- (step 3) `nice -n 19 python3 plugin/tests/run.py test_guard test_guard_evasions test_guard_hardening test_guard_pipes test_pass4` → exit 0 · Ran 381 tests in 186.1s (154 jobs, 16 at a time; slowest: Latency 29s, Mutation 26s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 26s); 9 more green in the cache / OK [ran] [tree 49ed97de3299] [world 2f1906870a] (2026-11-07T18:27:06Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_doctor test_guard test_guard_diff test_left_out test_models test_redefinitions test_rename_aliases test_rename_scan test_settings_scopes test_suite_hygiene && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 181 tests across 6 files. [33.80s] [ran] [tree 49ed97de3299] [world 2f1906870a] (2026-11-07T18:28:50Z)
- (audit self) `Read the merged diff (8f4d70486^1..8f4d70486: plugin/lib/fmguard.py, plugin/tests/test_guard.py) against both criteria: _py_code accepts only clusters of no-value narrowing letters ending in -c plus -X importtime/utf8 (fused -IBc ok, -i, -m, -W, --, - and a script give None); _unloop reads a for/while/until body as its unrolled form and a lone done as nothing; the evidence runs (FrictionFalseBlocks red then green, 381 guard tests OK) cover the allow and refuse lists in the acceptance text. Operator: the refusal hint now says a loop of the pipeline and sleep passes.` → no issues [tree 281b9f00f686] (2026-11-08T04:22:23Z)
- (audit adversary) `Tried to get a dangerous python past the new flag parser and loop unroll in plugin/lib/fmguard.py: -Icexec(input()) fuses CODE to -c so the regex fullmatch fails and it is not proved; -i and -m never match the letter class; -W and a second -X value are refused; -P (rejected by python before 3.11) runs nothing; -I/-E skip only the PYTHON* env check while -E still runs the _shadowed folder check; a writer anywhere in a loop or a redirect on done still refuses since every unrolled command is run through _writes_nothing; a loop variable that is in the environment or reaches python (_REACHES_PYTHON, e.g. PATH) is not unrolled; curl -b reads a cookie file only (-c, the writer, is not added).` → no issues [tree 281b9f00f686] (2026-11-08T04:22:23Z)
- (ac 1) `nice -n 19 python3 plugin/tests/run.py test_guard.FrictionFalseBlocks` → exit 0 · Ran 0 tests in 4.7s (0 jobs, 16 at a time; slowest: ); 7 more green in the cache / OK [ran] [tree d0df15568289] [world 3c28630d6b] (2026-11-08T06:48:12Z)
- (ac 2) `nice -n 19 python3 plugin/tests/run.py test_guard.FrictionFalseBlocks` → exit 0 · Ran 0 tests in 4.7s (0 jobs, 16 at a time; slowest: ); 7 more green in the cache / OK [ran] [tree d0df15568289] [world 3c28630d6b] (2026-11-08T06:48:12Z)
- (ac 3) `nice -n 19 python3 plugin/tests/run.py test_guard test_guard_evasions test_guard_hardening test_guard_pipes test_pass4` → exit 0 · Ran 69 tests in 130.3s (29 jobs, 16 at a time; slowest: Mutation 27s, GuardAgainstBash.test_every_form_that_runs_a_dangerous_call_is_blocked 15s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangero [ran] [tree d0df15568289] [world 3c28630d6b] (2026-11-08T06:48:12Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 0 unproven [ran] [tree d0df15568289] [world 3c28630d6b] (2026-11-08T06:48:12Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d81924e66)` → as recorded before the merge, after lane tip d81924e66 [tree d0df15568289] (2026-11-08T06:48:12Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d81924e66)` → as recorded before the merge, after lane tip d81924e66 [tree d0df15568289] (2026-11-08T06:48:12Z)
## Log
- 2026-11-07T17:59:24Z created
- 2026-11-07T18:04:28Z planned: it has criteria and steps
- 2026-11-07T18:04:29Z set approved=True
- 2026-11-07T18:04:31Z focused
- 2026-11-07T18:04:31Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-07T18:51:42Z merged worktree-agent-a856cc1d23f885a44 in merge train
- 2026-11-07T19:01:26Z verified: the full suite is green on 151f5383f, which contains 151f5383f
- 2026-11-08T06:52:55Z done
- 2026-11-08T06:53:05Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a856cc1d23f885a44
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-0369 [FIX M, done, 2 steps] Guard: pin the pipe proof's strictness (premise of a self-improvement finding was false) — lesson: Before widening a guard from a friction …
- research T-0344-review: Verdict: changes needed.** I had no shell, so these are traced by reading `plugin/lib/fmguard.py` and the tests. I did not run any command. [stal…
- T-3673 [FIX S, active, 2 steps] Ward: when curl … | python3 -c CODE is refused only because other commands on the line write (mkdir, docker run), the refusal says to run…
- decision 2026-11-02: [costly] T-2663's credential-name exemption reverted; the bare-name refusal stays fail-closed
- similar past tasks were M: consider --tier M
- the similar finished task took 2 steps
## Close fields
CHANGELOG: Ward no longer blocks `curl … | python3 -I -c CODE` (or -E, -IB and other flags that only narrow what python reads) or the same pipeline inside a for/while polling loop, while -i, -m and any writer in the loop still stay refused. (T-3683)
TITLE: Ward: allow curl | python3 -I -c and its polling loop, keep unsafe forms refused (T-3683)
LESSON: Accept an interpreter's flags by parsing a closed set of narrowing letters that must end at -c, never by stripping flags and re-checking.
NUMBERS: none: a guard false-block fix, not a performance change; evidence is test_guard.FrictionFalseBlocks red then green and 381 guard tests OK.
DOCS: none: the diff touches only plugin/lib/fmguard.py and plugin/tests/test_guard.py.
## Measurements
none: a guard false-block fix, not a performance change; evidence is test_guard.FrictionFalseBlocks red then green and 381 guard tests OK.
## Lessons
- Accept an interpreter's flags by parsing a closed set of narrowing letters that must end at -c, never by stripping flags and re-checking.
## Plan gaps
- failed first: step 1 red tests for the flags and the loop in test_guard FrictionFalseBlocks
## Files touched
- plugin/tests/test_guard.py
- plugin/lib/fmguard.py
